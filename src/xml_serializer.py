"""Сериализатор разобранной конфигурации в формат XML."""

import xml.etree.ElementTree as ET
from typing import Any

from parser import NumberNode


def _append_value(parent: ET.Element, value: Any) -> None:
    """Рекурсивно добавить узел значения в XML-дерево."""
    if isinstance(value, NumberNode):
        parent.set("type", "number")
        parent.text = value.raw
    elif isinstance(value, list):
        parent.set("type", "array")
        for item in value:
            child = ET.SubElement(parent, "item")
            _append_value(child, item)
    elif isinstance(value, dict):
        parent.set("type", "dict")
        for key, item in value.items():
            child = ET.SubElement(parent, "entry", name=key)
            _append_value(child, item)
    else:
        parent.text = str(value)


def to_xml_string(data: Any) -> str:
    """Преобразовать структуру конфигурации в отформатированный XML."""
    root = ET.Element("config")
    _append_value(root, data)
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    return ET.tostring(root, encoding="unicode", xml_declaration=True) + "\n"
