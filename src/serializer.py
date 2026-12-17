"""Модуль преобразования словаря Python в текст формата TOML."""

from typing import Any
import tomli_w


def serialize_to_toml(data: dict[str, Any]) -> str:
    """Превращает словарь с настройками в готовую строку формата TOML."""
    """Библиотека tomli_w сама правильно расставляет кавычки, скобки и переносы"""
    return tomli_w.dumps(data)
