#!/usr/bin/env python3
"""모스부호 변환기.

영문 대문자·숫자·일부 문장부호를 지원한다.
한글은 자모 단위 표준 모스부호가 따로 있어 이 프로그램에서는 지원하지 않는다.
"""

import argparse
import sys

__author__ = "?"

MORSE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.",
    "G": "--.", "H": "....", "I": "..", "J": ".---", "K": "-.-", "L": ".-..",
    "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.",
    "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-",
    "Y": "-.--", "Z": "--..",
    "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-",
    "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.",
    ".": ".-.-.-", ",": "--..--", "?": "..--..", "'": ".----.", "!": "-.-.--",
    "/": "-..-.", "(": "-.--.", ")": "-.--.-", "&": ".-...", ":": "---...",
    ";": "-.-.-.", "=": "-...-", "+": ".-.-.", "-": "-....-", "_": "..--.-",
    '"': ".-..-.", "@": ".--.-.",
}
REVERSE = {code: char for char, code in MORSE.items()}


def encode(text: str) -> str:
    """텍스트를 모스부호로 변환한다. 글자는 공백, 단어는 ' / '로 구분한다."""
    words = text.upper().split()
    if not words:
        raise ValueError("변환할 텍스트가 비어 있습니다.")
    encoded_words = []
    for word in words:
        codes = []
        for char in word:
            if char not in MORSE:
                raise ValueError(
                    f"지원하지 않는 문자입니다: '{char}' "
                    "(영문·숫자·일부 문장부호만 지원하며, 한글은 지원하지 않습니다)"
                )
            codes.append(MORSE[char])
        encoded_words.append(" ".join(codes))
    return " / ".join(encoded_words)


def decode(text: str) -> str:
    """모스부호를 텍스트로 변환한다. 단어는 '/'로 구분한다."""
    if not text.strip():
        raise ValueError("변환할 모스부호가 비어 있습니다.")
    words = []
    for word in text.strip().split("/"):
        chars = []
        for code in word.split():
            if code not in REVERSE:
                raise ValueError(f"알 수 없는 모스부호입니다: '{code}'")
            chars.append(REVERSE[code])
        if chars:
            words.append("".join(chars))
    if not words:
        raise ValueError("변환할 모스부호가 비어 있습니다.")
    return " ".join(words)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="morse-code",
        description="영문·숫자 텍스트와 모스부호를 서로 변환합니다. (한글 미지원)",
        epilog="작성자: ?  예시: python3 main.py encode \"SOS 123\"",
    )
    parser.add_argument("mode", choices=["encode", "decode"],
                        help="encode: 텍스트→모스부호, decode: 모스부호→텍스트")
    parser.add_argument("text", nargs="+", metavar="내용", help="변환할 내용")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    text = " ".join(args.text)
    try:
        result = encode(text) if args.mode == "encode" else decode(text)
    except ValueError as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 1
    print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
