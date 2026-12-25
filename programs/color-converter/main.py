#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""색상 변환 도구.

HEX / RGB / HSL / HSV 표기를 서로 변환한다. 입력 형식을 자동 감지한다.
예) #FF5733, rgb(255, 87, 51), hsl(11, 100%, 60%), hsv(11, 80%, 100%)
"""
__author__ = "?"

import argparse
import colorsys
import re
import sys


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="color-converter",
        description="HEX/RGB/HSL/HSV 색상을 서로 변환하는 도구입니다.",
        epilog="작성자: ?  예) python main.py '#FF5733' / python main.py 'rgb(255,87,51)'",
    )
    parser.add_argument("color", nargs="+",
                        help="변환할 색상 (예: #FF5733, 'rgb(255, 87, 51)', 'hsl(11, 100%%, 60%%)')")
    return parser.parse_args(argv)


def parse_color(text):
    """입력 문자열을 (r, g, b) 0~255 튜플로 변환한다."""
    s = text.strip().lower()

    match = re.fullmatch(r"#?([0-9a-f]{3}|[0-9a-f]{6})", s)
    if match:
        hexpart = match.group(1)
        if len(hexpart) == 3:
            hexpart = "".join(ch * 2 for ch in hexpart)
        return tuple(int(hexpart[i:i + 2], 16) for i in (0, 2, 4))

    match = re.fullmatch(r"rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)", s)
    if match:
        rgb = tuple(int(v) for v in match.groups())
        if any(v > 255 for v in rgb):
            raise ValueError("RGB 값은 0~255 사이여야 합니다.")
        return rgb

    match = re.fullmatch(r"(hsl|hsv)\(\s*(\d{1,3})\s*,\s*(\d{1,3})%\s*,\s*(\d{1,3})%\s*\)", s)
    if match:
        kind, h, x, y = match.group(1), *(int(v) for v in match.groups()[1:])
        if h > 360 or x > 100 or y > 100:
            raise ValueError("H는 0~360, 나머지 값은 0~100% 사이여야 합니다.")
        if kind == "hsl":
            r, g, b = colorsys.hls_to_rgb(h / 360, y / 100, x / 100)
        else:
            r, g, b = colorsys.hsv_to_rgb(h / 360, x / 100, y / 100)
        return tuple(round(v * 255) for v in (r, g, b))

    raise ValueError(
        f"인식할 수 없는 색상 형식입니다: {text!r}\n"
        "지원 형식: #RRGGBB, #RGB, rgb(r, g, b), hsl(h, s%, l%), hsv(h, s%, v%)"
    )


def main(argv=None):
    args = parse_args(argv)
    text = " ".join(args.color)
    try:
        r, g, b = parse_color(text)
    except ValueError as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 1

    h_hls, lightness, sat_hls = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    h_hsv, sat_hsv, value = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)

    print(f"입력: {text}")
    print(f"HEX : #{r:02X}{g:02X}{b:02X}")
    print(f"RGB : rgb({r}, {g}, {b})")
    print(f"HSL : hsl({round(h_hls * 360)}, {round(sat_hls * 100)}%, {round(lightness * 100)}%)")
    print(f"HSV : hsv({round(h_hsv * 360)}, {round(sat_hsv * 100)}%, {round(value * 100)}%)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
