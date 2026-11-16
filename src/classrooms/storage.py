"""Сохранение и загрузка каталога аудиторий в формате JSON."""

import json
from dataclasses import asdict
from pathlib import Path

from .catalog import Catalog
from .classroom import Classroom
from .errors import (
    CorruptedFileError,
    DuplicateIdError,
    InvalidClassroomError,
    UnsupportedVersionError,
)

FORMAT_VERSION = 1


def reject_constant(value: str) -> None:
    raise ValueError(f"Недопустимое значение в JSON: {value}")


def save_catalog(catalog: Catalog, path: str | Path) -> None:
    """Сохраняет аудитории в порядке добавления."""
    items = []
    for classroom in catalog:
        items.append(asdict(classroom))

    data = {"format_version": FORMAT_VERSION, "items": items}
    text = json.dumps(data, ensure_ascii=False, indent=2)
    encoded_text = text.encode("utf-8")
    with Path(path).open("wb") as file:
        file.write(encoded_text)


def load_catalog(path: str | Path, catalog: Catalog | None = None) -> Catalog:
    """Загружает новый каталог или заменяет содержимое переданного каталога."""
    try:
        with Path(path).open(encoding="utf-8") as file:
            data = json.load(file, parse_constant=reject_constant)
    except (ValueError, RecursionError) as error:
        raise CorruptedFileError("Не удалось прочитать JSON каталога.") from error

    if not isinstance(data, dict):
        raise CorruptedFileError("В корне JSON должен быть объект.")

    version = data.get("format_version")
    if type(version) is not int:
        raise CorruptedFileError("Поле format_version должно быть целым числом.")
    if version != FORMAT_VERSION:
        raise UnsupportedVersionError(f"Версия формата {version} не поддерживается.")

    items = data.get("items")
    if not isinstance(items, list):
        raise CorruptedFileError("Поле items должно быть списком аудиторий.")

    loaded_catalog = Catalog()
    for number, item in enumerate(items, start=1):
        if not isinstance(item, dict):
            raise CorruptedFileError(f"Запись №{number} должна быть объектом.")

        try:
            classroom = Classroom(**item)
            loaded_catalog.add(classroom)
        except (TypeError, InvalidClassroomError, DuplicateIdError) as error:
            raise CorruptedFileError(f"Ошибка в записи №{number}: {error}") from error

    if catalog is None:
        return loaded_catalog

    # Заменяем записи только после проверки всего файла.
    catalog._items = loaded_catalog._items
    return catalog
