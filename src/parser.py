"""Синтаксический анализатор на базе pyparsing (вариант №8)."""

from dataclasses import dataclass
from typing import Any

import pyparsing as pp

pp.ParserElement.enable_packrat()


class ConfigSyntaxError(Exception):
    """Исключение при синтаксической или семантической ошибке."""


@dataclass(frozen=True)
class NumberNode:
    """Узел числового литерала в научной нотации."""

    raw: str
    value: float


@dataclass(frozen=True)
class ConstDeclNode:
    """Узел объявления константы на этапе трансляции."""

    name: str
    value: Any


@dataclass(frozen=True)
class ConstRefNode:
    """Узел вычисления константы по имени."""

    name: str


def _build_grammar() -> pp.ParserElement:
    """Построить грамматику учебного конфигурационного языка."""
    identifier = pp.Regex(r"[_a-zA-Z]+").set_name("identifier")
    sci_num = pp.Regex(r"[+-]?\d+\.?\d*[eE][+-]?\d+").set_name("number")
    sci_num.set_parse_action(
        lambda toks: NumberNode(raw=toks[0], value=float(toks[0]))
    )

    value = pp.Forward()

    const_ref = pp.Suppress("^[") + identifier + pp.Suppress("]")
    const_ref.set_parse_action(lambda toks: ConstRefNode(name=toks[0]))

    arr_items = pp.DelimitedList(value, delim=",", allow_trailing_delim=True)
    array_val = pp.Suppress("<<") + pp.Optional(arr_items) + pp.Suppress(">>")
    array_val.set_parse_action(lambda toks: [list(toks)])

    pair = identifier + pp.Suppress("=") + value + pp.Suppress(";")
    pair.set_parse_action(lambda toks: (toks[0], toks[1]))

    dict_val = pp.Suppress("@{") + pp.ZeroOrMore(pair) + pp.Suppress("}")
    dict_val.set_parse_action(lambda toks: dict(list(toks)))

    value <<= dict_val | array_val | const_ref | sci_num

    const_decl = (
        identifier + pp.Keyword("is") + value + pp.Suppress(";")
    )
    const_decl.set_parse_action(
        lambda toks: ConstDeclNode(name=toks[0], value=toks[2])
    )

    statement = const_decl | value
    program = pp.ZeroOrMore(statement) + pp.StringEnd()

    line_comment = pp.Regex(r"\|[^\n]*")
    block_comment = pp.Regex(r"/#[\s\S]*?#/")
    program.ignore(line_comment | block_comment)
    return program


def _evaluate_node(node: Any, constants: dict[str, Any]) -> Any:
    """Рекурсивно вычислить константные ссылки в AST."""
    if isinstance(node, ConstRefNode):
        if node.name not in constants:
            raise ConfigSyntaxError(f"Undefined constant: '{node.name}'")
        return constants[node.name]
    if isinstance(node, list):
        return [_evaluate_node(item, constants) for item in node]
    if isinstance(node, dict):
        return {k: _evaluate_node(v, constants) for k, v in node.items()}
    return node


def parse_config(source_text: str) -> Any:
    """Разобрать текст конфигурации и вычислить константы."""
    grammar = _build_grammar()
    try:
        nodes = grammar.parse_string(source_text, parse_all=True)
    except pp.ParseException as exc:
        raise ConfigSyntaxError(
            f"Syntax error at line {exc.lineno}, column {exc.col}: {exc.msg}"
        ) from exc

    constants: dict[str, Any] = {}
    values = []
    for node in nodes:
        if isinstance(node, ConstDeclNode):
            constants[node.name] = _evaluate_node(node.value, constants)
        else:
            values.append(_evaluate_node(node, constants))

    if not values:
        return {}
    if len(values) == 1:
        return values[0]
    return values
