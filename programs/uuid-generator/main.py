#!/usr/bin/env python3
"""UUID 생성 및 검증 도구."""

import argparse
import sys
import uuid

__author__ = "?"


def generate(version: int, count: int, uppercase: bool, no_hyphens: bool) -> list[str]:
    """UUID를 count개 생성해 옵션에 맞게 문자열로 변환한다."""
    result = []
    for _ in range(count):
        value = uuid.uuid4() if version == 4 else uuid.uuid1()
        text = value.hex if no_hyphens else str(value)
        result.append(text.upper() if uppercase else text)
    return result


def validate(text: str) -> uuid.UUID:
    """UUID 문자열 형식을 검증하고 UUID 객체를 반환한다."""
    try:
        return uuid.UUID(text.strip())
    except (ValueError, AttributeError, TypeError):
        raise ValueError(f"올바른 UUID 형식이 아닙니다: '{text}'") from None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="uuid-generator",
        description="UUID v4/v1을 생성하거나 기존 UUID 형식을 검증합니다.",
        epilog="작성자: ?  예시: python3 main.py --count 3 --uppercase",
    )
    parser.add_argument("--version", type=int, choices=[1, 4], default=4,
                        help="UUID 버전 (기본값: 4, 무작위 / 1은 시간·MAC 기반)")
    parser.add_argument("-n", "--count", type=int, default=1, metavar="개수",
                        help="생성 개수 (기본값: 1, 1~10000)")
    parser.add_argument("--uppercase", action="store_true", help="대문자로 출력합니다")
    parser.add_argument("--no-hyphens", action="store_true",
                        help="하이픈 없이 32자리 16진수로 출력합니다")
    parser.add_argument("--validate", metavar="UUID",
                        help="생성 대신 주어진 UUID의 형식·버전을 검증합니다")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.validate is not None:
            value = validate(args.validate)
            print(f"유효한 UUID입니다: {value}")
            print(f"버전: {value.version}, 변형(variant): {value.variant}")
            return 0
        if not 1 <= args.count <= 10000:
            raise ValueError("생성 개수는 1~10000 사이여야 합니다.")
    except ValueError as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 1

    for text in generate(args.version, args.count, args.uppercase, args.no_hyphens):
        print(text)
    if args.version == 1:
        print("※ v1 UUID는 생성 시간과 MAC 주소 정보를 포함할 수 있습니다.",
              file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
