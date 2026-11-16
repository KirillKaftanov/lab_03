"""Модель учебной аудитории и проверка её полей."""

from dataclasses import dataclass

from .errors import InvalidClassroomError


@dataclass(frozen=True)
class Classroom:
    item_id: str
    name: str
    category: str
    year: int
    building: str
    capacity: int

    def __post_init__(self) -> None:
        if not isinstance(self.item_id, str) or not self.item_id.strip():
            raise InvalidClassroomError("ID должен быть непустой строкой.")

        if not isinstance(self.name, str) or not self.name.strip():
            raise InvalidClassroomError("Название должно быть непустой строкой.")

        if not isinstance(self.category, str) or not self.category.strip():
            raise InvalidClassroomError("Категория должна быть непустой строкой.")

        if type(self.year) is not int or self.year <= 0:
            raise InvalidClassroomError("Год должен быть положительным целым числом.")

        if not isinstance(self.building, str) or not self.building.strip():
            raise InvalidClassroomError("Корпус должен быть непустой строкой.")

        if type(self.capacity) is not int or self.capacity <= 0:
            raise InvalidClassroomError(
                "Вместимость должна быть положительным целым числом."
            )
