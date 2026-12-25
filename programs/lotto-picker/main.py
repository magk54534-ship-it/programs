#!/usr/bin/env python3
"""로또 번호 생성기.

1부터 45까지의 숫자 중 중복 없이 6개를 뽑는 세트를 생성한다.
이 프로그램은 통계 분석이나 당첨 예측을 하지 않으며, 순수한 무작위 추첨이다.
"""

import argparse
import random
import sys

__author__ = "?"


def parse_exclude(text: str) -> set[int]:
    """쉼표로 구분된 제외 번호 문자열을 정수 집합으로 변환한다."""
    if not text.strip():
        return set()
    result: set[int] = set()
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            value = int(part)
        except ValueError:
            raise ValueError(f"제외 번호 '{part}'는 정수가 아닙니다.") from None
        if not 1 <= value <= 45:
            raise ValueError(f"제외 번호 {value}는 1~45 범위를 벗어났습니다.")
        result.add(value)
    return result


def pick_sets(count: int, exclude: set[int], rng: random.Random) -> list[list[int]]:
    """중복 없는 번호 세트를 count개 생성한다."""
    pool = [n for n in range(1, 46) if n not in exclude]
    if len(pool) < 6:
        raise ValueError(
            f"제외 번호가 너무 많습니다. 남은 번호 {len(pool)}개로는 6개를 뽑을 수 없습니다."
        )
    return [sorted(rng.sample(pool, 6)) for _ in range(count)]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lotto-picker",
        description="로또 번호를 무작위로 생성합니다. (통계 분석·당첨 예측이 아닙니다)",
        epilog="작성자: ?  예시: python3 main.py --sets 5 --exclude 7,13",
    )
    parser.add_argument(
        "-n", "--sets", type=int, default=1, metavar="개수",
        help="생성할 세트 수 (기본값: 1, 1~100)",
    )
    parser.add_argument(
        "-e", "--exclude", default="", metavar="번호목록",
        help="제외할 번호를 쉼표로 구분해 입력 (예: 7,13,45)",
    )
    parser.add_argument(
        "--seed", type=int, default=None, metavar="시드",
        help="재현 가능한 결과를 위한 난수 시드 (선택)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if not 1 <= args.sets <= 100:
            raise ValueError("세트 수는 1~100 사이여야 합니다.")
        exclude = parse_exclude(args.exclude)
        rng = random.Random(args.seed)
        sets = pick_sets(args.sets, exclude, rng)
    except ValueError as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 1

    print("로또 번호 생성 결과 (1~45 중 중복 없이 6개)")
    if exclude:
        print(f"제외 번호: {', '.join(str(n) for n in sorted(exclude))}")
    for i, numbers in enumerate(sets, start=1):
        formatted = "  ".join(f"{n:2d}" for n in numbers)
        print(f"  {i:2d}세트: {formatted}")
    print("※ 이 결과는 순수 무작위 추첨이며, 통계 분석이나 당첨 보장이 아닙니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
