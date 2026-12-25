#!/usr/bin/env python3
"""빈 폴더 찾기/삭제 (--apply 없으면 목록만)
author: ?
"""
import argparse, sys
from pathlib import Path

def find_empty(root: Path, ignore_hidden: bool):
    empties = []
    # 깊은 폴더부터 검사해야 중첩 빈 폴더를 한 번에 찾을 수 있다
    dirs = [p for p in root.rglob("*") if p.is_dir() and not p.is_symlink()]
    dirs.sort(key=lambda p: len(p.parts), reverse=True)
    empty_set = set()
    for d in dirs:
        try: children = list(d.iterdir())
        except OSError as e: print(f"경고: 읽을 수 없음 {d}: {e}", file=sys.stderr); continue
        if ignore_hidden: children = [c for c in children if not c.name.startswith(".")]
        if all(c in empty_set for c in children):  # 자식이 없거나 전부 빈 폴더
            empties.append(d); empty_set.add(d)
    return sorted(empties)

def main():
    ap = argparse.ArgumentParser(description="빈 폴더 찾기: --apply 없이는 목록만 보여주고 삭제하지 않습니다.")
    ap.add_argument("path", nargs="?", default=".", help="검사할 폴더")
    ap.add_argument("--apply", action="store_true", help="찾은 빈 폴더를 실제로 삭제")
    ap.add_argument("--ignore-hidden", action="store_true", help="숨김 파일만 있는 폴더도 빈 것으로 간주")
    args = ap.parse_args()
    root = Path(args.path).expanduser()
    if not root.is_dir(): print(f"오류: 폴더가 아닙니다: {root}", file=sys.stderr); return 2
    empties = find_empty(root, args.ignore_hidden)
    if not empties: print("빈 폴더가 없습니다."); return 0
    print(f"빈 폴더 {len(empties)}개를 찾았습니다:")
    for d in empties: print(f"  {d}")
    if not args.apply:
        print("\n삭제하려면 --apply를 붙이세요. (루트 폴더 자체는 삭제하지 않습니다)"); return 0
    removed = failed = 0
    for d in sorted(empties, key=lambda p: len(p.parts), reverse=True):
        try:
            if args.ignore_hidden:
                for c in list(d.iterdir()):
                    if c.name.startswith(".") and c.is_file(): c.unlink()
            d.rmdir(); removed += 1
        except OSError as e: failed += 1; print(f"삭제 실패: {d}: {e}", file=sys.stderr)
    print(f"\n완료: {removed}개 삭제, {failed}개 실패")
    return 1 if failed else 0

if __name__ == "__main__":
    try: sys.exit(main())
    except KeyboardInterrupt: print("\n중단되었습니다.", file=sys.stderr); sys.exit(130)
