#!/usr/bin/env python3
"""할일 관리: 우선순위와 마감을 지원하는 JSON 기반 투두 리스트."""
__author__ = "?"

import argparse
import json
import sys
from datetime import date, datetime
from pathlib import Path

DEFAULT_DATA = Path.home() / ".local" / "share" / "todo-manager" / "todos.json"
PRIORITIES = {"high": "높음", "medium": "보통", "low": "낮음",
              "높음": "높음", "보통": "보통", "낮음": "낮음"}
PRIO_ORDER = {"높음": 0, "보통": 1, "낮음": 2}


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


def next_id(items):
    return max((i["id"] for i in items), default=0) + 1


def parse_due(text):
    try:
        return datetime.strptime(text, "%Y-%m-%d").date().isoformat()
    except ValueError:
        raise argparse.ArgumentTypeError(f"마감일 형식은 YYYY-MM-DD 입니다: {text}")


def cmd_add(args):
    items = load(args.data)
    item = {"id": next_id(items), "title": args.title,
            "priority": PRIORITIES[args.priority], "due": args.due,
            "done": False, "created": datetime.now().isoformat(timespec="seconds")}
    items.append(item)
    save(args.data, items)
    print(f"추가됨 #{item['id']}: {item['title']} [우선순위 {item['priority']}]"
          + (f" 마감 {item['due']}" if item['due'] else ""))
    return 0


def cmd_list(args):
    items = load(args.data)
    shown = items if args.all else [i for i in items if not i["done"]]
    if args.sort == "priority":
        shown.sort(key=lambda i: (i["done"], PRIO_ORDER.get(i["priority"], 1), i["due"] or "9999"))
    elif args.sort == "due":
        shown.sort(key=lambda i: (i["done"], i["due"] or "9999-12-31"))
    if not shown:
        print("할일이 없습니다. 'add' 명령으로 추가해 보세요.")
        return 0
    today = date.today().isoformat()
    for i in shown:
        mark = "✔" if i["done"] else "○"
        due = ""
        if i["due"]:
            due = f" 마감:{i['due']}" + (" ⚠지남" if not i["done"] and i["due"] < today else "")
        print(f"{mark} #{i['id']:<3} [{i['priority']}] {i['title']}{due}")
    done = sum(1 for i in items if i["done"])
    print(f"— 전체 {len(items)}개 중 {done}개 완료")
    return 0


def find(items, item_id):
    for i in items:
        if i["id"] == item_id:
            return i
    print(f"오류: #{item_id} 할일을 찾을 수 없습니다.", file=sys.stderr)
    raise SystemExit(1)


def cmd_done(args):
    items = load(args.data)
    item = find(items, args.id)
    item["done"] = not args.undo
    save(args.data, items)
    print(f"{'완료' if item['done'] else '완료 취소'}: #{item['id']} {item['title']}")
    return 0


def cmd_remove(args):
    items = load(args.data)
    item = find(items, args.id)
    items.remove(item)
    save(args.data, items)
    print(f"삭제됨: #{item['id']} {item['title']}")
    return 0


def cmd_clear_done(args):
    items = load(args.data)
    kept = [i for i in items if not i["done"]]
    save(args.data, kept)
    print(f"완료된 할일 {len(items) - len(kept)}개를 지웠습니다.")
    return 0


def main(argv=None) -> int:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--data", type=Path, default=argparse.SUPPRESS,
                        help=f"데이터 파일 경로 (기본값: {DEFAULT_DATA})")
    p = argparse.ArgumentParser(prog="todo-manager", parents=[common],
        description="우선순위와 마감일을 지원하는 할일 관리 도구입니다.",
        epilog="작성자: ?  |  예시: main.py add '보고서 제출' --priority 높음 --due 2026-12-31")
    sub = p.add_subparsers(dest="command", metavar="명령")

    s = sub.add_parser("add", parents=[common], help="할일 추가")
    s.add_argument("title", help="할일 제목")
    s.add_argument("--priority", choices=list(PRIORITIES), default="medium",
                   help="우선순위: high/medium/low 또는 높음/보통/낮음 (기본 보통)")
    s.add_argument("--due", type=parse_due, default=None, help="마감일 YYYY-MM-DD")
    s.set_defaults(func=cmd_add)

    s = sub.add_parser("list", parents=[common], help="할일 목록 보기")
    s.add_argument("--all", action="store_true", help="완료된 항목도 표시")
    s.add_argument("--sort", choices=["priority", "due", "id"], default="priority",
                   help="정렬 기준 (기본 priority)")
    s.set_defaults(func=cmd_list)

    s = sub.add_parser("done", parents=[common], help="할일 완료 처리")
    s.add_argument("id", type=int, help="할일 번호")
    s.add_argument("--undo", action="store_true", help="완료 취소")
    s.set_defaults(func=cmd_done)

    s = sub.add_parser("remove", parents=[common], help="할일 삭제")
    s.add_argument("id", type=int, help="할일 번호")
    s.set_defaults(func=cmd_remove)

    s = sub.add_parser("clear-done", parents=[common], help="완료된 할일 모두 삭제")
    s.set_defaults(func=cmd_clear_done)

    args = p.parse_args(argv)
    if not hasattr(args, "data"):
        args.data = DEFAULT_DATA
    if not getattr(args, "func", None):
        p.print_help()
        return 0
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
