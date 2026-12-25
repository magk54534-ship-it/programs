#!/usr/bin/env python3
"""안전한 계산기.

eval을 쓰지 않고 ast 모듈로 식을 파싱해 허용된 연산·함수·변수만 평가한다.
"""

import argparse
import ast
import math
import operator
import sys

__author__ = "?"

FUNCTIONS = {
    "sqrt": math.sqrt, "log": math.log, "log10": math.log10,
    "log2": math.log2, "exp": math.exp, "sin": math.sin, "cos": math.cos,
    "tan": math.tan, "asin": math.asin, "acos": math.acos, "atan": math.atan,
    "abs": abs, "round": round, "floor": math.floor, "ceil": math.ceil,
    "min": min, "max": max,
}
CONSTANTS = {"pi": math.pi, "e": math.e, "tau": math.tau}
BIN_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod, ast.Pow: operator.pow,
}
UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def evaluate(node: ast.AST, variables: dict[str, float]) -> float:
    """AST 노드를 재귀적으로 평가한다. 허용되지 않은 문법은 오류로 처리한다."""
    if isinstance(node, ast.Expression):
        return evaluate(node.body, variables)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return float(node.value)
        raise ValueError("숫자 상수만 사용할 수 있습니다.")
    if isinstance(node, ast.Name):
        if node.id in variables:
            return variables[node.id]
        if node.id in CONSTANTS:
            return CONSTANTS[node.id]
        raise ValueError(f"알 수 없는 변수입니다: {node.id} (--var {node.id}=값 으로 지정하세요)")
    if isinstance(node, ast.BinOp) and type(node.op) in BIN_OPS:
        left = evaluate(node.left, variables)
        right = evaluate(node.right, variables)
        try:
            return float(BIN_OPS[type(node.op)](left, right))
        except ZeroDivisionError:
            raise ValueError("0으로 나눌 수 없습니다.") from None
        except OverflowError:
            raise ValueError("계산 결과가 너무 큽니다.") from None
    if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPS:
        return float(UNARY_OPS[type(node.op)](evaluate(node.operand, variables)))
    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in FUNCTIONS:
            allowed = ", ".join(sorted(FUNCTIONS))
            raise ValueError(f"사용할 수 있는 함수만 호출할 수 있습니다: {allowed}")
        if node.keywords:
            raise ValueError("키워드 인자는 사용할 수 없습니다.")
        args = [evaluate(arg, variables) for arg in node.args]
        try:
            return float(FUNCTIONS[node.func.id](*args))
        except (ValueError, TypeError, OverflowError) as exc:
            raise ValueError(f"함수 {node.func.id}() 계산 오류: {exc}") from None
    raise ValueError(f"허용되지 않은 문법입니다: {type(node).__name__}")


def parse_variables(pairs: list[str]) -> dict[str, float]:
    """--var x=3 형태의 변수 지정을 파싱한다."""
    variables: dict[str, float] = {}
    for pair in pairs:
        if "=" not in pair:
            raise ValueError(f"변수 지정 형식이 잘못됐습니다: '{pair}' (예: --var x=3)")
        name, _, value = pair.partition("=")
        name = name.strip()
        if not name.isidentifier():
            raise ValueError(f"변수 이름이 올바르지 않습니다: '{name}'")
        if name in CONSTANTS or name in FUNCTIONS:
            raise ValueError(f"'{name}'은(는) 예약된 이름이라 변수로 쓸 수 없습니다.")
        try:
            variables[name] = float(value)
        except ValueError:
            raise ValueError(f"변수 {name}의 값 '{value}'는 숫자가 아닙니다.") from None
    return variables


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="calculator-plus",
        description="안전한 AST 평가로 수식을 계산합니다. (eval 사용 안 함)",
        epilog="작성자: ?  예시: python3 main.py \"sqrt(x) + log10(100)\" --var x=16",
    )
    parser.add_argument("expression", metavar="수식", help="계산할 수식 (따옴표로 감싸세요)")
    parser.add_argument(
        "--var", action="append", default=[], metavar="이름=값",
        help="변수 지정, 여러 번 사용 가능 (예: --var x=3 --var y=4)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        variables = parse_variables(args.var)
        tree = ast.parse(args.expression, mode="eval")
        result = evaluate(tree, variables)
    except SyntaxError:
        print(f"오류: 수식 문법이 잘못됐습니다: {args.expression}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 1

    if result == int(result) and abs(result) < 1e15:
        print(f"{args.expression} = {int(result)}")
    else:
        print(f"{args.expression} = {result:.10g}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
