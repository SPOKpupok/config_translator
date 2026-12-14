from typing import Any
from xml.etree import ElementTree as element_tree

from parser import NumberNode


def _append_value(parent: element_tree.Element, value: Any) -> None:
    """Рекурсивно добавить узел значения в XML-дерево."""
    if isinstance(value, NumberNode):
        parent.set("type", "number")
        parent.text = value.raw
    elif isinstance(value, list):
        parent.set("type", "array")
        for item in value:
            child = element_tree.SubElement(parent, "item")
            _append_value(child, item)
    elif isinstance(value, dict):
        parent.set("type", "dict")
        for key, item in value.items():
            child = element_tree.SubElement(parent, "entry", name=key)
            _append_value(child, item)
    else:
        parent.text = str(value)


def to_xml_string(data: Any) -> str:
    """Преобразовать структуру конфигурации в отформатированный XML."""
    root = element_tree.Element("config")
    _append_value(root, data)
    tree = element_tree.ElementTree(root)
    element_tree.indent(tree, space="  ")
    return (
        element_tree.tostring(root, encoding="unicode", xml_declaration=True)
        + "\n"
    )