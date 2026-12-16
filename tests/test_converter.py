"""Модульные тесты для транслятора учебного конфигурационного языка."""

import unittest
from src.parser import ConfigParseError, parse_config
from src.serializer import serialize_to_toml


class TestConfigConverter(unittest.TestCase):
    """Набор автоматических проверок для всех конструкций языка."""

    def test_hex_numbers(self) -> None:
        """Проверяем перевод шестнадцатеричных чисел в обычные десятичные."""
        source = "a <- 0x10\nb <- 0XFF\nc <- 0x1a2B"
        result = parse_config(source)
        self.assertEqual(result, {"a": 16, "b": 255, "c": 6699})

    def test_strings(self) -> None:
        """Проверяем разбор строк с префиксом @ и пустых строк."""
        source = 'greeting <- @"Привет, мир!"\nempty <- @""'
        result = parse_config(source)
        self.assertEqual(result, {"greeting": "Привет, мир!", "empty": ""})

    def test_arrays_and_nesting(self) -> None:
        """Проверяем пустые, обычные и многоуровневые вложенные массивы."""
        source = (
            'empty_arr <- []\n'
            'single <- [0x0A]\n'
            'nested <- [[0x01; 0x02]; [@"a"; @"b";]; []]'
        )
        result = parse_config(source)
        expected = {
            "empty_arr": [],
            "single":[10],
            "nested": [[1, 2], ["a", "b"], []],
        }
        self.assertEqual(result, expected)

    def test_constants_evaluation(self) -> None:
        """Проверяем объявление констант и их подстановку внутри массивов."""
        source = (
            'base <- 0x64\n'
            'copy_base <- .(base).\n'
            'arr <- [.(base).; [.(copy_base).; @"ok"]]'
        )
        result = parse_config(source)
        expected = {
            "base": 100,
            "copy_base": 100,
            "arr": [100, [100, "ok"]],
        }
        self.assertEqual(result, expected)

    def test_toml_output(self) -> None:
        """Проверяем, что итоговый текст правильно формируется в формате TOML."""
        source = 'port <- 0x1F90\nhost <- @"127.0.0.1"\nflags <- [0x01; 0x02]'
        toml_text = serialize_to_toml(parse_config(source))
        self.assertIn("port = 8080", toml_text)
        self.assertIn('host = "127.0.0.1"', toml_text)
        self.assertIn("flags = [", toml_text)

    def test_syntax_errors(self) -> None:
        """Проверяем, что программа ловит ошибки синтаксиса и неизвестные имена."""
        with self.assertRaises(ConfigParseError):
            parse_config("bad_num <- 123")
        with self.assertRaises(ConfigParseError):
            parse_config('bad_str <- "no_at"')
        with self.assertRaises(ConfigParseError):
            parse_config("bad_arr <- [0x01, 0x02]")
        with self.assertRaises(ConfigParseError):
            parse_config("unknown <- .(missing_const).")


if __name__ == "__main__":
    unittest.main()
