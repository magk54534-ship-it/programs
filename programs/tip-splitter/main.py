#!/usr/bin/env python3
"""더치페이(팁 포함 금액 나누기) 계산기."""

import argparse
import math
import sys

__author__ = "?"


def split(total: float, people: int, tip_percent: float,
          round_unit: int) -> tuple[float, float, int, int]:
    """(팁, 총액, 1인당 금액, 거스름/여유분)을 반환한다.

    1인당 금액은 round_unit 단위로 올림해, 모인 돈이 총액보다 부족하지 않게 한다.
    """
    tip = total * tip_percent / 100
    grand = total + tip
    exact_per_person = grand / people
    if round_unit > 1:
        per_person = math.ceil(exact_per_person / round_unit) * round_unit
    else:
        per_person = math.ceil(exact_per_person)
    collected = per_person * people
    leftover = collected - math.ceil(grand)
    return tip, grand, per_person, leftover


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tip-splitter",
        description="팁을 포함한 총액을 인원수대로 나누고 반올림 단위를 적용합니다.",
        epilog="작성자: ?  예시: python3 main.py 85000 --people 4 --tip-percent 10 --round-unit 100",
    )
    parser.add_argument("total", type=float, metavar="금액", help="팁 전 총 금액 (원)")
    parser.add_argument(
        "-p", "--people", type=int, default=2, metavar="인원",
        help="나눌 인원수 (기본값: 2)",
    )
    parser.add_argument(
        "-t", "--tip-percent", type=float, default=0.0, metavar="퍼센트",
        help="팁 비율 %% (기본값: 0)",
    )
    parser.add_argument(
        "-r", "--round-unit", type=int, default=100, metavar="단위",
        help="1인당 금액 올림 단위, 원 (기본값: 100, 1이면 1원 단위)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.total < 0:
            raise ValueError("금액은 0 이상이어야 합니다.")
        if args.people < 1:
            raise ValueError("인원수는 1 이상이어야 합니다.")
        if not 0 <= args.tip_percent <= 100:
            raise ValueError("팁 비율은 0~100% 사이여야 합니다.")
        if args.round_unit < 1:
            raise ValueError("반올림 단위는 1 이상이어야 합니다.")
    except ValueError as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 1

    tip, grand, per_person, leftover = split(
        args.total, args.people, args.tip_percent, args.round_unit)
    print(f"원래 금액:   {args.total:,.0f}원")
    print(f"팁 ({args.tip_percent:g}%):   {tip:,.0f}원")
    print(f"팁 포함 총액: {grand:,.0f}원")
    print(f"인원수: {args.people}명, 올림 단위: {args.round_unit:,}원")
    print(f"1인당 금액:  {per_person:,}원")
    print(f"모이는 금액: {per_person * args.people:,}원 (여유분 {leftover:,}원)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
