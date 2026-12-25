#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""URL 인코딩/디코딩/파싱 도구.

퍼센트 인코딩·디코딩과 URL 구성 요소(스킴/호스트/경로/쿼리) 분해를 지원한다.
"""
__author__ = "?"

import argparse
import sys
from urllib.parse import parse_qsl, quote, unquote, urlparse


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="url-tool",
        description="URL을 인코딩·디코딩·파싱하는 도구입니다.",
        epilog="작성자: ?  예) python main.py parse 'https://example.com/search?q=파이썬&page=2'",
    )
    sub = parser.add_subparsers(dest="command", metavar="명령")

    enc = sub.add_parser("encode", help="텍스트를 퍼센트 인코딩")
    enc.add_argument("text", nargs="+", help="인코딩할 텍스트")
    enc.add_argument("--safe", default="", help="인코딩하지 않을 문자 (예: '/:')")

    dec = sub.add_parser("decode", help="퍼센트 인코딩된 문자열 디코딩")
    dec.add_argument("text", nargs="+", help="디코딩할 문자열")

    par = sub.add_parser("parse", help="URL 구성 요소와 쿼리 파라미터 분해")
    par.add_argument("url", help="파싱할 URL")

    return parser.parse_args(argv)


def cmd_parse(url):
    parts = urlparse(url)
    if not parts.scheme and not parts.netloc:
        print("오류: 올바른 URL 형식이 아닙니다. 예) https://example.com/path?x=1", file=sys.stderr)
        return 1
    print(f"전체 URL : {url}")
    print(f"스킴     : {parts.scheme or '(없음)'}")
    print(f"호스트   : {parts.hostname or '(없음)'}")
    if parts.port:
        print(f"포트     : {parts.port}")
    if parts.username:
        print(f"사용자   : {parts.username}")
    print(f"경로     : {parts.path or '/'}")
    if parts.path and unquote(parts.path) != parts.path:
        print(f"경로(해독): {unquote(parts.path)}")
    if parts.fragment:
        print(f"프래그먼트: {parts.fragment}")

    pairs = parse_qsl(parts.query, keep_blank_values=True)
    if pairs:
        print(f"쿼리 파라미터 ({len(pairs)}개):")
        for key, value in pairs:
            print(f"  {key} = {value}")
    else:
        print("쿼리 파라미터: (없음)")
    return 0


def main(argv=None):
    args = parse_args(argv)
    if not args.command:
        print("오류: 명령을 지정하세요 — encode, decode, parse 중 하나입니다. (--help 참고)",
              file=sys.stderr)
        return 2
    try:
        if args.command == "encode":
            print(quote(" ".join(args.text), safe=args.safe))
        elif args.command == "decode":
            print(unquote(" ".join(args.text)))
        elif args.command == "parse":
            return cmd_parse(args.url)
    except (ValueError, UnicodeError) as exc:
        print(f"오류: 처리 중 문제가 발생했습니다: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
