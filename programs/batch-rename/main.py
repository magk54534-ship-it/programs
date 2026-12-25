#!/usr/bin/env python3
"""대량 이름변경 - 접두/접미/번호/치환
author: ?
"""
import argparse, re, sys
from pathlib import Path

def build_name(p: Path, idx: int, args) -> str:
    stem, suffix = p.stem, p.suffix
    if args.replace:
        old, new = args.replace
        stem = stem.replace(old, new)
    if args.regex:
        try: stem = re.sub(args.regex[0], args.regex[1], stem)
        except re.error as e: raise ValueError(f"정규식 오류: {e}")
    if args.lower: stem = stem.lower()
    if args.upper: stem = stem.upper()
    name = f"{args.prefix}{stem}{args.suffix}"
    if args.number:
        num = str(args.start + idx * args.step).zfill(args.pad)
        name = f"{name}_{num}" if args.number_position == "end" else f"{num}_{name}"
    return name + suffix

def main():
    ap = argparse.ArgumentParser(description="대량 이름변경: 기본은 미리보기(dry-run)이며 --apply를 줘야 실제로 바꿉니다.")
    ap.add_argument("path", nargs="?", default=".", help="대상 폴더")
    ap.add_argument("--pattern", default="*", help="파일 패턴 (예: '*.jpg')")
    ap.add_argument("--prefix", default="", help="앞에 붙일 접두사")
    ap.add_argument("--suffix", default="", help="확장자 앞에 붙일 접미사")
    ap.add_argument("--replace", nargs=2, metavar=("찾을말","바꿀말"), help="이름 속 문자열 치환")
    ap.add_argument("--regex", nargs=2, metavar=("패턴","바꿀말"), help="정규식 치환")
    ap.add_argument("--number", action="store_true", help="번호 붙이기")
    ap.add_argument("--number-position", choices=["start","end"], default="end", help="번호 위치")
    ap.add_argument("--start", type=int, default=1, help="시작 번호")
    ap.add_argument("--step", type=int, default=1, help="번호 증가폭")
    ap.add_argument("--pad", type=int, default=3, help="번호 자릿수 (0 채움)")
    ap.add_argument("--lower", action="store_true", help="소문자로")
    ap.add_argument("--upper", action="store_true", help="대문자로")
    ap.add_argument("--recursive", action="store_true", help="하위 폴더 포함")
    ap.add_argument("--dry-run", action="store_true", help="미리보기만 (기본 동작)")
    ap.add_argument("--apply", action="store_true", help="실제로 이름 변경")
    args = ap.parse_args()
    root = Path(args.path).expanduser()
    if not root.is_dir():
        print(f"오류: 폴더가 아닙니다: {root}", file=sys.stderr); return 2
    if args.pad < 1: print("오류: --pad는 1 이상이어야 합니다.", file=sys.stderr); return 2
    files = sorted((root.rglob(args.pattern) if args.recursive else root.glob(args.pattern)))
    files = [f for f in files if f.is_file()]
    if not files: print("대상 파일이 없습니다."); return 0
    plan, seen = [], set()
    try:
        for i, p in enumerate(files):
            new = p.with_name(build_name(p, i, args))
            if new == p: continue
            if new in seen or (new.exists() and new not in files):
                print(f"건너뜀(충돌): {p.name} -> {new.name}", file=sys.stderr); continue
            seen.add(new); plan.append((p, new))
    except ValueError as e:
        print(f"오류: {e}", file=sys.stderr); return 2
    if not plan: print("변경할 파일이 없습니다."); return 0
    for old, new in plan: print(f"{old}  ->  {new.name}")
    if not args.apply:
        print(f"\n미리보기: {len(plan)}개 변경 예정입니다. 실제로 바꾸려면 --apply를 붙이세요."); return 0
    # 충돌 방지를 위해 임시 이름으로 먼저 이동
    done = 0
    try:
        temps = []
        for i, (old, new) in enumerate(plan):
            tmp = old.with_name(f".__rename_tmp_{i}__{old.name}")
            old.rename(tmp); temps.append((tmp, new))
        for tmp, new in temps: tmp.rename(new); done += 1
    except OSError as e:
        print(f"오류: 이름 변경 중 실패 ({done}/{len(plan)} 완료): {e}", file=sys.stderr); return 1
    print(f"\n완료: {done}개 파일 이름을 바꿨습니다."); return 0

if __name__ == "__main__":
    try: sys.exit(main())
    except KeyboardInterrupt: print("\n중단되었습니다.", file=sys.stderr); sys.exit(130)
