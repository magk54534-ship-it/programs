#!/usr/bin/env python3
"""글자수 세기: 글자/단어/문장/문단 수와 예상 읽는 시간을 계산합니다."""
__author__ = "?"

import argparse
import re
import sys
from collections import Counter
from pathlib import Path


def analyze(text: str) -> dict:
    chars_with = len(text)
    chars_without = len(re.sub(r"\s", "", text))
    words = re.findall(r"\S+", text)
    sentences = [s for s in re.split(r"[.!?…。]+", text) if s.strip()]
    paragraphs = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    lines = text.splitlines()
    return {
        "chars_with": chars_with,
        "chars_without": chars_without,
        "words": len(words),
        "sentences": len(sentences),
        "paragraphs": len(paragraphs),
        "lines": len(lines),
        "word_list": words,
    }


def reading_time(chars_without: int) -> str:
    # 한국어 성인 평균 읽기 속도 약 500자/분으로 추정
    minutes = chars_without / 500
    if minutes < 1:
        return f"약 {max(1, round(minutes * 60))}초"
    return f"약 {minutes:.1f}분"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="text-counter",
        description="글자수(공백 포함/제외), 단어수, 문장수, 읽는 시간을 셉니다.",
        epilog="작성자: ?  |  예시: main.py 문서.txt --top 10",
    )
    p.add_argument("file", type=Path, nargs="?", default=None, help="텍스트 파일 경로")
    p.add_argument("--text", default=None, help="파일 대신 직접 입력한 텍스트")
    p.add_argument("--stdin", action="store_true", help="표준입력으로 텍스트 받기")
    p.add_argument("--top", type=int, default=0, help="자주 나온 단어 상위 N개 표시")
    args = p.parse_args(argv)

    sources = sum([bool(args.file), args.text is not None, args.stdin])
    if sources != 1:
        print("오류: 파일, --text, --stdin 중 하나만 지정하세요.", file=sys.stderr)
        p.print_usage(sys.stderr)
        return 2

    if args.text is not None:
        text = args.text
    elif args.stdin:
        text = sys.stdin.read()
    else:
        try:
            text = args.file.read_text(encoding="utf-8")
        except FileNotFoundError:
            print(f"오류: 파일을 찾을 수 없습니다: {args.file}", file=sys.stderr)
            return 1
        except (OSError, UnicodeDecodeError) as e:
            print(f"오류: 파일을 읽을 수 없습니다: {e}", file=sys.stderr)
            return 1

    r = analyze(text)
    print(f"글자수 (공백 포함): {r['chars_with']:,}자")
    print(f"글자수 (공백 제외): {r['chars_without']:,}자")
    print(f"단어수            : {r['words']:,}개")
    print(f"문장수            : {r['sentences']:,}개")
    print(f"문단수            : {r['paragraphs']:,}개")
    print(f"줄수              : {r['lines']:,}줄")
    if r["sentences"]:
        print(f"문장당 평균 단어  : {r['words'] / r['sentences']:.1f}개")
    print(f"예상 읽는 시간    : {reading_time(r['chars_without'])} (한국어 약 500자/분 기준)")

    if args.top > 0:
        cleaned = [re.sub(r"[^\w가-힣]", "", w).lower() for w in r["word_list"]]
        counter = Counter(w for w in cleaned if len(w) >= 2)
        if counter:
            print(f"\n자주 나온 단어 TOP {args.top}:")
            for word, count in counter.most_common(args.top):
                print(f"  {word}: {count}회")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
