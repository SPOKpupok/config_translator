"""Интерфейс командной строки транслятора конфигурации в XML."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from parser import ConfigSyntaxError, parse_config
from xml_serializer import to_xml_string


def build_arg_parser() -> argparse.ArgumentParser:
    """Создать парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Translate educational config language to XML (Variant 8)"
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        help="Path to input configuration file",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="Path to output XML file",
    )
    return parser


def main(argv=None) -> int:
    """Запустить трансляцию из входного файла в выходной XML."""
    args = build_arg_parser().parse_args(argv)
    input_path = Path(args.input)
    if not input_path.is_file():
        print(f"Error: input file not found: {input_path}", file=sys.stderr)
        return 1
    source_text = input_path.read_text(encoding="utf-8")
    try:
        parsed_data = parse_config(source_text)
    except ConfigSyntaxError as exc:
        print(f"Syntax error: {exc}", file=sys.stderr)
        return 1
    xml_output = to_xml_string(parsed_data)
    Path(args.output).write_text(xml_output, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
