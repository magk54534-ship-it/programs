#!/usr/bin/env python3
"""로컬 마크다운 링크 검사(오프라인): 상대경로 링크·이미지와 앵커를 검증합니다."""
__author__ = "?"

import argparse
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

MARKDOWN_SUFFIXES = {".md", ".markdown", ".mdx"}
DEFAULT_EXCLUDE = {".git", "node_modules", ".venv", "venv", "__pycache__", ".idea"}
EXTERNAL_SCHEMES = {"http", "https", "ftp", "ftps", "mailto", "tel", "data",
                    "javascript", "ssh", "git"}

INLINE_LINK_RE = re.compile(
    r"!?\[[^\]]*\]\(\s*(<[^>\s]+>|[^\s()]+(?:\([^()]*\)[^\s()]*)*)"
    r"(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^()]*\)))?\s*\)"
)
REF_DEF_RE = re.compile(r"^\s{0,3}\[([^\]]+)\]:\s*(<[^>\s]+>|\S+)")
HTML_LINK_RE = re.compile(r"""<(?:a|img)\b[^>]*?\b(?:href|src)\s*=\s*["']([^"']*)["']""",
                          re.IGNORECASE)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
HTML_ID_RE = re.compile(r"""<(?:a|[^>]+)\b[^>]*?\b(?:id|name)\s*=\s*["']([^"']+)["']""",
                        re.IGNORECASE)
INLINE_CODE_RE = re.compile(r"(`+)(?:(?!\1).)*?\1")


class KoreanArgumentParser(argparse.ArgumentParser):
    """argparse 오류도 한국어 메시지와 종료 코드 1로 처리합니다."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("add_help", False)
        super().__init__(*args, **kwargs)
        self.add_argument("-h", "--help", action="help",
                          help="이 도움말을 표시하고 종료")
        self._positionals.title = "위치 인자"
        self._optionals.title = "선택 인자"

    def error(self, message):
        self.print_usage(sys.stderr)
        print(f"오류: 인자가 올바르지 않습니다. ({message})", file=sys.stderr)
        print("도움말을 보려면 -h 또는 --help를 사용하세요.", file=sys.stderr)
        raise SystemExit(1)


def slugify(text: str) -> str:
    """GitHub 방식 앵커를 만듭니다 (한글 유지)."""
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)       # 이미지 -> 대체 텍스트
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)        # 링크 -> 텍스트
    text = re.sub(r"<[^>]+>", "", text)                          # HTML 태그 제거
    text = re.sub(r"[`*_~]", "", text)
    slug = text.strip().lower()
    slug = re.sub(r"[^\w\- ]", "", slug, flags=re.UNICODE)
    return slug.replace(" ", "-")


def collect_anchors(path: Path, cache: dict) -> set[str]:
    """마크다운 파일의 제목 앵커와 HTML id/name 앵커를 모읍니다."""
    key = str(path)
    if key in cache:
        return cache[key]
    anchors: set[str] = set()
    seen: dict[str, int] = {}
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        cache[key] = anchors
        return anchors
    in_fence = False
    prev_line = ""
    for line in lines:
        if line.strip().startswith(("```", "~~~")):
            in_fence = not in_fence
            prev_line = ""
            continue
        if in_fence:
            prev_line = ""
            continue
        for m in HTML_ID_RE.finditer(line):
            anchors.add(unquote(m.group(1)).lower())
        m = HEADING_RE.match(line)
        title = None
        if m:
            title = m.group(2)
        elif re.match(r"^(=+|-+)\s*$", line) and prev_line.strip():
            title = prev_line.strip()  # Setext 제목 (=== / --- 밑줄)
        if title:
            slug = slugify(title)
            count = seen.get(slug, 0)
            seen[slug] = count + 1
            anchors.add(slug if count == 0 else f"{slug}-{count}")
        prev_line = line
    cache[key] = anchors
    return anchors


def iter_markdown_files(paths, exclude):
    files = []
    for base in paths:
        if base.is_file():
            if base.suffix.lower() in MARKDOWN_SUFFIXES:
                files.append(base)
            else:
                files.append(base)  # 직접 지정한 파일은 확장자와 무관하게 검사
        else:
            for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
                dirnames[:] = sorted(d for d in dirnames if d not in exclude)
                for name in sorted(filenames):
                    if Path(name).suffix.lower() in MARKDOWN_SUFFIXES:
                        files.append(Path(dirpath) / name)
    # 중복 제거(순서 유지)
    return list(dict.fromkeys(files))


def extract_links(line: str):
    """한 줄에서 링크 대상들을 뽑습니다. 코드 스팬 안은 무시합니다."""
    cleaned = INLINE_CODE_RE.sub(lambda m: " " * len(m.group(0)), line)
    targets = [m.group(1) for m in INLINE_LINK_RE.finditer(cleaned)]
    ref = REF_DEF_RE.match(cleaned)
    if ref and not ref.group(1).startswith("^"):  # 각주 정의는 제외
        targets.append(ref.group(2))
    targets.extend(m.group(1) for m in HTML_LINK_RE.finditer(cleaned))
    return targets


def check_target(raw: str, source: Path, root, check_anchors: bool, cache: dict):
    """문제가 있으면 사유 문자열, 없거나 검사 대상이 아니면 None을 반환합니다."""
    target = raw.strip()
    if target.startswith("<") and target.endswith(">"):
        target = target[1:-1].strip()
    if not target:
        return "링크 대상이 비어 있습니다"
    if target.startswith("//"):
        return None  # 프로토콜 상대 외부 링크
    parts = urlsplit(target)
    if parts.scheme.lower() in EXTERNAL_SCHEMES:
        return None  # 오프라인 검사라 외부 링크는 건너뜁니다
    path_part = unquote(parts.path)
    fragment = unquote(parts.fragment)
    if not path_part:
        dest = source  # 같은 파일 안의 앵커
    elif path_part.startswith("/"):
        dest = (root / path_part.lstrip("/")) if root else Path(path_part)
    else:
        dest = source.parent / path_part
    dest = Path(os.path.normpath(dest))
    if not dest.exists():
        return "대상 파일/폴더가 없습니다"
    if (check_anchors and fragment and dest.is_file()
            and dest.suffix.lower() in MARKDOWN_SUFFIXES):
        if fragment.lower() not in collect_anchors(dest, cache):
            return "대상 파일에 해당 앵커(#제목)가 없습니다"
    return None


def main(argv=None) -> int:
    p = KoreanArgumentParser(
        prog="markdown-link-checker",
        description="폴더를 재귀 스캔해 마크다운의 상대경로 링크·이미지 존재 여부와 "
                    "앵커(#제목)를 오프라인으로 검사합니다. 외부 URL은 건너뜁니다.",
        epilog="작성자: ?  |  예시: main.py docs/  (깨진 링크가 있으면 종료 코드 1)",
    )
    p.add_argument("paths", nargs="*", type=Path, default=[Path(".")],
                   help="검사할 폴더 또는 마크다운 파일 (여러 개 가능, 기본: 현재 폴더)")
    p.add_argument("--exclude", action="append", default=[], metavar="폴더명",
                   help="스캔에서 제외할 폴더 이름 (여러 번 지정 가능)")
    p.add_argument("--root", type=Path, default=None,
                   help="'/'로 시작하는 절대 링크를 이 폴더 기준으로 해석")
    p.add_argument("--no-anchors", action="store_true",
                   help="앵커(#제목) 검사를 하지 않음")
    args = p.parse_args(argv)

    for path in args.paths:
        if not path.exists():
            print(f"오류: 경로를 찾을 수 없습니다: {path}", file=sys.stderr)
            return 1
    if args.root is not None and not args.root.is_dir():
        print(f"오류: --root 폴더를 찾을 수 없습니다: {args.root}", file=sys.stderr)
        return 1

    exclude = DEFAULT_EXCLUDE | set(args.exclude)
    files = iter_markdown_files(args.paths, exclude)
    if not files:
        print("검사할 마크다운 파일(.md 등)을 찾지 못했습니다.")
        return 0

    broken: list[str] = []
    link_count = 0
    anchor_cache: dict = {}
    for md_file in files:
        try:
            lines = md_file.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError as e:
            broken.append(f"{md_file}: 파일을 읽을 수 없습니다 ({e.strerror or e})")
            continue
        in_fence = False
        for lineno, line in enumerate(lines, start=1):
            if line.strip().startswith(("```", "~~~")):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for raw in extract_links(line):
                link_count += 1
                reason = check_target(raw, md_file, args.root,
                                      not args.no_anchors, anchor_cache)
                if reason:
                    broken.append(f"{md_file}:{lineno}: 깨진 링크 '{raw}' — {reason}")

    print(f"검사 파일 {len(files)}개, 링크 {link_count}개")
    if broken:
        print(f"\n깨진 링크 {len(broken)}건:")
        for item in broken:
            print(f"  {item}")
        return 1
    print("깨진 링크가 없습니다.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
