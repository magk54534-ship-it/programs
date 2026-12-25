#!/usr/bin/env python3
"""가계부: 수입/지출 기록, 월별·카테고리별 요약, CSV 내보내기."""
__author__ = "?"

import argparse
import csv
import json
import sys
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

DEFAULT_DATA = Path.home() / ".local" / "share" / "expense-tracker" / "expenses.json"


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
    try:
        return datetime.strptime(text, "%Y-%m-%d").date().isoformat()
    except ValueError:
        raise argparse.ArgumentTypeError(f"날짜 형식은 YYYY-MM-DD 입니다: {text}")


def won(n: int) -> str:
    return f"{n:,}원"


def cmd_add(args):
    if args.amount <= 0:
        print("오류: 금액은 0보다 커야 합니다.", file=sys.stderr)
        return 2
    items = load(args.data)
    entry = {"id": max((i["id"] for i in items), default=0) + 1,
             "date": args.date or date.today().isoformat(),
             "type": "수입" if args.income else "지출",
             "amount": args.amount, "category": args.category, "memo": args.memo}
    items.append(entry)
    save(args.data, items)
    print(f"기록됨 #{entry['id']}: {entry['date']} [{entry['type']}] "
          f"{entry['category']} {won(entry['amount'])} {entry['memo']}".rstrip())
    return 0


def filtered(items, month):
    return [i for i in items if not month or i["date"].startswith(month)]


def cmd_list(args):
    items = filtered(load(args.data), args.month)
    items.sort(key=lambda i: (i["date"], i["id"]))
    if not items:
        print("기록이 없습니다.")
        return 0
    for i in items:
        sign = "+" if i["type"] == "수입" else "-"
        print(f"#{i['id']:<3} {i['date']} [{i['type']}] {i['category']:<10} "
              f"{sign}{won(i['amount']):>12}  {i['memo']}")
    income = sum(i["amount"] for i in items if i["type"] == "수입")
    expense = sum(i["amount"] for i in items if i["type"] == "지출")
    print(f"— 수입 {won(income)} / 지출 {won(expense)} / 잔액 {won(income - expense)}")
    return 0


def cmd_summary(args):
    items = filtered(load(args.data), args.month)
    if not items:
        print("기록이 없습니다.")
        return 0
    label = f"{args.month} " if args.month else "전체 "
    income = sum(i["amount"] for i in items if i["type"] == "수입")
    expense = sum(i["amount"] for i in items if i["type"] == "지출")
    print(f"[{label}요약] 수입 {won(income)} / 지출 {won(expense)} / 잔액 {won(income - expense)}")

    by_cat = defaultdict(int)
    for i in items:
        if i["type"] == "지출":
            by_cat[i["category"]] += i["amount"]
    if by_cat:
        print("\n카테고리별 지출:")
        for cat, total in sorted(by_cat.items(), key=lambda x: -x[1]):
            pct = total / expense * 100 if expense else 0
            bar = "█" * int(pct / 5)
            print(f"  {cat:<10} {won(total):>12} ({pct:5.1f}%) {bar}")

    if not args.month:
        by_month = defaultdict(lambda: [0, 0])
        for i in items:
            by_month[i["date"][:7]][0 if i["type"] == "수입" else 1] += i["amount"]
        print("\n월별 요약:")
        for month in sorted(by_month):
            inc, exp = by_month[month]
            print(f"  {month}  수입 {won(inc):>12}  지출 {won(exp):>12}  잔액 {won(inc - exp):>12}")
    return 0


def cmd_export(args):
    items = sorted(filtered(load(args.data), args.month), key=lambda i: (i["date"], i["id"]))
    try:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["id", "날짜", "구분", "카테고리", "금액", "메모"])
            for i in items:
                w.writerow([i["id"], i["date"], i["type"], i["category"], i["amount"], i["memo"]])
    except OSError as e:
        print(f"오류: CSV를 쓸 수 없습니다: {e}", file=sys.stderr)
        return 1
    print(f"CSV 내보내기 완료: {args.output} ({len(items)}건)")
    return 0


def cmd_remove(args):
    items = load(args.data)
    for i in items:
        if i["id"] == args.id:
            items.remove(i)
            save(args.data, items)
            print(f"삭제됨: #{i['id']} {i['category']} {won(i['amount'])}")
            return 0
    print(f"오류: #{args.id} 기록을 찾을 수 없습니다.", file=sys.stderr)
    return 1


def main(argv=None) -> int:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--data", type=Path, default=argparse.SUPPRESS,
                        help=f"데이터 파일 경로 (기본값: {DEFAULT_DATA})")
    p = argparse.ArgumentParser(prog="expense-tracker", parents=[common],
        description="수입과 지출을 기록하고 요약하는 가계부입니다.",
        epilog="작성자: ?  |  예시: main.py add 12000 식비 --memo 점심")
    sub = p.add_subparsers(dest="command", metavar="명령")

    s = sub.add_parser("add", parents=[common], help="수입/지출 기록 추가 (기본 지출)")
    s.add_argument("amount", type=int, help="금액(원)")
    s.add_argument("category", help="카테고리 (예: 식비, 교통, 월급)")
    s.add_argument("--memo", default="", help="메모")
    s.add_argument("--date", type=parse_date, default=None, help="날짜 YYYY-MM-DD (기본 오늘)")
    s.add_argument("--income", action="store_true", help="수입으로 기록")
    s.set_defaults(func=cmd_add)

    for name, func, helptext in [("list", cmd_list, "기록 목록"),
                                 ("summary", cmd_summary, "월별/카테고리별 요약")]:
        s = sub.add_parser(name, parents=[common], help=helptext)
        s.add_argument("--month", default=None, help="조회할 월 YYYY-MM (예: 2026-12)")
        s.set_defaults(func=func)

    s = sub.add_parser("export", parents=[common], help="CSV 파일로 내보내기")
    s.add_argument("output", type=Path, help="출력 CSV 경로")
    s.add_argument("--month", default=None, help="내보낼 월 YYYY-MM")
    s.set_defaults(func=cmd_export)

    s = sub.add_parser("remove", parents=[common], help="기록 삭제")
    s.add_argument("id", type=int, help="기록 번호")
    s.set_defaults(func=cmd_remove)

    args = p.parse_args(argv)
    if not hasattr(args, "data"):
        args.data = DEFAULT_DATA
    if not getattr(args, "func", None):
        p.print_help()
        return 0
    if getattr(args, "month", None):
        try:
            datetime.strptime(args.month, "%Y-%m")
        except ValueError:
            print("오류: --month 형식은 YYYY-MM 입니다.", file=sys.stderr)
            return 2
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
