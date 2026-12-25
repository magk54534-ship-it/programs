#!/usr/bin/env python3
"""로컬 git 저장소 상태 요약: 브랜치, 변경 수, 마지막 커밋, 원격 유무를 보고합니다."""
__author__ = "?"

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

GIT_TIMEOUT = 15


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


def run_git(path: Path, *args: str, strip: bool = True) -> str | None:
    """git 명령을 실행해 stdout을 반환합니다. 실패하면 None.

    status --porcelain처럼 앞 공백이 의미를 갖는 출력은 strip=False로 받습니다.
    """
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        result = subprocess.run(
            ["git", "-C", str(path), *args],
            capture_output=True, text=True, timeout=GIT_TIMEOUT, env=env,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    return result.stdout.strip() if strip else result.stdout


def count_changes(path: Path):
    """(전체, 스테이징, 작업트리 수정, 미추적) 개수를 셉니다."""
    out = run_git(path, "status", "--porcelain=v1", "--untracked-files=all",
                  strip=False)
    if out is None:
        return None
    staged = modified = untracked = 0
    lines = [line for line in out.splitlines() if line]
    for line in lines:
        code = line[:2]
        if code == "??":
            untracked += 1
            continue
        if code[0] not in (" ", "?"):
            staged += 1
        if len(code) > 1 and code[1] not in (" ", "?"):
            modified += 1
    return len(lines), staged, modified, untracked


def ahead_behind(path: Path) -> str | None:
    out = run_git(path, "rev-list", "--left-right", "--count", "@{upstream}...HEAD")
    if out is None:
        return None
    parts = out.split()
    if len(parts) != 2:
        return None
    behind, ahead = parts
    if ahead == "0" and behind == "0":
        return "상류 브랜치와 동기화됨"
    return f"상류보다 앞섬 {ahead}개, 뒤처짐 {behind}개"


def report_one(path: Path, short: bool) -> bool:
    """한 경로를 보고합니다. 경로 자체가 잘못됐으면 False를 반환합니다."""
    label = str(path)
    if not path.exists():
        print(f"[{label}] 경로를 찾을 수 없습니다. 건너뜁니다.")
        return False
    workdir = path.parent if path.is_file() else path

    is_bare = run_git(workdir, "rev-parse", "--is-bare-repository") == "true"
    is_inside = run_git(workdir, "rev-parse", "--is-inside-work-tree") == "true"
    if not is_bare and not is_inside:
        print(f"[{label}] git 저장소가 아닙니다. 건너뜁니다.")
        return True

    toplevel = run_git(workdir, "rev-parse", "--show-toplevel") or str(workdir)
    branch = run_git(workdir, "branch", "--show-current")
    if not branch:
        head = run_git(workdir, "rev-parse", "--short", "HEAD")
        branch = f"(분리된 HEAD {head})" if head else "(브랜치 없음)"
    remotes_out = run_git(workdir, "remote")
    remotes = remotes_out.splitlines() if remotes_out else []
    # 원격 URL에는 토큰이 포함될 수 있어 이름만 표시합니다.
    remote_text = ", ".join(remotes) if remotes else "없음"
    last = run_git(workdir, "log", "-1", "--date=short", "--format=%ad %s")
    last_text = last if last else "아직 커밋이 없습니다"

    if is_bare:
        changes_text = "베어(bare) 저장소라 작업트리 변경 없음"
        sync_text = None
    else:
        counts = count_changes(workdir)
        if counts is None:
            changes_text = "변경 상태를 확인할 수 없습니다"
        else:
            total, staged, modified, untracked = counts
            if total == 0:
                changes_text = "변경 없음 (깨끗함)"
            else:
                changes_text = (f"커밋 안 된 변경 {total}건 "
                                f"(스테이징 {staged}, 수정 {modified}, 미추적 {untracked})")
        sync_text = ahead_behind(workdir)

    if short:
        print(f"{toplevel} | 브랜치 {branch} | {changes_text} | "
              f"마지막 커밋: {last_text} | 원격: {remote_text}")
        return True

    print(f"[{toplevel}]")
    print(f"  브랜치       : {branch}")
    print(f"  변경 상태    : {changes_text}")
    if sync_text:
        print(f"  동기화       : {sync_text}")
    print(f"  마지막 커밋  : {last_text}")
    print(f"  원격 저장소  : {remote_text}")
    return True


def main(argv=None) -> int:
    p = KoreanArgumentParser(
        prog="git-repo-report",
        description="로컬 git 저장소의 브랜치, 커밋 안 된 변경 수, 마지막 커밋, "
                    "원격 유무를 요약합니다. 저장소가 아닌 경로는 건너뛰고 계속 진행합니다.",
        epilog="작성자: ?  |  예시: main.py ~/projects/app ~/projects/blog --short",
    )
    p.add_argument("paths", nargs="*", type=Path, default=[Path(".")],
                   help="저장소 경로 (여러 개 가능, 기본: 현재 폴더)")
    p.add_argument("--short", action="store_true",
                   help="저장소마다 한 줄로 요약 출력")
    args = p.parse_args(argv)

    if shutil.which("git") is None:
        print("git을 찾을 수 없습니다. git을 설치한 뒤 다시 실행해 주세요. "
              "(https://git-scm.com/downloads)", file=sys.stderr)
        for path in args.paths:
            print(f"[{path}] git이 없어 상태를 확인할 수 없습니다.")
        return 1

    ok = True
    for i, path in enumerate(args.paths):
        if i and not args.short:
            print()
        if not report_one(path, args.short):
            ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
