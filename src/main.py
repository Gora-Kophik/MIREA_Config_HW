"""Главный модуль запуска консольной утилиты."""

import argparse
import sys
from pathlib import Path
from src.parser import ConfigParseError, parse_config
from src.serializer import serialize_to_toml


def parse_arguments() -> argparse.Namespace:
    """Считывает параметры, переданные при запуске программы в терминале."""
    """Создаём обработчик аргументов командной строки"""
    parser = argparse.ArgumentParser(
        description="Транслятор учебного конфигурационного языка в TOML."
    )
    """Указываем, что программа обязательно ждёт путь к файлу после флага -i"""
    parser.add_argument(
        "-i",
        "--input",
        type=str,
        required=True,
        help="Путь к входному файлу с конфигурацией.",
    )
    return parser.parse_args()


def read_input_file(file_path: str) -> str:
    """Проверяет существование файла и считывает из него весь текст."""
    """Превращаем обычную строку с путём в объект Path для удобной проверки"""
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Файл не найден: {file_path}")
    return path.read_text(encoding="utf-8")


def main() -> None:
    """Основная функция, управляющая всем процессом работы программы."""
    try:
        """Шаг 1: узнаём путь к файлу из командной строки"""
        args = parse_arguments()
        """Шаг 2: читаем текст из этого файла"""
        source_text = read_input_file(args.input)
        """Шаг 3: разбираем текст и переводим его в формат TOML"""
        parsed_data = parse_config(source_text)
        toml_output = serialize_to_toml(parsed_data)
        """Шаг 4: печатаем готовый результат в стандартный вывод (консоль)"""
        sys.stdout.write(toml_output)
    except (FileNotFoundError, ConfigParseError) as error:
        """Если файл не найден или в нём ошибка — пишем в поток ошибок (stderr)"""
        sys.stderr.write(f"Ошибка: {error}\n")
        sys.exit(1)
    except Exception as error:
        """На случай любых других непредвиденных сбоев"""
        sys.stderr.write(f"Непредвиденная ошибка: {error}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
