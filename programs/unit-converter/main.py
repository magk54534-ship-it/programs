#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""단위 변환 도구.

길이·무게·온도·데이터·속도 단위를 서로 변환한다.
한국어 단위 이름(킬로미터, 킬로그램 등)도 사용할 수 있다.
"""
__author__ = "?"

import argparse
import sys

# 각 카테고리: 단위 -> 기준 단위로의 배율 (온도는 별도 처리)
CATEGORIES = {
    "길이": {
        "mm": 0.001, "cm": 0.01, "m": 1.0, "km": 1000.0,
        "in": 0.0254, "ft": 0.3048, "yd": 0.9144, "mi": 1609.344,
    },
    "무게": {
        "mg": 0.001, "g": 1.0, "kg": 1000.0, "t": 1_000_000.0,
        "oz": 28.349523125, "lb": 453.59237,
    },
    "데이터": {
        "b": 1.0, "kb": 1024.0, "mb": 1024.0 ** 2, "gb": 1024.0 ** 3,
        "tb": 1024.0 ** 4, "bit": 0.125,
    },
    "속도": {  # 기준: m/s
        "m/s": 1.0, "km/h": 1000 / 3600, "mph": 0.44704, "kn": 0.514444,
    },
}
ALIASES = {
    "밀리미터": "mm", "센티미터": "cm", "미터": "m", "킬로미터": "km",
    "인치": "in", "피트": "ft", "야드": "yd", "마일": "mi",
    "밀리그램": "mg", "그램": "g", "킬로그램": "kg", "톤": "t",
    "온스": "oz", "파운드": "lb",
    "바이트": "b", "킬로바이트": "kb", "메가바이트": "mb",
    "기가바이트": "gb", "테라바이트": "tb", "비트": "bit",
    "섭씨": "c", "화씨": "f", "켈빈": "k",
    "노트": "kn",
}
TEMPERATURE_UNITS = {"c", "f", "k"}


def normalize(unit):
    key = unit.strip().lower().replace("°", "")
    return ALIASES.get(key, key)


def find_category(unit):
    if unit in TEMPERATURE_UNITS:
        return "온도"
    for name, table in CATEGORIES.items():
        if unit in table:
            return name
    return None


def convert_temperature(value, src, dst):
    celsius = {"c": value, "f": (value - 32) * 5 / 9, "k": value - 273.15}[src]
    return {"c": celsius, "f": celsius * 9 / 5 + 32, "k": celsius + 273.15}[dst]


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="unit-converter",
        description="길이·무게·온도·데이터·속도 단위를 변환하는 도구입니다.",
        epilog="작성자: ?  예) python main.py 100 km mi / python main.py 36.5 c f / python main.py --list",
    )
    parser.add_argument("value", nargs="?", type=float, help="변환할 값")
    parser.add_argument("from_unit", nargs="?", help="원래 단위 (예: km, 킬로그램, c)")
    parser.add_argument("to_unit", nargs="?", help="변환할 단위 (예: mi, lb, f)")
    parser.add_argument("--list", action="store_true", help="지원 단위 목록 출력")
    return parser.parse_args(argv)


def print_units():
    for name, table in CATEGORIES.items():
        print(f"{name}: {', '.join(table)}")
    print("온도: c(섭씨), f(화씨), k(켈빈)")
    print("한국어 이름도 가능: 킬로미터, 킬로그램, 섭씨, 기가바이트 등")


def main(argv=None):
    args = parse_args(argv)
    if args.list:
        print_units()
        return 0
    if args.value is None or not args.from_unit or not args.to_unit:
        print("오류: 값과 두 단위를 모두 입력하세요. 예) python main.py 100 km mi", file=sys.stderr)
        print("지원 단위는 --list 로 확인할 수 있습니다.", file=sys.stderr)
        return 2

    src, dst = normalize(args.from_unit), normalize(args.to_unit)
    src_cat, dst_cat = find_category(src), find_category(dst)
    if src_cat is None or dst_cat is None:
        unknown = args.from_unit if src_cat is None else args.to_unit
        print(f"오류: 알 수 없는 단위입니다: {unknown} (--list 참고)", file=sys.stderr)
        return 1
    if src_cat != dst_cat:
        print(f"오류: 서로 다른 종류는 변환할 수 없습니다 ({src_cat} → {dst_cat}).", file=sys.stderr)
        return 1

    if src_cat == "온도":
        if src == "k" and args.value < 0:
            print("오류: 켈빈 온도는 0보다 작을 수 없습니다.", file=sys.stderr)
            return 1
        result = convert_temperature(args.value, src, dst)
    else:
        table = CATEGORIES[src_cat]
        result = args.value * table[src] / table[dst]

    print(f"{args.value:g} {src} = {result:,.6g} {dst}  ({src_cat})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
