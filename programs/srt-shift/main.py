#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SRT 자막 싱크 조정 도구.

자막의 모든 타임코드를 밀리초 단위로 앞뒤로 옮기거나, 배속(scale)을
곱해 영상 프레임레이트 차이로 생기는 점진적 어긋남을 보정한다.
음수가 되는 시간은 00:00:00,000 으로 클램프(고정)한다.
입력 인코딩은 utf-8 → cp949 순으로 자동 시도한다.
"""
__author__ = "?"

import argparse
import re
import sys
from pathlib import Path

# 00:01:23,456 --> 00:01:25,789  (뒤에 좌표 등 부가 정보가 붙을 수 있음)
TIME_LINE = re.compile(
    r"(?P<h1>\d{1,3}):(?P<m1>\d{2}):(?P<s1>\d{2})[,.](?P<ms1>\d{1,3})"
    r"\s*-->\s*"
    r"(?P<h2>\d{1,3}):(?P<m2>\d{2}):(?P<s2>\d{2})[,.](?P<ms2>\d{1,3})"
    r"(?P<rest>.*)"
)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="srt-shift",
        description="SRT 자막 싱크를 조정하는 도구입니다. "
                    "타임코드를 밀리초만큼 이동하거나 배속으로 보정합니다.",
        epilog="작성자: ?  예) python main.py movie.srt --ms 1500 "
               "/ python main.py movie.srt --ms -800 -o fixed.srt "
               "/ python main.py movie.srt --scale 1.0427",
    )
    parser.add_argument("input", help="입력 SRT 자막 파일")
    parser.add_argument("--ms", type=int, default=0, metavar="밀리초",
                        help="이동할 밀리초. 양수면 자막이 늦게, 음수면 일찍 나옵니다 (기본값: 0)")
    parser.add_argument("--scale", type=float, default=1.0, metavar="배속",
                        help="시간에 곱할 배속 보정값 (기본값: 1.0, 예: 23.976→25fps는 약 0.95904)")
    parser.add_argument("-o", "--output", default=None, metavar="출력파일",
                        help="출력 파일 경로 (기본값: 입력이름_shifted.srt)")
    parser.add_argument("--encoding", default=None, metavar="인코딩",
                        help="입력 인코딩 강제 지정 (기본값: utf-8, cp949 순으로 자동 시도)")
    return parser.parse_args(argv)


def to_ms(h, m, s, ms_text):
    """시/분/초/밀리초 문자열을 총 밀리초(int)로 바꾼다."""
    ms = int(ms_text.ljust(3, "0")[:3])
    return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + ms


def fmt_ms(total_ms):
    """총 밀리초를 SRT 타임코드(HH:MM:SS,mmm)로 바꾼다. 음수는 0으로 클램프."""
    total_ms = max(0, int(round(total_ms)))
    h, rem = divmod(total_ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def read_text(path, encoding):
    """(텍스트, 사용한 인코딩) 반환. 실패하면 예외를 던진다."""
    raw = path.read_bytes()
    candidates = [encoding] if encoding else ["utf-8-sig", "cp949"]
    last_exc = None
    for enc in candidates:
        try:
            return raw.decode(enc), enc
        except (UnicodeDecodeError, LookupError) as exc:
            last_exc = exc
    raise last_exc


def shift_text(text, shift_ms, scale):
    """(변환된 텍스트, 바꾼 타임라인 수, 클램프된 시간 수) 반환."""
    changed = 0
    clamped = 0

    def convert(match):
        nonlocal changed, clamped
        start = to_ms(match["h1"], match["m1"], match["s1"], match["ms1"])
        end = to_ms(match["h2"], match["m2"], match["s2"], match["ms2"])
        new_start = start * scale + shift_ms
        new_end = end * scale + shift_ms
        if new_start < 0:
            clamped += 1
        if new_end < 0:
            clamped += 1
        changed += 1
        return f"{fmt_ms(new_start)} --> {fmt_ms(new_end)}{match['rest']}"

    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        match = TIME_LINE.fullmatch(stripped)
        if match:
            lines.append(convert(match))
        else:
            lines.append(line)
    result = "\n".join(lines)
    if text.endswith(("\n", "\r\n")) or result:
        result += "\n"
    return result, changed, clamped


def main(argv=None):
    args = parse_args(argv)

    if args.scale <= 0:
        print("오류: --scale 값은 0보다 커야 합니다.", file=sys.stderr)
        return 1
    if args.ms == 0 and args.scale == 1.0:
        print("오류: --ms 또는 --scale 중 하나는 지정해야 합니다. "
              "(예: --ms 1500 또는 --scale 1.0427)", file=sys.stderr)
        return 1

    src = Path(args.input)
    if not src.is_file():
        print(f"오류: 입력 파일을 찾을 수 없습니다: {src}", file=sys.stderr)
        return 1

    try:
        text, used_encoding = read_text(src, args.encoding)
    except (OSError, UnicodeDecodeError, LookupError) as exc:
        print(f"오류: 파일을 읽을 수 없습니다 ({exc}). "
              f"인코딩이 다르면 --encoding 옵션으로 지정해 보세요.", file=sys.stderr)
        return 1

    new_text, changed, clamped = shift_text(text, args.ms, args.scale)
    if changed == 0:
        print("오류: SRT 타임코드 줄(00:00:00,000 --> ...)을 찾지 못했습니다. "
              "SRT 형식이 맞는지 확인해 주세요.", file=sys.stderr)
        return 1

    if args.output:
        dst = Path(args.output)
    else:
        dst = src.with_name(f"{src.stem}_shifted{src.suffix or '.srt'}")

    try:
        dst.write_text(new_text, encoding="utf-8")
    except OSError as exc:
        print(f"오류: 출력 파일을 쓸 수 없습니다: {dst} ({exc})", file=sys.stderr)
        return 1

    print(f"완료: 자막 {changed}개의 타임코드를 조정했습니다 "
          f"(이동 {args.ms:+d}ms, 배속 {args.scale:g}, 입력 인코딩 {used_encoding}).")
    if clamped:
        print(f"주의: 음수가 된 시간 {clamped}개를 00:00:00,000 으로 고정했습니다.")
    print(f"출력 파일: {dst} (UTF-8)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
