"""Модульные и интеграционные тесты транслятора (вариант №8)."""

import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as element_tree
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src"))

from parser import ConfigSyntaxError, NumberNode, parse_config
from xml_serializer import to_xml_string


class TestConfigLanguageVar8(unittest.TestCase):
    """Тесты всех синтаксических конструкций и обработки ошибок."""

    def test_numbers_and_comments(self):
        """Проверка научной нотации чисел и обоих видов комментариев."""
        text = """
        | Однострочный комментарий
        /# Многострочный
           комментарий #/
        << +1.5e-3, -42E+2, 10.e0, 0e0 >>
        """
        result = parse_config(text)
        expected = [
            NumberNode("+1.5e-3", 1.5e-3),
            NumberNode("-42E+2", -4200.0),
            NumberNode("10.e0", 10.0),
            NumberNode("0e0", 0.0),
        ]
        self.assertEqual(result, expected)

    def test_nested_dicts_and_arrays(self):
        """Проверка вложенных словарей и массивов."""
        text = """
        @{
            alpha = 1.0e+1;
            nested = @{
                matrix = << << 1e0, 2e0 >>, << 3e0, 4e0 >> >>;
            };
        }
        """
        result = parse_config(text)
        self.assertEqual(result["alpha"], NumberNode("1.0e+1", 10.0))
        matrix = result["nested"]["matrix"]
        self.assertEqual(len(matrix), 2)
        self.assertEqual(matrix[1][0], NumberNode("3e0", 3.0))

    def test_constants_declaration_and_evaluation(self):
        """Проверка объявления констант (is) и вычисления (^[имя])."""
        text = """
        limit is 2.5e+4;
        pair is << ^[limit], -1.0e-2 >>;
        @{
            max_limit = ^[limit];
            bounds = ^[pair];
        }
        """
        result = parse_config(text)
        self.assertEqual(result["max_limit"], NumberNode("2.5e+4", 25000.0))
        self.assertEqual(result["bounds"][1], NumberNode("-1.0e-2", -0.01))

    def test_xml_serialization(self):
        """Проверка корректности генерации выходного XML."""
        text = """
        rate is 5.0e-2;
        @{
            lr = ^[rate];
            steps = << 1e2, 2e2 >>;
        }
        """
        xml_str = to_xml_string(parse_config(text))
        root = element_tree.fromstring(xml_str)
        self.assertEqual(root.tag, "config")
        self.assertEqual(root.attrib.get("type"), "dict")
        entries = root.findall("entry")
        self.assertEqual(entries[0].attrib["name"], "lr")
        self.assertEqual(entries[0].text, "5.0e-2")

    def test_syntax_and_undefined_constant_errors(self):
        """Проверка выявления синтаксических ошибок и неизвестных констант."""
        with self.assertRaises(ConfigSyntaxError):
            parse_config("@{ bad_number = 123; }")
        with self.assertRaises(ConfigSyntaxError):
            parse_config("@{ bad_name_1 = 1e2; }")
        with self.assertRaises(ConfigSyntaxError):
            parse_config("@{ missing = ^[unknown_const]; }")

    def test_cli_examples(self):
        """Проверка работы CLI на двух примерах из предметных областей."""
        cli_path = ROOT_DIR / "src" / "cli.py"
        for name in ("astrophysics.conf", "neural_net.conf"):
            in_file = ROOT_DIR / "examples" / name
            with tempfile.TemporaryDirectory() as tmpdir:
                out_file = Path(tmpdir) / "out.xml"
                proc = subprocess.run(
                    [
                        sys.executable,
                        str(cli_path),
                        "-i",
                        str(in_file),
                        "-o",
                        str(out_file),
                    ],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(proc.returncode, 0, proc.stderr)
                root = element_tree.parse(out_file).getroot()
                self.assertEqual(root.tag, "config")


if __name__ == "__main__":
    unittest.main()
