#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""단어 빈도 분석 도구.

파일 또는 직접 입력한 텍스트에서 단어 등장 횟수를 세어
상위 N개를 막대 그래프와 함께 보여준다.
"""
__author__ = "?"

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

# 한글·영문·숫자로 이루어진 단어 토큰
WORD_RE = re.compile(r"[0-9A-Za-z가-힣]+")


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="word-frequency",
        description="텍스트 속 단어 빈도를 분석하는 도구입니다.",
        epilog="작성자: ?  예) python main.py article.txt --top 20 --min-length 2",
    )
    parser.add_argument("file", nargs="?", help="분석할 텍스트 파일 (생략하면 표준 입력)")
    parser.add_argument("-t", "--text", help="파일 대신 직접 분석할 텍스트")
    parser.add_argument("-n", "--top", type=int, default=10, help="상위 몇 개를 보여줄지 (기본값: 10)")
    parser.add_argument("-m", "--min-length", type=int, default=1, help="이 길이 미만의 단어는 제외 (기본값: 1)")
    parser.add_argument("--case-sensitive", action="store_true", help="대소문자를 구분해서 셈")
    parser.add_argument("--encoding", default="utf-8", help="파일 인코딩 (기본값: utf-8)")
    return parser.parse_args(argv)


def load_text(args):
    if args.text is not None:
        return args.text
    if args.file:
        path = Path(args.file)
        if not path.is_file():
            raise FileNotFoundError(f"입력 파일을 찾을 수 없습니다: {path}")
        return path.read_text(encoding=args.encoding)
    if sys.stdin.isatty():
        print("분석할 텍스트를 입력하세요. 종료: Ctrl+D", file=sys.stderr)
    return sys.stdin.read()


def main(argv=None):
    args = parse_args(argv)
    if args.top < 1:
        print("오류: --top 은 1 이상이어야 합니다.", file=sys.stderr)
        return 2
    if args.min_length < 1:
        print("오류: --min-length 는 1 이상이어야 합니다.", file=sys.stderr)
        return 2
    try:
        text = load_text(args)
    except (OSError, UnicodeDecodeError) as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 1

    words = WORD_RE.findall(text)
    if not args.case_sensitive:
        words = [w.lower() for w in words]
    words = [w for w in words if len(w) >= args.min_length]

    if not words:
        print("분석할 단어가 없습니다. 입력 내용과 --min-length 값을 확인하세요.")
        return 0

    counts = Counter(words)
    top = counts.most_common(args.top)
    max_count = top[0][1]
    total = len(words)

    print(f"전체 단어 수: {total}개 (서로 다른 단어: {len(counts)}개)")
    print("-" * 52)
    print(f"{'순위':>4}  {'단어':<20} {'횟수':>6}  {'비율':>6}  그래프")
    for rank, (word, count) in enumerate(top, start=1):
        bar = "█" * max(1, round(count / max_count * 20))
        print(f"{rank:>4}  {word:<20} {count:>6}  {count / total * 100:>5.1f}%  {bar}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
