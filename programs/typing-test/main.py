#!/usr/bin/env python3
"""타자 연습.

내장 문장을 제시하고 입력 시간과 정확도를 측정해 속도(분당 글자 수)를 계산한다.
"""

import argparse
import random
import sys
import time

__author__ = "?"

SENTENCES = [
    "오늘도 맑은 하늘 아래에서 기분 좋은 하루를 시작합니다.",
    "천천히 정확하게 입력하는 습관이 빠른 타자의 비결입니다.",
    "작은 노력이 모이면 언젠가 큰 성과로 이어집니다.",
    "책상 위의 따뜻한 차 한 잔이 마음을 편안하게 합니다.",
    "새로운 기술을 배우는 일은 언제나 즐거운 도전입니다.",
    "The quick brown fox jumps over the lazy dog.",
    "Practice makes progress, not perfection.",
    "A journey of a thousand miles begins with a single step.",
]


def measure(target: str, typed: str, elapsed: float) -> tuple[float, float, float]:
    """(정확도 %, 분당 글자 수, 분당 단어 수)를 계산한다."""
    correct = sum(1 for a, b in zip(target, typed) if a == b)
    accuracy = correct / len(target) * 100 if target else 0.0
    minutes = elapsed / 60
    cpm = len(typed) / minutes if minutes > 0 else 0.0
    wpm = cpm / 5  # 영문 타자 관례: 5글자 = 1단어
    return accuracy, cpm, wpm


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="typing-test",
        description="제시된 문장을 입력해 타자 속도와 정확도를 측정합니다.",
        epilog="작성자: ?  예시: python3 main.py --list",
    )
    parser.add_argument("--list", action="store_true", help="내장 문장 목록만 출력합니다")
    parser.add_argument("--sentence", metavar="문장", help="연습할 문장을 직접 지정합니다")
    parser.add_argument("--index", type=int, default=None, metavar="번호",
                        help="내장 문장 번호로 선택합니다 (1부터 시작)")
    parser.add_argument("--seed", type=int, default=None, metavar="시드",
                        help="무작위 문장 선택용 시드 (선택)")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.list:
        print("내장 문장 목록:")
        for i, sentence in enumerate(SENTENCES, start=1):
            print(f"  {i}. {sentence}")
        return 0

    try:
        if args.sentence is not None:
            target = args.sentence.strip()
            if not target:
                raise ValueError("연습 문장이 비어 있습니다.")
        elif args.index is not None:
            if not 1 <= args.index <= len(SENTENCES):
                raise ValueError(f"문장 번호는 1~{len(SENTENCES)} 사이여야 합니다.")
            target = SENTENCES[args.index - 1]
        else:
            target = random.Random(args.seed).choice(SENTENCES)
    except ValueError as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 1

    print("다음 문장을 그대로 입력하고 Enter를 누르세요:")
    print(f"  {target}")
    start = time.perf_counter()
    try:
        typed = input("> ")
    except (EOFError, KeyboardInterrupt):
        print("\n입력이 중단됐습니다.", file=sys.stderr)
        return 1
    elapsed = time.perf_counter() - start

    accuracy, cpm, wpm = measure(target, typed, elapsed)
    correct = sum(1 for a, b in zip(target, typed) if a == b)
    print(f"\n걸린 시간: {elapsed:.1f}초")
    print(f"정확도: {accuracy:.1f}% ({correct}/{len(target)}글자 일치)")
    print(f"속도: 분당 {cpm:.0f}글자 (약 {wpm:.0f} WPM)")
    if typed == target:
        print("완벽합니다! 오타 없이 입력했습니다.")
    else:
        print(f"입력한 문장: {typed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
