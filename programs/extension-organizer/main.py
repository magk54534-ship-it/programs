#!/usr/bin/env python3
"""확장자별 폴더 정리 (--dry-run/--apply, 충돌 처리)
author: ?
"""
import argparse, shutil, sys
from pathlib import Path

CATEGORIES = {
    "이미지": {".jpg",".jpeg",".png",".gif",".bmp",".webp",".svg",".heic"},
    "문서": {".pdf",".docx",".doc",".xlsx",".xls",".pptx",".txt",".md",".hwp",".csv"},
    "음악": {".mp3",".wav",".flac",".ogg",".m4a"},
    "동영상": {".mp4",".mkv",".avi",".mov",".webm"},
    "압축": {".zip",".tar",".gz",".7z",".rar"},
    "코드": {".py",".js",".ts",".java",".c",".cpp",".html",".css",".json"},
}
EXT_TO_CAT = {e: c for c, exts in CATEGORIES.items() for e in exts}

def dest_for(p: Path, root: Path, by_category: bool) -> Path:
    ext = p.suffix.lower()
    folder = EXT_TO_CAT.get(ext, "기타") if by_category else (ext.lstrip(".") or "확장자없음")
    dest = root / folder / p.name
    if dest.exists() and dest.resolve() != p.resolve():
        stem, suffix, i = p.stem, p.suffix, 1
        while dest.exists():
            dest = root / folder / f"{stem} ({i}){suffix}"; i += 1
    return dest

def main():
    ap = argparse.ArgumentParser(description="확장자별 폴더 정리: 기본은 미리보기, --apply를 줘야 이동합니다.")
    ap.add_argument("path", nargs="?", default=".", help="정리할 폴더")
    ap.add_argument("--by-category", action="store_true", help="확장자 대신 이미지/문서 등 분류 폴더로 정리")
    ap.add_argument("--recursive", action="store_true", help="하위 폴더 파일도 포함")
    ap.add_argument("--dry-run", action="store_true", help="미리보기만 (기본 동작)")
    ap.add_argument("--apply", action="store_true", help="실제로 이동")
    args = ap.parse_args()
    root = Path(args.path).expanduser()
    if not root.is_dir(): print(f"오류: 폴더가 아닙니다: {root}", file=sys.stderr); return 2
    src = root.rglob("*") if args.recursive else root.iterdir()
    plan, planned = [], set()
    for p in sorted(src):
        if not p.is_file() or p.name.startswith("."): continue
        # 이미 제자리(분류 폴더 안)인 파일은 건너뜀
        dest = dest_for(p, root, args.by_category)
        if dest.parent == p.parent: continue
        while dest in planned:  # 계획 단계 충돌
            dest = dest.with_name(f"{dest.stem} (복사본){dest.suffix}")
        planned.add(dest); plan.append((p, dest))
    if not plan: print("정리할 파일이 없습니다."); return 0
    for old, new in plan: print(f"{old.name}  ->  {new.parent.name}/{new.name}")
    if not args.apply:
        print(f"\n미리보기: {len(plan)}개 이동 예정입니다. 실행하려면 --apply를 붙이세요."); return 0
    done = failed = 0
    for old, new in plan:
        try:
            new.parent.mkdir(parents=True, exist_ok=True); shutil.move(str(old), str(new)); done += 1
        except OSError as e: failed += 1; print(f"이동 실패: {old}: {e}", file=sys.stderr)
    print(f"\n완료: {done}개 이동, {failed}개 실패")
    return 1 if failed else 0

if __name__ == "__main__":
    try: sys.exit(main())
    except KeyboardInterrupt: print("\n중단되었습니다.", file=sys.stderr); sys.exit(130)
