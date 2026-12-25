#!/usr/bin/env python3
"""폴더별 일괄 압축 - 하위 폴더마다 zip 파일 하나로 압축합니다.

기본 동작은 미리보기입니다. 실제로 압축하려면 --apply 옵션이 필요합니다.
"""
import argparse
import os
import sys
import zipfile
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


def collect_files(folder: Path) -> tuple[list[Path], int, int]:
    """폴더 안 파일 목록, 전체 크기, 건너뛴 항목 수를 반환합니다.

    심볼릭 링크 폴더는 따라가지 않습니다.
    """
    files: list[Path] = []
    total = 0
    skipped = 0

    def on_error(_exc: OSError) -> None:
        nonlocal skipped
        skipped += 1

    for dirpath, dirnames, filenames in os.walk(folder, onerror=on_error):
        dirnames[:] = [
            d for d in dirnames if not os.path.islink(os.path.join(dirpath, d))
        ]
        for name in filenames:
            path = Path(dirpath) / name
            try:
                total += path.stat().st_size
            except OSError:
                skipped += 1
                continue
            files.append(path)
    return files, total, skipped


def make_zip(folder: Path, target: Path, files: list[Path], level: int) -> int:
    """임시 파일에 먼저 쓰고 완성되면 교체해, 실패해도 기존 zip을 깨지 않습니다.

    zip 내부 경로는 폴더 이름을 최상위로 둡니다. (예: 사진/2024/a.jpg)
    반환값은 만들어진 zip 파일 크기입니다.
    """
    tmp = target.with_name(target.name + ".tmp")
    try:
        with zipfile.ZipFile(
            tmp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=level
        ) as zf:
            if not files:
                # 빈 폴더도 zip 안에 폴더 항목으로 남깁니다.
                zf.writestr(folder.name + "/", "")
            for path in files:
                arcname = Path(folder.name) / path.relative_to(folder)
                zf.write(path, arcname)
        os.replace(tmp, target)
    except BaseException:
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass
        raise
    return target.stat().st_size


def main(argv: list[str] | None = None) -> int:
    parser = KoreanArgumentParser(
        description="폴더별 일괄 압축: 하위 폴더마다 zip 파일 하나로 압축합니다. 기본은 미리보기이며, --apply를 붙여야 실제로 압축합니다."
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="하위 폴더들이 들어 있는 기준 폴더 (기본값: 현재 폴더)",
    )
    parser.add_argument(
        "-o",
        "--out",
        metavar="폴더",
        default=None,
        help="zip 파일을 저장할 폴더 (기본값: 기준 폴더)",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="실제로 압축 실행 (없으면 미리보기만 출력)",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="이미 있는 zip 파일도 덮어쓰기 (기본값: 건너뛰기)",
    )
    parser.add_argument(
        "--level",
        type=int,
        default=6,
        metavar="0-9",
        help="압축 수준 0(무압축)~9(최대 압축) (기본값: 6)",
    )
    args = parser.parse_args(argv)

    if not 0 <= args.level <= 9:
        print("오류: --level 값은 0부터 9 사이여야 합니다.", file=sys.stderr)
        return 1

    root = Path(args.path).expanduser()
    if not root.exists():
        print(f"오류: 경로가 존재하지 않습니다: {root}", file=sys.stderr)
        return 1
    if not root.is_dir():
        print(f"오류: 폴더가 아닙니다: {root}", file=sys.stderr)
        return 1
    root = root.resolve()

    out_dir = Path(args.out).expanduser().resolve() if args.out else root
    if out_dir.exists() and not out_dir.is_dir():
        print(f"오류: 출력 경로가 폴더가 아닙니다: {out_dir}", file=sys.stderr)
        return 1

    # 출력 폴더가 기준 폴더 안에 있으면 그 폴더 자체는 압축 대상에서 제외합니다.
    try:
        subfolders = sorted(
            (
                p
                for p in root.iterdir()
                if p.is_dir() and not p.is_symlink() and p.resolve() != out_dir
            ),
            key=lambda p: p.name,
        )
    except OSError as exc:
        print(f"오류: 폴더 목록을 읽지 못했습니다: {exc}", file=sys.stderr)
        return 1

    mode = "실행" if args.apply else "미리보기 (실제로 압축하려면 --apply 추가)"
    print(f"기준 폴더: {root}")
    print(f"출력 폴더: {out_dir}")
    print(f"모드: {mode}\n")

    if not subfolders:
        print("압축할 하위 폴더가 없습니다.")
        return 0

    if args.apply:
        try:
            out_dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            print(f"오류: 출력 폴더를 만들지 못했습니다: {exc}", file=sys.stderr)
            return 1

    planned = created = skipped_existing = failed = 0
    total_before = total_after = 0

    for folder in subfolders:
        target = out_dir / f"{folder.name}.zip"
        files, size_before, unreadable = collect_files(folder)
        exists = target.exists()

        if exists and not args.overwrite:
            skipped_existing += 1
            print(
                f"  건너뜀  {folder.name}/  ->  {target.name} "
                f"(이미 있음, 파일 {len(files):,}개, {human_size(size_before)})"
            )
            continue

        planned += 1
        total_before += size_before
        note = "덮어쓰기" if exists else "새로 만들기"
        if unreadable:
            note += f", 읽지 못한 항목 {unreadable}개 제외"

        if not args.apply:
            print(
                f"  예정    {folder.name}/  ->  {target.name} "
                f"(파일 {len(files):,}개, {human_size(size_before)}, {note})"
            )
            continue

        try:
            size_after = make_zip(folder, target, files, args.level)
        except OSError as exc:
            failed += 1
            total_before -= size_before
            print(f"  실패    {folder.name}/  ->  {target.name}: {exc}", file=sys.stderr)
            continue
        created += 1
        total_after += size_after
        ratio = (size_after / size_before * 100) if size_before else 0.0
        print(
            f"  완료    {folder.name}/  ->  {target.name} "
            f"(파일 {len(files):,}개, {human_size(size_before)} -> "
            f"{human_size(size_after)}, 원본의 {ratio:.1f}%)"
        )

    print("\n[요약]")
    if args.apply:
        print(f"  압축 완료: {created}개, 건너뜀(이미 있음): {skipped_existing}개, 실패: {failed}개")
        print(f"  압축 전 합계: {human_size(total_before)}")
        print(f"  압축 후 합계: {human_size(total_after)}")
        if total_before:
            saved = total_before - total_after
            print(
                f"  절약: {human_size(saved)} "
                f"(원본의 {total_after / total_before * 100:.1f}% 크기)"
            )
    else:
        print(f"  압축 예정: {planned}개, 건너뜀(이미 있음): {skipped_existing}개")
        print(f"  압축 전 합계(예정분): {human_size(total_before)}")
        print("  아직 아무 파일도 만들지 않았습니다. 실행하려면 --apply를 붙이세요.")

    return 1 if failed else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n중단되었습니다.", file=sys.stderr)
        sys.exit(1)
