"""Загружает каталог аудиторий из JSON и сохраняет его в другой файл."""

from pathlib import Path

from .storage import load_catalog, save_catalog


def main() -> None:
    """Загружает каталог, сохраняет его и выводит результат."""
    input_path = Path("catalog_input.json")
    output_path = Path("catalog_output.json")

    catalog = load_catalog(input_path)
    catalog.remove("2-101")
    save_catalog(catalog, output_path)

    print(output_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
