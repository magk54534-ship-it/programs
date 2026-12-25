#!/usr/bin/env python3
"""이미지 포맷 변환 도구. 작성자: ?"""
import argparse, sys
from pathlib import Path

EXTS = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".tiff", ".tif"}
FMT_EXT = {"png": ".png", "jpg": ".jpg", "jpeg": ".jpg", "webp": ".webp", "bmp": ".bmp", "gif": ".gif"}

def main():
    ap = argparse.ArgumentParser(description="이미지를 png/jpg/webp 등 다른 포맷으로 변환합니다.", epilog="작성자: ?")
    ap.add_argument("input", help="입력 이미지 파일 또는 폴더")
    ap.add_argument("-f", "--format", required=True, choices=sorted(FMT_EXT), help="목표 포맷")
    ap.add_argument("--out-dir", help="출력 폴더 (기본: 입력과 같은 폴더)")
    ap.add_argument("--quality", type=int, default=90, help="jpg/webp 품질 1~100 (기본 90)")
    ap.add_argument("--background", default="white", help="투명 배경을 jpg로 바꿀 때 채울 색 (기본 white, 예: #000000)")
    ap.add_argument("--overwrite", action="store_true", help="기존 출력 파일 덮어쓰기 허용")
    args = ap.parse_args()
    if not 1 <= args.quality <= 100:
        ap.error("--quality는 1~100 사이여야 합니다.")
    try:
        from PIL import Image
    except ImportError:
        print("오류: Pillow가 필요합니다. 설치: pip install Pillow", file=sys.stderr); return 1
    src = Path(args.input)
    if not src.exists():
        print(f"오류: 입력이 없습니다: {src}", file=sys.stderr); return 1
    files = (sorted(f for f in src.glob("*") if f.is_file() and f.suffix.lower() in EXTS)
             if src.is_dir() else [src])
    if not files:
        print("오류: 처리할 이미지가 없습니다.", file=sys.stderr); return 1
    out_dir = Path(args.out_dir) if args.out_dir else None
    if out_dir: out_dir.mkdir(parents=True, exist_ok=True)
    fmt = "JPEG" if args.format in ("jpg", "jpeg") else args.format.upper()
    ok = fail = 0
    for f in files:
        out = (out_dir or f.parent) / (f.stem + FMT_EXT[args.format])
        if out.resolve() == f.resolve():
            print(f"건너뜀: 이미 같은 포맷입니다: {f}"); continue
        if out.exists() and not args.overwrite:
            print(f"건너뜀: 이미 존재합니다 (덮어쓰려면 --overwrite): {out}", file=sys.stderr); fail += 1; continue
        try:
            with Image.open(f) as im:
                im.load()
                img = im
                if fmt == "JPEG":
                    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
                        rgba = img.convert("RGBA")
                        bg = Image.new("RGB", rgba.size, args.background)
                        bg.paste(rgba, mask=rgba.split()[3]); img = bg
                    elif img.mode != "RGB":
                        img = img.convert("RGB")
                kw = {"quality": args.quality} if fmt in ("JPEG", "WEBP") else {}
                img.save(out, fmt, **kw)
            print(f"{f} -> {out}")
            ok += 1
        except Exception as e:
            print(f"오류: {f}: {e}", file=sys.stderr); fail += 1
    print(f"\n완료: {ok}개 성공, {fail}개 실패/건너뜀")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
