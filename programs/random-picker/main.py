#!/usr/bin/env python3
"""랜덤 추첨기.

항목을 명령행이나 파일에서 받아 가중치를 적용해 무작위로 뽑는다.
"""

import argparse
import random
import sys
from pathlib import Path

__author__ = "?"


def load_items(args: argparse.Namespace) -> list[str]:
    """명령행 항목과 파일 항목을 합친다. 파일은 한 줄에 하나씩 적는다."""
    items = list(args.items)
    if args.file:
        try:
            lines = Path(args.file).read_text(encoding="utf-8").splitlines()
        except OSError as exc:
            raise ValueError(f"파일을 읽을 수 없습니다: {args.file} ({exc})") from None
        items.extend(line.strip() for line in lines if line.strip())
    if not items:
        raise ValueError("추첨할 항목이 없습니다. 항목을 입력하거나 --file을 지정하세요.")
    return items


def parse_weights(text: str | None, size: int) -> list[float]:
    """가중치 문자열을 검증해 실수 목록으로 변환한다."""
    if text is None:
        return [1.0] * size
    try:
        weights = [float(part.strip()) for part in text.split(",") if part.strip()]
    except ValueError:
        raise ValueError("가중치는 쉼표로 구분된 숫자여야 합니다. 예: 3,1,1") from None
    if len(weights) != size:
        raise ValueError(f"가중치 개수({len(weights)})가 항목 개수({size})와 다릅니다.")
    if any(w <= 0 for w in weights):
        raise ValueError("가중치는 모두 0보다 커야 합니다.")
    return weights


def pick(items: list[str], weights: list[float], count: int,
         allow_duplicates: bool, rng: random.Random) -> list[str]:
    """가중 추첨을 수행한다. 중복 불허 시 가중 비복원 추출을 한다."""
    if allow_duplicates:
        return rng.choices(items, weights=weights, k=count)
    if count > len(items):
        raise ValueError(
            f"중복 없이 {count}개를 뽑을 수 없습니다. 항목이 {len(items)}개뿐입니다. "
            "중복을 허용하려면 --allow-duplicates를 사용하세요."
        )
    remaining_items = list(items)
    remaining_weights = list(weights)
    result: list[str] = []
    for _ in range(count):
        chosen = rng.choices(remaining_items, weights=remaining_weights, k=1)[0]
        index = remaining_items.index(chosen)
        result.append(chosen)
        del remaining_items[index]
        del remaining_weights[index]
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="random-picker",
        description="항목 목록에서 가중치를 적용해 무작위로 추첨합니다.",
        epilog="작성자: ?  예시: python3 main.py 사과 바나나 포도 --count 2",
    )
    parser.add_argument("items", nargs="*", metavar="항목", help="추첨할 항목들")
    parser.add_argument(
        "-f", "--file", metavar="파일",
        help="항목 파일 경로 (한 줄에 항목 하나, 빈 줄 무시)",
    )
    parser.add_argument(
        "-w", "--weights", metavar="가중치",
        help="항목 순서대로 쉼표로 구분한 가중치 (예: 3,1,1)",
    )
    parser.add_argument(
        "-n", "--count", type=int, default=1, metavar="개수",
        help="뽑을 개수 (기본값: 1)",
    )
    parser.add_argument(
        "--allow-duplicates", action="store_true",
        help="중복 뽑기를 허용합니다 (기본값: 중복 없음)",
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
        if args.count < 1:
            raise ValueError("뽑을 개수는 1 이상이어야 합니다.")
        items = load_items(args)
        weights = parse_weights(args.weights, len(items))
        result = pick(items, weights, args.count, args.allow_duplicates,
                      random.Random(args.seed))
    except ValueError as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 1

    print(f"전체 항목 {len(items)}개 중 {len(result)}개 추첨 결과:")
    for i, item in enumerate(result, start=1):
        print(f"  {i}. {item}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
