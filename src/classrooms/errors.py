'''Исключения каталога учебных аудиторий.'''

class CatalogError(Exception):
    """Базовая ошибка каталога."""


class InvalidClassroomError(CatalogError):
    """Данные аудитории не прошли проверку."""


class DuplicateIdError(CatalogError):
    """Аудитория с таким ID уже есть в каталоге."""


class ItemNotFoundError(CatalogError):
    """Аудитория с указанным ID отсутствует в каталоге."""


class UnsupportedVersionError(CatalogError):
    """Версия формата файла не поддерживается."""


class CorruptedFileError(CatalogError):
    """Файл каталога повреждён."""
