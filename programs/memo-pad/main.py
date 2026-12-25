#!/usr/bin/env python3
"""메모 관리: 제목/본문 메모를 JSON으로 저장하고 검색합니다."""
__author__ = "?"

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

DEFAULT_DATA = Path.home() / ".local" / "share" / "memo-pad" / "memos.json"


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


def find(items, memo_id):
    for m in items:
        if m["id"] == memo_id:
            return m
    print(f"오류: #{memo_id} 메모를 찾을 수 없습니다.", file=sys.stderr)
    raise SystemExit(1)


def preview(text: str, limit: int = 40) -> str:
    one = " ".join(text.split())
    return one if len(one) <= limit else one[:limit] + "…"


def cmd_add(args):
    items = load(args.data)
    body = args.body
    if body is None:
        print("본문을 입력하세요 (종료: 빈 줄에서 Ctrl+D):")
        body = sys.stdin.read().strip()
    memo = {"id": max((m["id"] for m in items), default=0) + 1,
            "title": args.title, "body": body, "tags": args.tag or [],
            "created": datetime.now().isoformat(timespec="seconds"),
            "updated": datetime.now().isoformat(timespec="seconds")}
    items.append(memo)
    save(args.data, items)
    print(f"저장됨 #{memo['id']}: {memo['title']}")
    return 0


def cmd_list(args):
    items = load(args.data)
    if args.tag:
        items = [m for m in items if args.tag in m.get("tags", [])]
    if not items:
        print("메모가 없습니다. 'add' 명령으로 추가해 보세요.")
        return 0
    for m in items:
        tags = f" #{' #'.join(m['tags'])}" if m.get("tags") else ""
        print(f"#{m['id']:<3} {m['title']}{tags}  ({m['created'][:10]}) — {preview(m['body'])}")
    print(f"— 총 {len(items)}개")
    return 0


def cmd_search(args):
    items = load(args.data)
    kw = args.keyword.lower()
    hits = [m for m in items if kw in m["title"].lower() or kw in m["body"].lower()
            or any(kw in t.lower() for t in m.get("tags", []))]
    if not hits:
        print(f"'{args.keyword}' 검색 결과가 없습니다.")
        return 0
    for m in hits:
        print(f"#{m['id']:<3} {m['title']} — {preview(m['body'], 60)}")
    print(f"— {len(hits)}개 찾음")
    return 0


def cmd_show(args):
    m = find(load(args.data), args.id)
    print(f"#{m['id']} {m['title']}")
    print(f"작성: {m['created']}  수정: {m['updated']}")
    if m.get("tags"):
        print(f"태그: {', '.join(m['tags'])}")
    print("-" * 40)
    print(m["body"] if m["body"] else "(본문 없음)")
    return 0


def cmd_delete(args):
    items = load(args.data)
    m = find(items, args.id)
    items.remove(m)
    save(args.data, items)
    print(f"삭제됨: #{m['id']} {m['title']}")
    return 0


def main(argv=None) -> int:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--data", type=Path, default=argparse.SUPPRESS,
                        help=f"데이터 파일 경로 (기본값: {DEFAULT_DATA})")
    p = argparse.ArgumentParser(prog="memo-pad", parents=[common],
        description="메모를 저장하고 검색하는 도구입니다.",
        epilog="작성자: ?  |  예시: main.py add '회의 메모' --body '내일 10시' --tag 업무")
    sub = p.add_subparsers(dest="command", metavar="명령")

    s = sub.add_parser("add", parents=[common], help="메모 추가")
    s.add_argument("title", help="메모 제목")
    s.add_argument("--body", default=None, help="메모 본문 (생략하면 표준입력으로 입력)")
    s.add_argument("--tag", action="append", help="태그 (여러 번 지정 가능)")
    s.set_defaults(func=cmd_add)

    s = sub.add_parser("list", parents=[common], help="메모 목록")
    s.add_argument("--tag", default=None, help="이 태그가 있는 메모만 표시")
    s.set_defaults(func=cmd_list)

    s = sub.add_parser("search", parents=[common], help="키워드로 메모 검색")
    s.add_argument("keyword", help="검색어")
    s.set_defaults(func=cmd_search)

    s = sub.add_parser("show", parents=[common], help="메모 상세 보기")
    s.add_argument("id", type=int, help="메모 번호")
    s.set_defaults(func=cmd_show)

    s = sub.add_parser("delete", parents=[common], help="메모 삭제")
    s.add_argument("id", type=int, help="메모 번호")
    s.set_defaults(func=cmd_delete)

    args = p.parse_args(argv)
    if not hasattr(args, "data"):
        args.data = DEFAULT_DATA
    if not getattr(args, "func", None):
        p.print_help()
        return 0
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
