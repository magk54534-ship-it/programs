#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""안전한 비밀번호 생성 도구.

암호학적으로 안전한 secrets 모듈을 사용하며,
각 문자 종류가 최소 1개씩 포함되도록 보장한다.
"""
__author__ = "?"

import argparse
import math
import secrets
import string
import sys


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="password-generator",
        description="secrets 모듈로 안전한 비밀번호를 생성하는 도구입니다.",
        epilog="작성자: ?  예) python main.py --length 20 --count 5",
    )
    parser.add_argument("-l", "--length", type=int, default=16, help="비밀번호 길이 (기본값: 16, 최소 4)")
    parser.add_argument("-c", "--count", type=int, default=1, help="생성할 개수 (기본값: 1)")
    parser.add_argument("--no-symbols", action="store_true", help="기호(!@# 등) 제외")
    parser.add_argument("--no-digits", action="store_true", help="숫자 제외")
    parser.add_argument("--no-upper", action="store_true", help="대문자 제외")
    parser.add_argument("--no-lower", action="store_true", help="소문자 제외")
    parser.add_argument("--no-ambiguous", action="store_true",
                        help="헷갈리는 문자(0/O, 1/l/I 등) 제외")
    return parser.parse_args(argv)


def build_pools(args):
    pools = []
    if not args.no_lower:
        pools.append(string.ascii_lowercase)
    if not args.no_upper:
        pools.append(string.ascii_uppercase)
    if not args.no_digits:
        pools.append(string.digits)
    if not args.no_symbols:
        pools.append("!@#$%^&*()-_=+[]{};:,.<>?")
    if args.no_ambiguous:
        pools = ["".join(ch for ch in pool if ch not in "0O1lI|`'\"") for pool in pools]
    return [pool for pool in pools if pool]


def generate(length, pools):
    # 각 종류에서 최소 1개씩 뽑아 포함을 보장한 뒤 나머지를 채우고 섞는다.
    chars = [secrets.choice(pool) for pool in pools]
    alphabet = "".join(pools)
    chars += [secrets.choice(alphabet) for _ in range(length - len(chars))]
    # secrets 기반 Fisher-Yates 셔플
    for i in range(len(chars) - 1, 0, -1):
        j = secrets.randbelow(i + 1)
        chars[i], chars[j] = chars[j], chars[i]
    return "".join(chars)


def strength(length, alphabet_size):
    entropy = length * math.log2(alphabet_size)
    if entropy < 40:
        label = "약함 ⚠"
    elif entropy < 60:
        label = "보통"
    elif entropy < 80:
        label = "강함"
    else:
        label = "매우 강함"
    return entropy, label


def main(argv=None):
    args = parse_args(argv)
    pools = build_pools(args)
    if not pools:
        print("오류: 사용할 문자 종류가 없습니다. 제외 옵션을 줄여 주세요.", file=sys.stderr)
        return 2
    if args.length < max(4, len(pools)):
        print(f"오류: 길이는 최소 {max(4, len(pools))} 이상이어야 합니다.", file=sys.stderr)
        return 2
    if not 1 <= args.count <= 1000:
        print("오류: 개수는 1~1000 사이여야 합니다.", file=sys.stderr)
        return 2

    alphabet_size = sum(len(pool) for pool in pools)
    entropy, label = strength(args.length, alphabet_size)
    for _ in range(args.count):
        print(generate(args.length, pools))
    print(f"\n강도: {label} (엔트로피 약 {entropy:.1f}비트, 문자 풀 {alphabet_size}종, 길이 {args.length})",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
