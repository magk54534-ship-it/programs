#!/usr/bin/env python3
"""큰 파일 찾기 - 폴더를 재귀 스캔해 크기 상위 파일과 확장자별 합계를 보여줍니다.

삭제 기능은 없습니다. 리포트만 출력하므로 안심하고 실행할 수 있습니다.
"""
import argparse
import os
import sys
from collections import defaultdict
from pathlib import Path

__author__ = "?"


class KoreanArgumentParser(argparse.ArgumentParser):
    """인자 오류 시 한국어 메시지와 종료 코드 1을 사용합니다."""

    def error(self, message: str) -> None:
        self.print_usage(sys.stderr)
        print(f"오류: 인자가 올바르지 않습니다: {message}", file=sys.stderr)
        print("도움말을 보려면 --help 옵션을 사용하세요.", file=sys.stderr)
        raise SystemExit(1)


def human_size(num_bytes: int) -> str:
    """바이트 수를 사람이 읽기 쉬운 단위로 바꿉니다."""
    value = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB", "PB"):
        if value < 1024 or unit == "PB":
            if unit == "B":
                return f"{int(value)} B"
            return f"{value:.2f} {unit}"
        value /= 1024
    return f"{value:.2f} PB"  # 도달하지 않음


def scan(root: Path) -> tuple[list[tuple[int, Path]], dict[str, list[int]], int, int]:
    """폴더를 재귀 스캔합니다.

    반환값: (파일 목록[(크기, 경로)], 확장자별[합계, 개수], 전체 크기, 오류 수)
    심볼릭 링크 폴더는 따라가지 않아 무한 순환을 피합니다.
    """
    files: list[tuple[int, Path]] = []
    by_ext: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    total = 0
    errors = 0

    def on_error(_exc: OSError) -> None:
        nonlocal errors
        errors += 1

    for dirpath, dirnames, filenames in os.walk(root, onerror=on_error):
        # 심볼릭 링크 폴더는 내려가지 않습니다.
        dirnames[:] = [
            d for d in dirnames if not os.path.islink(os.path.join(dirpath, d))
        ]
        for name in filenames:
            path = Path(dirpath) / name
            try:
                if path.is_symlink():
                    continue
                size = path.stat().st_size
            except OSError:
                errors += 1
                continue
            files.append((size, path))
            total += size
            ext = path.suffix.lower() or "(확장자 없음)"
            by_ext[ext][0] += size
            by_ext[ext][1] += 1
    return files, by_ext, total, errors


def main(argv: list[str] | None = None) -> int:
    parser = KoreanArgumentParser(
        description="큰 파일 찾기: 폴더를 재귀 스캔해 크기 상위 파일과 확장자별 합계를 보여줍니다. (삭제 기능 없음, 리포트 전용)"
    )
    parser.add_argument(
        "path", nargs="?", default=".", help="스캔할 폴더 (기본값: 현재 폴더)"
    )
    parser.add_argument(
        "--top",
        type=int,
        default=20,
        metavar="N",
        help="크기 상위 몇 개까지 표시할지 (기본값: 20)",
    )
    parser.add_argument(
        "--min-mb",
        type=float,
        default=0.0,
        metavar="MB",
        help="이 크기(MB) 이상인 파일만 상위 목록에 표시 (기본값: 0, 전부 표시)",
    )
    parser.add_argument(
        "--ext-top",
        type=int,
        default=15,
        metavar="N",
        help="확장자별 요약에서 상위 몇 개까지 표시할지 (기본값: 15)",
    )
    args = parser.parse_args(argv)

    if args.top < 1:
        print("오류: --top 값은 1 이상이어야 합니다.", file=sys.stderr)
        return 1
    if args.ext_top < 1:
        print("오류: --ext-top 값은 1 이상이어야 합니다.", file=sys.stderr)
        return 1
    if args.min_mb < 0:
        print("오류: --min-mb 값은 0 이상이어야 합니다.", file=sys.stderr)
        return 1

    root = Path(args.path).expanduser()
    if not root.exists():
        print(f"오류: 경로가 존재하지 않습니다: {root}", file=sys.stderr)
        return 1
    if not root.is_dir():
        print(f"오류: 폴더가 아닙니다: {root}", file=sys.stderr)
        return 1

    try:
        files, by_ext, total, errors = scan(root)
    except OSError as exc:
        print(f"오류: 폴더를 스캔하지 못했습니다: {exc}", file=sys.stderr)
        return 1

    print(f"스캔 폴더: {root.resolve()}")
    print(f"전체: 파일 {len(files):,}개, {human_size(total)} ({total:,} 바이트)")
    if errors:
        print(f"경고: 권한 문제 등으로 읽지 못한 항목 {errors:,}개는 건너뛰었습니다.")

    min_bytes = int(args.min_mb * 1024 * 1024)
    shown = sorted(
        (item for item in files if item[0] >= min_bytes),
        key=lambda item: item[0],
        reverse=True,
    )
    label = f"크기 상위 {args.top}개"
    if args.min_mb > 0:
        label += f" ({args.min_mb:g} MB 이상만, 해당 파일 {len(shown):,}개)"
    print(f"\n[{label}]")
    if not shown:
        print("  (조건에 맞는 파일이 없습니다)")
    for rank, (size, path) in enumerate(shown[: args.top], start=1):
        ratio = (size / total * 100) if total else 0.0
        try:
            display = path.relative_to(root)
        except ValueError:
            display = path
        print(f"  {rank:>3}. {human_size(size):>11}  ({ratio:5.1f}%)  {display}")

    print(f"\n[확장자별 합계 상위 {args.ext_top}개]")
    if not by_ext:
        print("  (파일이 없습니다)")
    ranked_ext = sorted(by_ext.items(), key=lambda item: item[1][0], reverse=True)
    for ext, (size, count) in ranked_ext[: args.ext_top]:
        ratio = (size / total * 100) if total else 0.0
        print(
            f"  {ext:<16} {human_size(size):>11}  ({ratio:5.1f}%)  파일 {count:,}개"
        )
    if len(ranked_ext) > args.ext_top:
        rest_size = sum(size for _ext, (size, _c) in ranked_ext[args.ext_top :])
        rest_count = sum(count for _ext, (_s, count) in ranked_ext[args.ext_top :])
        print(
            f"  {'(그 외)':<16} {human_size(rest_size):>11}           "
            f"파일 {rest_count:,}개, 확장자 {len(ranked_ext) - args.ext_top}종"
        )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n중단되었습니다.", file=sys.stderr)
        sys.exit(1)
