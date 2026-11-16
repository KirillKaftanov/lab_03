"""Тесты сохранения и загрузки каталога учебных аудиторий."""

import json
from dataclasses import asdict
from pathlib import Path

import pytest

from src.classrooms.catalog import Catalog
from src.classrooms.classroom import Classroom
from src.classrooms.errors import CorruptedFileError, UnsupportedVersionError
from src.classrooms.storage import FORMAT_VERSION, load_catalog, save_catalog


def make_classroom(item_id: str) -> Classroom:
    return Classroom(
        item_id=item_id,
        name="Лекционная аудитория",
        category="Лекционная",
        year=2020,
        building="Корпус 3",
        capacity=30,
    )


def test_save_and_load_catalog(tmp_path: Path) -> None:
    path = tmp_path / "catalog.json"
    catalog = Catalog()
    first = make_classroom("3-305")
    second = Classroom(
        item_id="1-201",
        name="Компьютерный класс",
        category="Компьютерная",
        year=2018,
        building="Корпус 1",
        capacity=20,
    )
    catalog.add(first)
    catalog.add(second)

    save_catalog(catalog, path)

    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["format_version"] == FORMAT_VERSION
    assert data["items"] == [asdict(first), asdict(second)]

    loaded_catalog = load_catalog(path)

    assert list(loaded_catalog) == [first, second]


def test_load_into_existing_catalog(tmp_path: Path) -> None:
    path = tmp_path / "catalog.json"
    saved_catalog = Catalog()
    new_classroom = make_classroom("3-305")
    saved_catalog.add(new_classroom)
    save_catalog(saved_catalog, path)

    existing_catalog = Catalog()
    existing_catalog.add(make_classroom("3-201"))

    result = load_catalog(path, existing_catalog)

    assert result is existing_catalog
    assert list(existing_catalog) == [new_classroom]


def test_load_corrupted_json(tmp_path: Path) -> None:
    path = tmp_path / "catalog.json"
    path.write_text('{"format_version":', encoding="utf-8")

    with pytest.raises(CorruptedFileError):
        load_catalog(path)


def test_load_unsupported_version(tmp_path: Path) -> None:
    path = tmp_path / "catalog.json"
    data = {"format_version": FORMAT_VERSION + 1, "items": []}
    path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(UnsupportedVersionError):
        load_catalog(path)


def test_failed_load_keeps_existing_catalog(tmp_path: Path) -> None:
    path = tmp_path / "catalog.json"
    existing_catalog = Catalog()
    first = make_classroom("3-201")
    second = make_classroom("3-202")
    existing_catalog.add(first)
    existing_catalog.add(second)

    valid_record = asdict(make_classroom("3-305"))
    invalid_record = asdict(make_classroom("3-306"))
    invalid_record["capacity"] = 0
    data = {
        "format_version": FORMAT_VERSION,
        "items": [valid_record, invalid_record],
    }
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    with pytest.raises(CorruptedFileError):
        load_catalog(path, existing_catalog)

    assert list(existing_catalog) == [first, second]


@pytest.mark.parametrize("constant", ["NaN", "Infinity", "-Infinity"])
def test_invalid_json_constant_keeps_existing_catalog(
    tmp_path: Path, constant: str
) -> None:
    path = tmp_path / "catalog.json"
    catalog = Catalog()
    classroom = make_classroom("3-201")
    catalog.add(classroom)
    text = '{"format_version": 1, "items": [], "extra": ' + constant + '}'
    path.write_text(text, encoding="utf-8")

    with pytest.raises(CorruptedFileError):
        load_catalog(path, catalog)

    assert list(catalog) == [classroom]


def test_encoding_error_keeps_existing_file(tmp_path: Path) -> None:
    path = tmp_path / "catalog.json"
    catalog = Catalog()
    catalog.add(make_classroom("3-201"))
    save_catalog(catalog, path)
    original_content = path.read_bytes()

    input_path = tmp_path / "input.json"
    record = asdict(make_classroom("3-305"))
    record["name"] = "\ud800"
    data = {"format_version": FORMAT_VERSION, "items": [record]}
    input_path.write_text(json.dumps(data), encoding="utf-8")
    loaded_catalog = load_catalog(input_path)

    with pytest.raises(UnicodeEncodeError):
        save_catalog(loaded_catalog, path)

    assert path.read_bytes() == original_content
