#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""해시 계산·검증 도구.

파일 또는 텍스트의 md5/sha1/sha256/sha512 해시를 계산하고,
기대 해시값과 비교하는 검증 모드를 지원한다.
"""
__author__ = "?"

import argparse
import hashlib
import hmac
import sys
from pathlib import Path

ALGORITHMS = ("md5", "sha1", "sha256", "sha512")
CHUNK = 1024 * 1024


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="hash-tool",
        description="파일/텍스트 해시를 계산하고 검증하는 도구입니다.",
        epilog="작성자: ?  예) python main.py --algo sha256 file.zip --verify <해시값>",
    )
    parser.add_argument("files", nargs="*", help="해시를 계산할 파일 (여러 개 가능)")
    parser.add_argument("-a", "--algo", choices=ALGORITHMS, default="sha256",
                        help="해시 알고리즘 (기본값: sha256)")
    parser.add_argument("-t", "--text", help="파일 대신 해시할 텍스트")
    parser.add_argument("-v", "--verify", metavar="해시값",
                        help="계산 결과가 이 해시값과 같은지 검증 (파일 1개 또는 --text 필요)")
    return parser.parse_args(argv)


def hash_file(path, algo):
    digest = hashlib.new(algo)
    with path.open("rb") as fh:
        while chunk := fh.read(CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


def main(argv=None):
    args = parse_args(argv)
    if args.text is None and not args.files:
        print("오류: 파일 경로 또는 --text 중 하나를 지정하세요. (--help 참고)", file=sys.stderr)
        return 2
    if args.verify and args.text is None and len(args.files) != 1:
        print("오류: 검증 모드는 파일 1개 또는 --text 와 함께 써야 합니다.", file=sys.stderr)
        return 2

    results = []  # (대상 설명, 해시값)
    try:
        if args.text is not None:
            value = hashlib.new(args.algo, args.text.encode("utf-8")).hexdigest()
            results.append((f"텍스트: {args.text!r}", value))
        for name in args.files:
            path = Path(name)
            if not path.is_file():
                print(f"오류: 파일을 찾을 수 없습니다: {path}", file=sys.stderr)
                return 1
            results.append((str(path), hash_file(path, args.algo)))
    except OSError as exc:
        print(f"오류: 파일을 읽는 중 문제가 발생했습니다: {exc}", file=sys.stderr)
        return 1

    for label, value in results:
        print(f"{args.algo}  {value}  {label}")

    if args.verify:
        expected = args.verify.strip().lower()
        actual = results[0][1]
        if hmac.compare_digest(actual, expected):
            print("검증 결과: 일치합니다 ✔")
            return 0
        print("검증 결과: 일치하지 않습니다 ✘", file=sys.stderr)
        print(f"  기대값: {expected}", file=sys.stderr)
        print(f"  실제값: {actual}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
