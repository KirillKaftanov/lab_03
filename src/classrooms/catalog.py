"""Каталог учебных аудиторий и поиск по нему."""

from collections.abc import Iterator

from .classroom import Classroom
from .errors import DuplicateIdError, InvalidClassroomError, ItemNotFoundError


class Catalog:
    """Хранит аудитории и перебирает их в порядке добавления."""

    def __init__(self) -> None:
        self._items: dict[str, Classroom] = {}

    def add(self, item: Classroom) -> None:
        if not isinstance(item, Classroom):
            raise InvalidClassroomError("В каталог можно добавить только аудиторию.")

        if item.item_id in self._items:
            raise DuplicateIdError(f"Аудитория с ID {item.item_id!r} уже есть.")

        self._items[item.item_id] = item

    def get(self, item_id: str) -> Classroom:
        try:
            return self._items[item_id]
        except KeyError:
            raise ItemNotFoundError(f"Аудитория с ID {item_id!r} не найдена.") from None

    def remove(self, item_id: str) -> None:
        try:
            del self._items[item_id]
        except KeyError:
            raise ItemNotFoundError(f"Аудитория с ID {item_id!r} не найдена.") from None

    def find_by_category(self, category: str) -> list[Classroom]:
        result = []
        for item in self:
            if item.category == category:
                result.append(item)
        return result

    def find_by_name(self, query: str) -> list[Classroom]:
        query = query.casefold()
        result = []
        for item in self:
            if query in item.name.casefold():
                result.append(item)
        return result

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[Classroom]:
        return iter(self._items.values())

    def __contains__(self, item_id: str) -> bool:
        return item_id in self._items
