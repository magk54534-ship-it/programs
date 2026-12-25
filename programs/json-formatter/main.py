#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""JSON 포맷/압축/검증 도구.

파일 또는 표준 입력의 JSON을 예쁘게 정렬하거나 한 줄로 압축하고,
키 정렬과 유효성 검증만 수행하는 모드를 지원한다.
"""
__author__ = "?"

import argparse
import json
import sys
from pathlib import Path


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="json-formatter",
        description="JSON을 포맷·압축·검증하는 도구입니다.",
        epilog="작성자: ?  예) python main.py data.json --sort-keys / cat data.json | python main.py --compact",
    )
    parser.add_argument("file", nargs="?", help="입력 JSON 파일 (생략하면 표준 입력)")
    parser.add_argument("--indent", type=int, default=2, help="들여쓰기 칸 수 (기본값: 2)")
    parser.add_argument("-c", "--compact", action="store_true", help="공백 없이 한 줄로 압축")
    parser.add_argument("-s", "--sort-keys", action="store_true", help="객체 키를 알파벳순으로 정렬")
    parser.add_argument("-v", "--validate", action="store_true",
                        help="검증만 하고 결과를 출력하지 않음")
    parser.add_argument("-o", "--output", help="결과를 저장할 파일 (생략하면 화면 출력)")
    parser.add_argument("--ascii", action="store_true",
                        help="한글 등을 \\uXXXX 형태로 이스케이프 (기본값: 그대로 출력)")
    return parser.parse_args(argv)


def describe(data):
    if isinstance(data, dict):
        return f"객체 (키 {len(data)}개)"
    if isinstance(data, list):
        return f"배열 (원소 {len(data)}개)"
    return type(data).__name__


def main(argv=None):
    args = parse_args(argv)
    if args.indent < 0:
        print("오류: --indent 는 0 이상이어야 합니다.", file=sys.stderr)
        return 2
    try:
        if args.file:
            path = Path(args.file)
            if not path.is_file():
                print(f"오류: 파일을 찾을 수 없습니다: {path}", file=sys.stderr)
                return 1
            text = path.read_text(encoding="utf-8")
        else:
            text = sys.stdin.read()
    except (OSError, UnicodeDecodeError) as exc:
        print(f"오류: 입력을 읽지 못했습니다: {exc}", file=sys.stderr)
        return 1

    if not text.strip():
        print("오류: 입력이 비어 있습니다.", file=sys.stderr)
        return 1

    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        print(f"오류: 올바른 JSON이 아닙니다 — {exc.msg} "
              f"(줄 {exc.lineno}, 열 {exc.colno})", file=sys.stderr)
        return 1

    if args.validate:
        print(f"유효한 JSON입니다 ✔  최상위 타입: {describe(data)}")
        return 0

    if args.compact:
        output = json.dumps(data, ensure_ascii=args.ascii, sort_keys=args.sort_keys,
                            separators=(",", ":"))
    else:
        output = json.dumps(data, ensure_ascii=args.ascii, sort_keys=args.sort_keys,
                            indent=args.indent)

    try:
        if args.output:
            Path(args.output).write_text(output + "\n", encoding="utf-8")
            print(f"완료: '{args.output}'에 저장했습니다. (최상위 타입: {describe(data)})")
        else:
            print(output)
    except OSError as exc:
        print(f"오류: 출력 중 문제가 발생했습니다: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
