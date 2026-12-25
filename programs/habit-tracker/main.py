#!/usr/bin/env python3
"""습관 트래커: 매일 체크인하고 연속 달성일(스트릭)을 통계로 봅니다."""
__author__ = "?"

import argparse
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

DEFAULT_DATA = Path.home() / ".local" / "share" / "habit-tracker" / "habits.json"


def load(path: Path) -> list:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError) as e:
        print(f"오류: 데이터 파일을 읽을 수 없습니다 ({path}): {e}", file=sys.stderr)
        raise SystemExit(1)


def save(path: Path, items: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


def parse_date(text):
    if text in ("오늘", "today"):
        return date.today()
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise argparse.ArgumentTypeError(f"날짜 형식은 YYYY-MM-DD 입니다: {text}")


def find(items, key):
    """번호(id) 또는 이름으로 습관을 찾습니다."""
    for h in items:
        if str(h["id"]) == str(key) or h["name"] == key:
            return h
    print(f"오류: '{key}' 습관을 찾을 수 없습니다. list로 확인하세요.", file=sys.stderr)
    raise SystemExit(1)


def streaks(checks: list, today: date):
    """현재 연속일과 최장 연속일을 계산합니다."""
    days = sorted({datetime.strptime(d, "%Y-%m-%d").date() for d in checks})
    if not days:
        return 0, 0
    longest = run = 1
    for prev, cur in zip(days, days[1:]):
        run = run + 1 if cur - prev == timedelta(days=1) else 1
        longest = max(longest, run)
    # 현재 스트릭: 오늘 또는 어제까지 이어진 경우만 인정
    current = 0
    cursor = today if today in days else today - timedelta(days=1)
    day_set = set(days)
    while cursor in day_set:
        current += 1
        cursor -= timedelta(days=1)
    return current, longest


def cmd_add(args):
    items = load(args.data)
    if any(h["name"] == args.name for h in items):
        print(f"오류: '{args.name}' 습관이 이미 있습니다.", file=sys.stderr)
        return 1
    habit = {"id": max((h["id"] for h in items), default=0) + 1,
             "name": args.name, "checks": [],
             "created": date.today().isoformat()}
    items.append(habit)
    save(args.data, items)
    print(f"습관 추가됨 #{habit['id']}: {habit['name']}")
    return 0


def cmd_check(args):
    items = load(args.data)
    habit = find(items, args.habit)
    day = (args.date or date.today()).isoformat()
    if day in habit["checks"]:
        if args.undo:
            habit["checks"].remove(day)
            save(args.data, items)
            print(f"체크 취소: {habit['name']} ({day})")
            return 0
        print(f"이미 체크했습니다: {habit['name']} ({day})")
        return 0
    if args.undo:
        print(f"체크 기록이 없습니다: {habit['name']} ({day})")
        return 0
    habit["checks"].append(day)
    habit["checks"].sort()
    save(args.data, items)
    current, _ = streaks(habit["checks"], date.today())
    suffix = f" — 현재 {current}일 연속!" if current else ""
    print(f"✔ 체크 완료: {habit['name']} ({day}){suffix}")
    return 0


def cmd_list(args):
    items = load(args.data)
    if not items:
        print("습관이 없습니다. 'add' 명령으로 추가해 보세요.")
        return 0
    today = date.today()
    for h in items:
        current, longest = streaks(h["checks"], today)
        mark = "✔" if today.isoformat() in h["checks"] else "○"
        print(f"{mark} #{h['id']:<3} {h['name']:<16} 현재 {current}일 연속 / "
              f"최장 {longest}일 / 누적 {len(h['checks'])}회")
    return 0


def cmd_stats(args):
    items = load(args.data)
    targets = [find(items, args.habit)] if args.habit else items
    if not targets:
        print("습관이 없습니다.")
        return 0
    today = date.today()
    for h in targets:
        current, longest = streaks(h["checks"], today)
        recent = [(today - timedelta(days=i)).isoformat() in h["checks"] for i in range(6, -1, -1)]
        week = "".join("●" if d else "○" for d in recent)
        rate = sum(recent) / 7 * 100
        print(f"#{h['id']} {h['name']}")
        print(f"  현재 연속 {current}일 / 최장 {longest}일 / 누적 {len(h['checks'])}회")
        print(f"  최근 7일: {week} (달성률 {rate:.0f}%)")
    return 0


def cmd_remove(args):
    items = load(args.data)
    habit = find(items, args.habit)
    items.remove(habit)
    save(args.data, items)
    print(f"삭제됨: #{habit['id']} {habit['name']}")
    return 0


def main(argv=None) -> int:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--data", type=Path, default=argparse.SUPPRESS,
                        help=f"데이터 파일 경로 (기본값: {DEFAULT_DATA})")
    p = argparse.ArgumentParser(prog="habit-tracker", parents=[common],
        description="습관을 매일 체크하고 연속 달성일을 확인하는 도구입니다.",
        epilog="작성자: ?  |  예시: main.py add 운동 && main.py check 운동")
    sub = p.add_subparsers(dest="command", metavar="명령")

    s = sub.add_parser("add", parents=[common], help="습관 추가")
    s.add_argument("name", help="습관 이름 (예: 운동, 독서)")
    s.set_defaults(func=cmd_add)

    s = sub.add_parser("check", parents=[common], help="오늘 습관 체크인")
    s.add_argument("habit", help="습관 이름 또는 번호")
    s.add_argument("--date", type=parse_date, default=None, help="체크할 날짜 YYYY-MM-DD (기본 오늘)")
    s.add_argument("--undo", action="store_true", help="체크 취소")
    s.set_defaults(func=cmd_check)

    s = sub.add_parser("list", parents=[common], help="습관 목록과 연속일수")
    s.set_defaults(func=cmd_list)

    s = sub.add_parser("stats", parents=[common], help="연속일수·최근 7일 통계")
    s.add_argument("habit", nargs="?", default=None, help="습관 이름/번호 (생략 시 전체)")
    s.set_defaults(func=cmd_stats)

    s = sub.add_parser("remove", parents=[common], help="습관 삭제")
    s.add_argument("habit", help="습관 이름 또는 번호")
    s.set_defaults(func=cmd_remove)

    args = p.parse_args(argv)
    if not hasattr(args, "data"):
        args.data = DEFAULT_DATA
    if not getattr(args, "func", None):
        p.print_help()
        return 0
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
