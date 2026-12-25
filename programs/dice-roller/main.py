#!/usr/bin/env python3
"""주사위 굴리기.

NdM 표기(예: 2d6, 1d20+3, 3d8-1)로 주사위를 굴려 개별 결과와 합계를 보여준다.
"""

import argparse
import random
import re
import sys

__author__ = "?"

PATTERN = re.compile(r"^\s*(\d+)\s*[dD]\s*(\d+)\s*([+-]\s*\d+)?\s*$")


def parse_notation(text: str) -> tuple[int, int, int]:
    """'2d6+3' 같은 표기를 (개수, 면수, 보정치)로 변환한다."""
    match = PATTERN.match(text)
    if not match:
        raise ValueError(
            f"주사위 표기 '{text}'를 이해할 수 없습니다. 예: 2d6, 1d20+3, 3d8-1"
        )
    count = int(match.group(1))
    sides = int(match.group(2))
    modifier = int(match.group(3).replace(" ", "")) if match.group(3) else 0
    if not 1 <= count <= 1000:
        raise ValueError("주사위 개수는 1~1000 사이여야 합니다.")
    if not 2 <= sides <= 10000:
        raise ValueError("주사위 면수는 2~10000 사이여야 합니다.")
    return count, sides, modifier


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dice-roller",
        description="NdM 표기로 주사위를 굴려 개별 결과와 합계를 출력합니다.",
        epilog="작성자: ?  예시: python3 main.py 2d6+3 --repeat 3",
    )
    parser.add_argument(
        "notation", nargs="?", default="1d6", metavar="표기",
        help="주사위 표기 (기본값: 1d6, 예: 2d6, 1d20+3)",
    )
    parser.add_argument(
        "-b", "--bonus", type=int, default=0, metavar="보너스",
        help="표기의 보정치에 추가로 더할 보너스 (기본값: 0)",
    )
    parser.add_argument(
        "-r", "--repeat", type=int, default=1, metavar="횟수",
        help="굴리기 반복 횟수 (기본값: 1, 1~100)",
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
        count, sides, modifier = parse_notation(args.notation)
        if not 1 <= args.repeat <= 100:
            raise ValueError("반복 횟수는 1~100 사이여야 합니다.")
    except ValueError as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 1

    rng = random.Random(args.seed)
    total_bonus = modifier + args.bonus
    print(f"주사위: {count}d{sides} (보정 {total_bonus:+d})")
    for round_no in range(1, args.repeat + 1):
        rolls = [rng.randint(1, sides) for _ in range(count)]
        subtotal = sum(rolls)
        total = subtotal + total_bonus
        prefix = f"{round_no}회차: " if args.repeat > 1 else ""
        detail = " + ".join(str(r) for r in rolls)
        if total_bonus:
            print(f"{prefix}[{detail}] = {subtotal} {total_bonus:+d} → 합계 {total}")
        else:
            print(f"{prefix}[{detail}] → 합계 {total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
