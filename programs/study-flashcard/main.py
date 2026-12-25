#!/usr/bin/env python3
"""플래시카드: 카드를 추가하고 퀴즈로 복습하며 정답률을 기록합니다."""
__author__ = "?"

import argparse
import json
import random
import sys
from pathlib import Path

DEFAULT_DATA = Path.home() / ".local" / "share" / "study-flashcard" / "cards.json"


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


def rate(card) -> str:
    if card["attempts"] == 0:
        return "미학습"
    return f"{card['correct'] / card['attempts'] * 100:.0f}% ({card['correct']}/{card['attempts']})"


def cmd_add(args):
    items = load(args.data)
    card = {"id": max((c["id"] for c in items), default=0) + 1,
            "front": args.front, "back": args.back, "deck": args.deck,
            "correct": 0, "attempts": 0}
    items.append(card)
    save(args.data, items)
    print(f"카드 추가됨 #{card['id']} [{card['deck']}] {card['front']} → {card['back']}")
    return 0


def cmd_list(args):
    items = load(args.data)
    if args.deck:
        items = [c for c in items if c["deck"] == args.deck]
    if not items:
        print("카드가 없습니다. 'add' 명령으로 추가해 보세요.")
        return 0
    for c in items:
        print(f"#{c['id']:<3} [{c['deck']}] {c['front']} → {c['back']}  정답률 {rate(c)}")
    print(f"— 총 {len(items)}장")
    return 0


def normalize(text: str) -> str:
    return " ".join(text.strip().lower().split())


def cmd_quiz(args):
    items = load(args.data)
    pool = [c for c in items if not args.deck or c["deck"] == args.deck]
    if not pool:
        print("퀴즈를 낼 카드가 없습니다. 먼저 카드를 추가하세요.", file=sys.stderr)
        return 1
    if args.weak:
        pool.sort(key=lambda c: (c["correct"] / c["attempts"]) if c["attempts"] else -1)
    elif args.shuffle:
        random.shuffle(pool)
    pool = pool[: args.count] if args.count else pool

    print(f"📚 퀴즈 시작: {len(pool)}장 (종료하려면 q 입력)")
    correct = 0
    answered = 0
    for idx, card in enumerate(pool, 1):
        print(f"\n[{idx}/{len(pool)}] {card['front']}")
        try:
            answer = input("정답: ").strip()
        except EOFError:
            print("\n입력이 끝나 퀴즈를 종료합니다.")
            break
        if answer.lower() in ("q", "quit", "종료"):
            print("퀴즈를 종료합니다.")
            break
        answered += 1
        card["attempts"] += 1
        if normalize(answer) == normalize(card["back"]):
            card["correct"] += 1
            correct += 1
            print("✔ 정답입니다!")
        else:
            print(f"✘ 오답입니다. 정답: {card['back']}")
    save(args.data, items)
    if answered:
        print(f"\n결과: {answered}문제 중 {correct}개 정답 ({correct / answered * 100:.0f}%)")
    return 0


def cmd_stats(args):
    items = load(args.data)
    if not items:
        print("카드가 없습니다.")
        return 0
    attempts = sum(c["attempts"] for c in items)
    correct = sum(c["correct"] for c in items)
    print(f"전체 카드 {len(items)}장")
    if attempts:
        print(f"누적 정답률: {correct}/{attempts} ({correct / attempts * 100:.0f}%)")
    else:
        print("아직 퀴즈 기록이 없습니다.")
    weak = sorted([c for c in items if c["attempts"]],
                  key=lambda c: c["correct"] / c["attempts"])[:5]
    if weak:
        print("약한 카드 TOP 5:")
        for c in weak:
            print(f"  #{c['id']} {c['front']} → {c['back']}  정답률 {rate(c)}")
    return 0


def cmd_delete(args):
    items = load(args.data)
    for c in items:
        if c["id"] == args.id:
            items.remove(c)
            save(args.data, items)
            print(f"삭제됨: #{c['id']} {c['front']}")
            return 0
    print(f"오류: #{args.id} 카드를 찾을 수 없습니다.", file=sys.stderr)
    return 1


def main(argv=None) -> int:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--data", type=Path, default=argparse.SUPPRESS,
                        help=f"데이터 파일 경로 (기본값: {DEFAULT_DATA})")
    p = argparse.ArgumentParser(prog="study-flashcard", parents=[common],
        description="플래시카드를 만들고 퀴즈로 복습하는 학습 도구입니다.",
        epilog="작성자: ?  |  예시: main.py add apple 사과 --deck 영어 && main.py quiz")
    sub = p.add_subparsers(dest="command", metavar="명령")

    s = sub.add_parser("add", parents=[common], help="카드 추가 (앞면 뒷면)")
    s.add_argument("front", help="앞면 (질문/단어)")
    s.add_argument("back", help="뒷면 (정답/뜻)")
    s.add_argument("--deck", default="기본", help="덱 이름 (기본값: 기본)")
    s.set_defaults(func=cmd_add)

    s = sub.add_parser("list", parents=[common], help="카드 목록")
    s.add_argument("--deck", default=None, help="특정 덱만 표시")
    s.set_defaults(func=cmd_list)

    s = sub.add_parser("quiz", parents=[common], help="퀴즈 풀기")
    s.add_argument("--count", type=int, default=0, help="문제 수 (기본 전체)")
    s.add_argument("--deck", default=None, help="특정 덱만 출제")
    s.add_argument("--shuffle", action="store_true", help="무작위 순서로 출제")
    s.add_argument("--weak", action="store_true", help="정답률 낮은 카드부터 출제")
    s.set_defaults(func=cmd_quiz)

    s = sub.add_parser("stats", parents=[common], help="정답률 통계")
    s.set_defaults(func=cmd_stats)

    s = sub.add_parser("delete", parents=[common], help="카드 삭제")
    s.add_argument("id", type=int, help="카드 번호")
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
