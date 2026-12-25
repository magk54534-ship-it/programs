#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""텍스트 줄 정렬 도구.

파일 또는 표준 입력의 줄들을 사전순/길이순으로 정렬하고,
중복 제거와 역순 정렬을 지원한다.
"""
__author__ = "?"

import argparse
import sys
from pathlib import Path


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="text-sorter",
        description="텍스트 줄을 정렬·중복 제거하는 도구입니다.",
        epilog="작성자: ?  예) python main.py names.txt --unique --reverse",
    )
    parser.add_argument("file", nargs="?", help="입력 텍스트 파일 (생략하면 표준 입력에서 읽음)")
    parser.add_argument("-r", "--reverse", action="store_true", help="역순으로 정렬")
    parser.add_argument("-u", "--unique", action="store_true", help="중복 줄 제거")
    parser.add_argument("-l", "--by-length", action="store_true", help="길이순으로 정렬 (같으면 사전순)")
    parser.add_argument("-i", "--ignore-case", action="store_true", help="대소문자를 구분하지 않고 정렬/중복 판정")
    parser.add_argument("--strip-empty", action="store_true", help="빈 줄(공백만 있는 줄 포함) 제거")
    parser.add_argument("--strip", action="store_true", help="각 줄 앞뒤 공백 제거")
    parser.add_argument("-o", "--output", help="결과를 저장할 파일 (생략하면 화면 출력)")
    parser.add_argument("--encoding", default="utf-8", help="파일 인코딩 (기본값: utf-8)")
    return parser.parse_args(argv)


def read_lines(args):
    if args.file:
        path = Path(args.file)
        if not path.is_file():
            raise FileNotFoundError(f"입력 파일을 찾을 수 없습니다: {path}")
        text = path.read_text(encoding=args.encoding)
    else:
        if sys.stdin.isatty():
            print("정렬할 줄을 입력하세요. 종료: Ctrl+D (Windows는 Ctrl+Z 후 Enter)", file=sys.stderr)
        text = sys.stdin.read()
    return text.splitlines()


def process(lines, args):
    if args.strip:
        lines = [line.strip() for line in lines]
    if args.strip_empty:
        lines = [line for line in lines if line.strip()]

    if args.unique:
        seen = set()
        kept = []
        for line in lines:
            key = line.lower() if args.ignore_case else line
            if key not in seen:
                seen.add(key)
                kept.append(line)
        lines = kept

    def sort_key(line):
        folded = line.lower() if args.ignore_case else line
        return (len(line), folded) if args.by_length else folded

    return sorted(lines, key=sort_key, reverse=args.reverse)


def main(argv=None):
    args = parse_args(argv)
    try:
        lines = read_lines(args)
        result = process(lines, args)
        output = "\n".join(result)
        if output:
            output += "\n"
        if args.output:
            Path(args.output).write_text(output, encoding=args.encoding)
            print(f"완료: {len(lines)}줄 입력 → {len(result)}줄을 '{args.output}'에 저장했습니다.")
        else:
            sys.stdout.write(output)
        return 0
    except (OSError, UnicodeDecodeError) as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
