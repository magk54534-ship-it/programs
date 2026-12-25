#!/usr/bin/env python3
"""D-day 계산기: 날짜 차이, 요일, 며칠 뒤/전 날짜를 계산합니다."""
__author__ = "?"

import argparse
import sys
from datetime import date, timedelta

WEEKDAYS = ["월요일", "화요일", "수요일", "목요일", "금요일", "토요일", "일요일"]


def parse_date(text: str) -> date:
    """여러 형식의 날짜 문자열을 date로 변환합니다."""
    text = text.strip()
    if text in ("오늘", "today"):
        return date.today()
    if text in ("내일", "tomorrow"):
        return date.today() + timedelta(days=1)
    if text in ("어제", "yesterday"):
        return date.today() - timedelta(days=1)
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y.%m.%d", "%Y%m%d"):
        try:
            from datetime import datetime
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    raise argparse.ArgumentTypeError(
        f"날짜 형식이 올바르지 않습니다: '{text}' (예: 2026-12-25, 2026/12/25, 오늘)"
    )


def fmt(d: date) -> str:
    return f"{d.isoformat()} ({WEEKDAYS[d.weekday()]})"


def cmd_dday(args) -> int:
    base = args.base or date.today()
    diff = (args.target - base).days
    if diff > 0:
        label = f"D-{diff}"
        desc = f"{diff}일 남았습니다."
    elif diff < 0:
        label = f"D+{-diff}"
        desc = f"{-diff}일 지났습니다."
    else:
        label = "D-Day"
        desc = "바로 오늘입니다!"
    print(f"기준일: {fmt(base)}")
    print(f"목표일: {fmt(args.target)}")
    print(f"결과  : {label} — {desc}")
    if args.title:
        print(f"제목  : {args.title}")
    return 0


def cmd_after(args) -> int:
    base = args.base or date.today()
    result = base + timedelta(days=args.days)
    direction = "뒤" if args.days >= 0 else "전"
    print(f"기준일: {fmt(base)}")
    print(f"{abs(args.days)}일 {direction}: {fmt(result)}")
    return 0


def cmd_diff(args) -> int:
    diff = (args.end - args.start).days
    print(f"시작일: {fmt(args.start)}")
    print(f"종료일: {fmt(args.end)}")
    print(f"차이  : {diff}일 (절댓값 {abs(diff)}일, 양쪽 포함 시 {abs(diff) + 1}일)")
    weeks, days = divmod(abs(diff), 7)
    print(f"환산  : 약 {weeks}주 {days}일")
    return 0


def cmd_weekday(args) -> int:
    d = args.target or date.today()
    print(f"{d.isoformat()}은(는) {WEEKDAYS[d.weekday()]}입니다.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="dday-calculator",
        description="D-day, 날짜 차이, 요일, 며칠 뒤 날짜를 계산하는 도구입니다.",
        epilog="작성자: ?  |  예시: main.py dday 2026-12-25 --title 크리스마스",
    )
    sub = p.add_subparsers(dest="command", metavar="명령")

    s = sub.add_parser("dday", help="목표일까지 D-day 계산")
    s.add_argument("target", type=parse_date, help="목표 날짜 (예: 2026-12-25)")
    s.add_argument("--base", type=parse_date, default=None, help="기준 날짜 (기본값: 오늘)")
    s.add_argument("--title", default="", help="기념일 제목 (예: 시험일)")
    s.set_defaults(func=cmd_dday)

    s = sub.add_parser("after", help="기준일에서 며칠 뒤/전 날짜 계산")
    s.add_argument("days", type=int, help="일수 (음수면 며칠 전)")
    s.add_argument("--base", type=parse_date, default=None, help="기준 날짜 (기본값: 오늘)")
    s.set_defaults(func=cmd_after)

    s = sub.add_parser("diff", help="두 날짜 사이의 차이 계산")
    s.add_argument("start", type=parse_date, help="시작 날짜")
    s.add_argument("end", type=parse_date, help="종료 날짜")
    s.set_defaults(func=cmd_diff)

    s = sub.add_parser("weekday", help="특정 날짜의 요일 확인")
    s.add_argument("target", type=parse_date, nargs="?", default=None, help="날짜 (기본값: 오늘)")
    s.set_defaults(func=cmd_weekday)
    return p


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        # 명령 없이 실행하면 오늘 날짜와 요일을 보여줍니다.
        today = date.today()
        print(f"오늘은 {fmt(today)}입니다.")
        print("사용법은 --help 를 참고하세요. 예: main.py dday 2026-12-25")
        return 0
    try:
        return args.func(args)
    except (ValueError, OverflowError) as e:
        print(f"오류: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
