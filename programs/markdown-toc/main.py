#!/usr/bin/env python3
"""마크다운 목차(TOC) 자동 생성: 헤딩을 추출해 앵커 링크 목록을 만듭니다."""
__author__ = "?"

import argparse
import re
import sys
from pathlib import Path

HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
START_MARK = "<!-- TOC -->"
END_MARK = "<!-- /TOC -->"


def anchor(text: str, seen: dict) -> str:
    """GitHub 방식 앵커를 만듭니다 (한글 유지, 중복 시 -1, -2)."""
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)  # 링크는 텍스트만
    text = re.sub(r"[`*_~]", "", text)
    slug = text.strip().lower()
    slug = re.sub(r"[^\w\- ]", "", slug, flags=re.UNICODE)
    slug = slug.replace(" ", "-")
    count = seen.get(slug, 0)
    seen[slug] = count + 1
    return slug if count == 0 else f"{slug}-{count}"


def extract_headings(lines, min_depth, max_depth):
    headings = []
    in_code = False
    for line in lines:
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = HEADING_RE.match(line)
        if m:
            level = len(m.group(1))
            title = m.group(2).strip()
            if title.lower() in ("목차", "toc", "table of contents"):
                continue
            if min_depth <= level <= max_depth:
                headings.append((level, title))
    return headings


def build_toc(headings) -> str:
    if not headings:
        return ""
    base = min(level for level, _ in headings)
    seen = {}
    out = []
    for level, title in headings:
        indent = "  " * (level - base)
        out.append(f"{indent}- [{title}](#{anchor(title, seen)})")
    return "\n".join(out)


def insert_toc(content: str, toc: str) -> str:
    block = f"{START_MARK}\n{toc}\n{END_MARK}"
    if START_MARK in content and END_MARK in content:
        pattern = re.compile(re.escape(START_MARK) + r".*?" + re.escape(END_MARK), re.DOTALL)
        return pattern.sub(block, content, count=1)
    lines = content.splitlines()
    # 첫 번째 H1 제목 뒤에 삽입, 없으면 맨 앞
    for i, line in enumerate(lines):
        if re.match(r"^#\s+", line):
            lines[i + 1:i + 1] = ["", block]
            return "\n".join(lines) + "\n"
    return block + "\n\n" + content


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="markdown-toc",
        description="마크다운 파일의 헤딩으로 목차(앵커 링크)를 자동 생성합니다.",
        epilog="작성자: ?  |  예시: main.py 문서.md --in-place",
    )
    p.add_argument("file", type=Path, help="마크다운 파일 경로")
    p.add_argument("--min-depth", type=int, default=1, help="포함할 최소 헤딩 깊이 (기본 1)")
    p.add_argument("--max-depth", type=int, default=3, help="포함할 최대 헤딩 깊이 (기본 3)")
    p.add_argument("--in-place", action="store_true",
                   help="파일에 목차를 직접 삽입/갱신 (<!-- TOC --> 마커가 있으면 그 자리 교체)")
    p.add_argument("--output", type=Path, default=None,
                   help="목차가 삽입된 결과를 이 파일에 저장 (원본 유지)")
    args = p.parse_args(argv)

    if not (1 <= args.min_depth <= args.max_depth <= 6):
        print("오류: 깊이는 1~6 사이이고 min ≤ max 여야 합니다.", file=sys.stderr)
        return 2
    if args.in_place and args.output:
        print("오류: --in-place와 --output은 함께 쓸 수 없습니다.", file=sys.stderr)
        return 2
    try:
        content = args.file.read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"오류: 파일을 찾을 수 없습니다: {args.file}", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"오류: 파일을 읽을 수 없습니다: {e}", file=sys.stderr)
        return 1

    headings = extract_headings(content.splitlines(), args.min_depth, args.max_depth)
    if not headings:
        print("헤딩을 찾을 수 없습니다.", file=sys.stderr)
        return 1
    toc = build_toc(headings)

    if args.in_place or args.output:
        target = args.file if args.in_place else args.output
        try:
            target.write_text(insert_toc(content, toc), encoding="utf-8")
        except OSError as e:
            print(f"오류: 파일을 쓸 수 없습니다: {e}", file=sys.stderr)
            return 1
        print(f"목차 {len(headings)}개 항목을 {target}에 삽입했습니다.")
    else:
        print(toc)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
