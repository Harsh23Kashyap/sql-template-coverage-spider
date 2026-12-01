"""Soft templates after Appendix D of arXiv 2603.25568v1, reimplemented with sqlglot.

Reading chosen for the Appendix B Example 5 conflict: rule D1 wins, so CTE names and
aliases also become `variable`.
"""
import re

import sqlglot
from sqlglot import exp

VAR = "variable"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}([ T]\d{2}:\d{2}(:\d{2})?)?$")
COMMUTATIVE = (exp.And, exp.Or, exp.EQ, exp.NEQ, exp.Add, exp.Mul)


class ParseFailure(Exception):
    pass


def _requote(sql):
    """Spider writes string values in double quotes; SQLite reads them as strings when no column matches."""
    return re.sub(r'"((?:[^"]|"")*)"', lambda m: "'" + m.group(1).replace("'", "''") + "'", sql)


def _parse(sql):
    try:
        tree = sqlglot.parse_one(_requote(sql), read="sqlite")
    except sqlglot.errors.ParseError as e:
        raise ParseFailure(str(e)) from e
    if tree is None:
        raise ParseFailure("empty")
    return tree


def _literal(node):
    if isinstance(node, exp.Null):
        return exp.var("others")
    if isinstance(node, exp.Boolean):
        return exp.var("boolean")
    if isinstance(node, exp.Literal):
        if node.is_string:
            return exp.var("date" if DATE_RE.match(node.this) else "string")
        return exp.var("num")
    return None


def _soft(node):
    lit = _literal(node)
    if lit is not None:
        return lit
    if isinstance(node, exp.Column):
        if isinstance(node.this, exp.Star):
            return exp.Star()
        return exp.column(VAR)
    if isinstance(node, exp.Table):
        node.set("this", exp.to_identifier(VAR))
        node.set("db", None)
        node.set("catalog", None)
        return node
    if isinstance(node, exp.TableAlias):
        node.set("this", exp.to_identifier(VAR))
        node.set("columns", [])
        return node
    if isinstance(node, exp.Alias):
        node.set("alias", exp.to_identifier(VAR))
        return node
    return node


def _drop_table_aliases(node):
    if isinstance(node, exp.Table) and node.args.get("alias") is not None:
        node.set("alias", None)
    return node


def _sort_commutative(node):
    if isinstance(node, COMMUTATIVE):
        left, right = node.this, node.expression
        if left is not None and right is not None and left.sql() > right.sql():
            node.set("this", right)
            node.set("expression", left)
    return node


def _flatten_sort_connectives(node):
    """Sort the full operand list of a chain of AND (or OR), not just each pair."""
    for kind in (exp.And, exp.Or):
        if isinstance(node, kind) and not isinstance(node.parent, kind):
            parts = sorted(node.flatten(), key=lambda e: e.sql())
            out = parts[0]
            for p in parts[1:]:
                out = kind(this=out, expression=p)
            return out
    return node


def soft_template(sql, canonical=()):
    """Return the soft template string for one SQL query.

    canonical: subset of {"drop_alias", "sort_ops"}; empty is the paper's pipeline.
    """
    tree = _parse(sql)
    tree = tree.transform(_soft, copy=True)
    if "drop_alias" in canonical:
        tree = tree.transform(_drop_table_aliases, copy=False)
    if "sort_ops" in canonical:
        tree = tree.transform(_flatten_sort_connectives, copy=False)
        tree = tree.transform(_sort_commutative, copy=False)
    out = tree.sql(dialect="sqlite", normalize_functions="upper")
    return re.sub(r"\s+", " ", out).strip()
