#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Base64 인코딩/디코딩 도구.

텍스트 또는 파일을 Base64로 인코딩하고, 반대로 디코딩한다.
바이너리 파일은 --output 으로 저장하는 것을 권장한다.
"""
__author__ = "?"

import argparse
import base64
import binascii
import sys
from pathlib import Path


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="base64-tool",
        description="텍스트/파일을 Base64로 인코딩·디코딩하는 도구입니다.",
        epilog="작성자: ?  예) python main.py -t '안녕하세요' / python main.py -d -t '7JWI...='",
    )
    parser.add_argument("file", nargs="?", help="입력 파일 (생략하면 --text 또는 표준 입력)")
    parser.add_argument("-t", "--text", help="직접 입력할 텍스트")
    parser.add_argument("-d", "--decode", action="store_true", help="디코딩 모드 (기본값: 인코딩)")
    parser.add_argument("-o", "--output", help="결과를 저장할 파일")
    parser.add_argument("--wrap", type=int, default=0, metavar="N",
                        help="인코딩 결과를 N자마다 줄바꿈 (기본값: 0=줄바꿈 없음)")
    return parser.parse_args(argv)


def read_input(args):
    if args.text is not None:
        return args.text.encode("utf-8")
    if args.file:
        path = Path(args.file)
        if not path.is_file():
            raise FileNotFoundError(f"입력 파일을 찾을 수 없습니다: {path}")
        return path.read_bytes()
    return sys.stdin.buffer.read()


def main(argv=None):
    args = parse_args(argv)
    try:
        data = read_input(args)
        if args.decode:
            cleaned = b"".join(data.split())  # 공백/줄바꿈 제거
            result = base64.b64decode(cleaned, validate=True)
        else:
            result = base64.b64encode(data)
            if args.wrap > 0:
                lines = [result[i:i + args.wrap] for i in range(0, len(result), args.wrap)]
                result = b"\n".join(lines)
    except FileNotFoundError as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 1
    except (binascii.Error, ValueError):
        print("오류: 올바른 Base64 문자열이 아닙니다. 입력값을 확인하세요.", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 1

    try:
        if args.output:
            Path(args.output).write_bytes(result)
            mode = "디코딩" if args.decode else "인코딩"
            print(f"완료: {mode} 결과 {len(result)}바이트를 '{args.output}'에 저장했습니다.")
        else:
            sys.stdout.buffer.write(result)
            if result and not result.endswith(b"\n"):
                sys.stdout.buffer.write(b"\n")
    except OSError as exc:
        print(f"오류: 출력 중 문제가 발생했습니다: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
