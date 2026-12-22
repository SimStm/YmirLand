"""Small arithmetic language for terrain parameters. Never execute user code."""
import ast
import math
import operator
import re

from .features import FeatureError

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def resolve(graph, settings):
    values = {k: settings[k] for k in ("seed", "relief", "roughness")}
    definitions = {}
    visiting = set()
    for line in graph.get("variables", "").splitlines():
        if not line.strip():
            continue
        name, _, expression = line.partition("=")
        name = name.strip()
        if not re.fullmatch("[a-zA-Z][a-zA-Z0-9_]{0,31}", name) or not expression.strip():
            raise FeatureError("Expected name = expression")
        if name in values or name in definitions or len(definitions)>=32:
            raise FeatureError("Duplicate, reserved or excess variable: "+name)
        definitions[name] = expression

    def lookup(name):
        if name in values:
            return values[name]
        if name in visiting:
            raise FeatureError("Variable cycle: "+name)
        if name not in definitions:
            raise FeatureError("Undefined variable: "+name)
        visiting.add(name)
        values[name] = arithmetic(definitions[name])
        visiting.remove(name)
        return values[name]

    def visit(node):
        if isinstance(node, ast.Name):
            return lookup(node.id)
        if isinstance(node, ast.Constant) and type(node.value) in (float,int):
            return float(node.value)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub,ast.UAdd)):
            return (-1 if isinstance(node.op,ast.USub) else 1)*visit(node.operand)
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](visit(node.left),visit(node.right))
        raise FeatureError("Only numbers, variables and + - * / are supported")

    def arithmetic(text):
        try:
            if len(text)>160:
                raise FeatureError("Expression too long")
            value = visit(ast.parse(text.strip(), mode="eval").body)
            if math.isfinite(value) and abs(value)<=1e9:
                return value
        except (SyntaxError, ArithmeticError, RecursionError, ValueError):
            pass
        raise FeatureError("Invalid expression: "+text[:80])

    for name in definitions:
        lookup(name)
    nodes = []
    for i, node in enumerate(graph["nodes"]):
        if node.get("expression","").strip():
            amount = round(arithmetic(node["expression"]))
            limit = 30 if node["op"]=="thermal" else 100
            if not 0<=amount<=limit:
                raise FeatureError(f"Node {i+1}: expected 0–{limit}, got {amount}")
            node = {**node, "amount": amount}
        nodes.append(node)
    return nodes
