"""Тесты модели учебной аудитории."""

from dataclasses import is_dataclass, replace

import pytest

from src.classrooms.classroom import Classroom
from src.classrooms.errors import InvalidClassroomError


@pytest.fixture
def classroom() -> Classroom:
    return Classroom(
        item_id="3-201",
        name="Аудитория 201",
        category="Лекционная",
        year=2020,
        building="Корпус 3",
        capacity=30,
    )


def test_create_classroom(classroom: Classroom) -> None:
    assert is_dataclass(classroom)
    assert classroom.item_id == "3-201"
    assert classroom.name == "Аудитория 201"
    assert classroom.category == "Лекционная"
    assert classroom.year == 2020
    assert classroom.building == "Корпус 3"
    assert classroom.capacity == 30


@pytest.mark.parametrize("field", ["item_id", "name", "category", "building"])
@pytest.mark.parametrize("value", ["", "   ", 123])
def test_invalid_classroom_text_field(
    classroom: Classroom, field: str, value: object
) -> None:
    with pytest.raises(InvalidClassroomError):
        replace(classroom, **{field: value})  # type: ignore[arg-type]


@pytest.mark.parametrize("field", ["year", "capacity"])
@pytest.mark.parametrize("value", [0, -1, "30", 30.5, True])
def test_invalid_classroom_number_field(
    classroom: Classroom, field: str, value: object
) -> None:
    with pytest.raises(InvalidClassroomError):
        replace(classroom, **{field: value})  # type: ignore[arg-type]
