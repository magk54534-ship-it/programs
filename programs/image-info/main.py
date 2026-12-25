#!/usr/bin/env python3
"""이미지 정보 조회 도구. 작성자: ?"""
import argparse, json, sys
from pathlib import Path

EXTS = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".tiff", ".tif"}

def human(n):
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024 or u == "GB":
            return f"{n:.1f} {u}" if u != "B" else f"{n} B"
        n /= 1024

def collect(paths, recursive):
    files = []
    for p in paths:
        path = Path(p)
        if not path.exists():
            print(f"오류: 경로가 없습니다: {p}", file=sys.stderr); continue
        if path.is_dir():
            it = path.rglob("*") if recursive else path.glob("*")
            files += sorted(f for f in it if f.is_file() and f.suffix.lower() in EXTS)
        else:
            files.append(path)
    return files

def main():
    ap = argparse.ArgumentParser(description="이미지의 크기·포맷·모드 등 정보를 조회합니다.", epilog="작성자: ?")
    ap.add_argument("paths", nargs="+", help="이미지 파일 또는 폴더 (여러 개 가능)")
    ap.add_argument("-r", "--recursive", action="store_true", help="폴더를 재귀적으로 탐색")
    ap.add_argument("--json", action="store_true", help="JSON 형식으로 출력")
    args = ap.parse_args()
    try:
        from PIL import Image
    except ImportError:
        print("오류: Pillow가 필요합니다. 설치: pip install Pillow", file=sys.stderr); return 1
    files = collect(args.paths, args.recursive)
    if not files:
        print("오류: 처리할 이미지가 없습니다.", file=sys.stderr); return 1
    results, errors = [], 0
    for f in files:
        try:
            with Image.open(f) as im:
                info = {"파일": str(f), "포맷": im.format, "모드": im.mode,
                        "너비": im.width, "높이": im.height,
                        "프레임수": getattr(im, "n_frames", 1),
                        "파일크기": f.stat().st_size}
                dpi = im.info.get("dpi")
                if dpi: info["DPI"] = [round(float(d), 1) for d in dpi]
            results.append(info)
        except Exception as e:
            errors += 1
            print(f"오류: {f}: {e}", file=sys.stderr)
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            print(f"{r['파일']}")
            print(f"  포맷: {r['포맷']}  모드: {r['모드']}  크기: {r['너비']}x{r['높이']}px"
                  f"  프레임: {r['프레임수']}  용량: {human(r['파일크기'])}"
                  + (f"  DPI: {r['DPI']}" if "DPI" in r else ""))
        print(f"\n총 {len(results)}개 성공, {errors}개 실패")
    return 1 if errors and not results else 0

if __name__ == "__main__":
    sys.exit(main())
