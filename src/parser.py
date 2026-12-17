"""Модуль синтаксического разбора учебного конфигурационного языка."""

from typing import Any
from lark import Lark, Transformer, UnexpectedInput
from lark.exceptions import VisitError

"""Описываем правила нашего учебного языка для библиотеки Lark"""
GRAMMAR = r"""
    start: statement*

    statement: NAME "<-" value   -> const_decl

    ?value: HEX_NUMBER           -> number
          | STRING               -> string
          | array
          | const_eval

    array: "[" [value (";" value)* ";"?] "]"

    const_eval: "." "(" NAME ")" "."

    HEX_NUMBER: /0[xX][0-9a-fA-F]+/
    STRING: /@"[^"]*"/
    NAME: /[_a-zA-Z][_a-zA-Z0-9]*/

    %import common.WS
    %ignore WS
"""


class ConfigParseError(Exception):
    """Собственный класс ошибки для синтаксических и логических сбоев."""


class ConfigTransformer(Transformer):
    """Класс, который превращает дерево разбора в обычный словарь Python."""

    def __init__(self) -> None:
        """Создаём пустой словарь для запоминания объявленных констант."""
        super().__init__()
        self.constants: dict[str, Any] = {}

    def number(self, items: list[Any]) -> int:
        """Переводит шестнадцатеричное число (0x1A) в обычное целое число."""
        token = str(items[0])
        return int(token, 16)

    def string(self, items: list[Any]) -> str:
        """Убирает символы @" в начале и " в конце, оставляя чистый текст."""
        token = str(items[0])
        return token[2:-1]

    def array(self, items: list[Any]) -> list[Any]:
        """Собирает все элементы внутри скобок [ ... ] в список Python."""
        return [item for item in items if item is not None]

    def const_eval(self, items: list[Any]) -> Any:
        """Находит константу по имени и возвращает её сохранённое значение."""
        name = str(items[0])
        if name not in self.constants:
            raise ConfigParseError(f"Неизвестная константа: {name}")
        return self.constants[name]

    def const_decl(self, items: list[Any]) -> tuple[str, Any]:
        """Сохраняет константу и возвращает пару (имя,значение)."""
        name = str(items[0])
        val = items[1]
        self.constants[name] = val
        return (name, val)

    def start(self, items: list[tuple[str, Any]]) -> dict[str, Any]:
        """Собирает все объявления из файла в единый итоговый словарь."""
        result: dict[str, Any] = {}
        for name, val in items:
            result[name] = val
        return result


def parse_config(source_text: str) -> dict[str, Any]:
    """Главная функция разбора: принимает текст, возвращает словарь данных."""
    """Настраиваем парсер по нашей грамматике"""
    parser = Lark(GRAMMAR, parser="lalr")
    transformer = ConfigTransformer()
    try:
        """Проверяем синтаксис и строим дерево, затем превращаем его в словарь"""
        tree = parser.parse(source_text)
        return transformer.transform(tree)
    except UnexpectedInput as error:
        """Если в тексте опечатка или неверный символ, сообщаем точную строку"""
        raise ConfigParseError(
            f"Синтаксическая ошибка в строке {error.line}, "
            f"столбце {error.column}"
        ) from error
    except VisitError as error:
        """Если ошибка возникла при подстановке несуществующей константы"""
        if isinstance(error.orig_exc, ConfigParseError):
            raise error.orig_exc from error
        raise ConfigParseError(str(error.orig_exc)) from error
