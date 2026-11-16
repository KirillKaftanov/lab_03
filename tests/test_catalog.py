"""Тесты каталога учебных аудиторий."""

import pytest

from src.classrooms.catalog import Catalog
from src.classrooms.classroom import Classroom
from src.classrooms.errors import (
    DuplicateIdError,
    InvalidClassroomError,
    ItemNotFoundError,
)


def make_classroom(
    item_id: str, name: str = "Аудитория", category: str = "Лекционная"
) -> Classroom:
    return Classroom(
        item_id=item_id,
        name=name,
        category=category,
        year=2020,
        building="Корпус 3",
        capacity=30,
    )


def test_add_get_and_remove_classroom() -> None:
    catalog = Catalog()
    classroom = make_classroom("3-201")

    assert len(catalog) == 0
    assert classroom.item_id not in catalog

    catalog.add(classroom)

    assert len(catalog) == 1
    assert classroom.item_id in catalog
    assert catalog.get(classroom.item_id) == classroom

    catalog.remove(classroom.item_id)

    assert len(catalog) == 0
    assert classroom.item_id not in catalog
    with pytest.raises(ItemNotFoundError):
        catalog.get(classroom.item_id)


def test_remove_missing_classroom() -> None:
    catalog = Catalog()

    with pytest.raises(ItemNotFoundError):
        catalog.remove("3-999")


def test_add_duplicate_id() -> None:
    catalog = Catalog()
    classroom = make_classroom("3-201", "Лекционная аудитория")
    duplicate = make_classroom("3-201", "Компьютерный класс", "Компьютерная")
    catalog.add(classroom)

    with pytest.raises(DuplicateIdError):
        catalog.add(duplicate)

    assert len(catalog) == 1
    assert catalog.get(classroom.item_id) == classroom


def test_add_invalid_item() -> None:
    catalog = Catalog()

    with pytest.raises(InvalidClassroomError):
        catalog.add("3-201")  # type: ignore[arg-type]

    assert len(catalog) == 0


def test_find_by_category() -> None:
    catalog = Catalog()
    first = make_classroom("3-201")
    second = make_classroom("3-202")
    lab = make_classroom("3-305", category="Лабораторная")
    catalog.add(first)
    catalog.add(lab)
    catalog.add(second)

    result = catalog.find_by_category("Лекционная")
    assert len(result) == 2
    assert first in result
    assert second in result
    assert catalog.find_by_category("Компьютерная") == []


def test_find_by_name_is_case_insensitive() -> None:
    catalog = Catalog()
    first = make_classroom("3-201", "Большой лекционный зал")
    second = make_classroom("3-202", "Малый ЛЕКЦИОННЫЙ зал")
    lab = make_classroom("3-305", "Лаборатория")
    catalog.add(first)
    catalog.add(lab)
    catalog.add(second)

    result = catalog.find_by_name("лЕкЦиОн")
    assert len(result) == 2
    assert first in result
    assert second in result
    assert catalog.find_by_name("семинар") == []


def test_changing_search_results_does_not_change_catalog() -> None:
    catalog = Catalog()
    classroom = make_classroom("3-201", "Лекционный зал")
    catalog.add(classroom)

    by_category = catalog.find_by_category("Лекционная")
    by_name = catalog.find_by_name("зал")
    by_category.clear()
    by_name.clear()

    assert len(catalog) == 1
    assert catalog.find_by_category("Лекционная") == [classroom]
    assert catalog.find_by_name("зал") == [classroom]


def test_iteration_follows_insertion_order() -> None:
    catalog = Catalog()
    first = make_classroom("3-305")
    second = make_classroom("3-201")
    third = make_classroom("3-202")
    catalog.add(first)
    catalog.add(second)
    catalog.add(third)

    assert list(catalog) == [first, second, third]
