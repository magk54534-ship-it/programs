#!/usr/bin/env python3
""".env 파일 검사: 중복 키, 빈 값, 따옴표 불일치, 예시 파일과의 차이를 보고합니다.

값 자체는 어떤 경우에도 출력하지 않고 키 이름과 줄 번호만 보여 줍니다.
"""
__author__ = "?"

import argparse
import re
import sys
from pathlib import Path

KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
EXAMPLE_NAMES = (".env.example", ".env.sample", ".env.template")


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


def check_quotes(value: str) -> bool:
    """따옴표가 짝을 이루면 True. 값 내용은 반환하지 않습니다."""
    if not value:
        return True
    first, last = value[0], value[-1]
    if first in ("'", '"'):
        if len(value) < 2 or last != first:
            return False
        # 닫는 따옴표가 이스케이프된 경우(예: "abc\")는 불일치로 봅니다.
        if len(value) >= 2 and value[-2] == "\\" and first == '"':
            # 백슬래시가 짝수 개면 이스케이프가 아닙니다.
            backslashes = len(value[:-1]) - len(value[:-1].rstrip("\\"))
            if backslashes % 2 == 1:
                return False
        return True
    if last in ("'", '"'):
        # 시작 따옴표 없이 끝에만 따옴표가 있는 경우
        return False
    return True


def is_empty_value(value: str) -> bool:
    if not value:
        return True
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1].strip() == ""
    return False


def parse_env(path: Path):
    """(키 -> [줄 번호...], 문제 목록)을 반환합니다. 값은 저장하지 않습니다."""
    keys: dict[str, list[int]] = {}
    problems: list[str] = []
    text = path.read_text(encoding="utf-8-sig", errors="strict")
    for lineno, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export "):].lstrip()
        if "=" not in line:
            # 줄 내용을 출력하면 비밀 값이 새어 나갈 수 있어 줄 번호만 알립니다.
            problems.append(f"{lineno}줄: '='가 없는 형식 오류입니다. (내용은 표시하지 않음)")
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip()
        if not key:
            problems.append(f"{lineno}줄: 키 이름이 비어 있습니다.")
            continue
        if not KEY_RE.match(key):
            problems.append(
                f"{lineno}줄: 키 이름 '{key}'이(가) 올바르지 않습니다. "
                "(영문자·숫자·밑줄만, 숫자로 시작 불가)"
            )
            continue
        keys.setdefault(key, []).append(lineno)
        if not check_quotes(value):
            problems.append(f"{lineno}줄: 키 '{key}'의 따옴표가 짝을 이루지 않습니다.")
        elif is_empty_value(value):
            problems.append(f"{lineno}줄: 키 '{key}'의 값이 비어 있습니다.")
    for key, lines in keys.items():
        if len(lines) > 1:
            joined = ", ".join(f"{n}줄" for n in lines)
            problems.append(f"키 '{key}'이(가) 중복됩니다. ({joined})")
    return keys, problems


def find_example(env_path: Path) -> Path | None:
    for name in EXAMPLE_NAMES:
        candidate = env_path.parent / name
        if candidate.is_file() and candidate.resolve() != env_path.resolve():
            return candidate
    return None


def main(argv=None) -> int:
    p = KoreanArgumentParser(
        prog="env-checker",
        description=".env 파일의 중복 키, 빈 값, 따옴표 불일치를 검사하고 "
                    "예시 파일(.env.example)과 비교합니다. 값은 절대 출력하지 않습니다.",
        epilog="작성자: ?  |  예시: main.py .env --example .env.example",
    )
    p.add_argument("file", nargs="?", type=Path, default=Path(".env"),
                   help="검사할 .env 파일 경로 (기본: .env)")
    p.add_argument("--example", type=Path, default=None,
                   help="비교할 예시 파일 경로 (생략하면 같은 폴더의 .env.example 등을 자동 탐색)")
    p.add_argument("--no-example", action="store_true",
                   help="예시 파일 자동 탐색과 비교를 하지 않음")
    args = p.parse_args(argv)

    if args.no_example and args.example:
        print("오류: --example과 --no-example은 함께 쓸 수 없습니다.", file=sys.stderr)
        return 1
    if not args.file.is_file():
        print(f"오류: 파일을 찾을 수 없습니다: {args.file}", file=sys.stderr)
        return 1

    example = args.example
    if example is None and not args.no_example:
        example = find_example(args.file)
    if example is not None and not example.is_file():
        print(f"오류: 예시 파일을 찾을 수 없습니다: {example}", file=sys.stderr)
        return 1

    try:
        keys, problems = parse_env(args.file)
    except UnicodeDecodeError:
        print(f"오류: 파일이 UTF-8 텍스트가 아닙니다: {args.file}", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"오류: 파일을 읽을 수 없습니다: {args.file} ({e.strerror or e})", file=sys.stderr)
        return 1

    missing: list[str] = []
    extra: list[str] = []
    if example is not None:
        try:
            example_keys, _ = parse_env(example)
        except (UnicodeDecodeError, OSError) as e:
            print(f"오류: 예시 파일을 읽을 수 없습니다: {example} ({e})", file=sys.stderr)
            return 1
        missing = sorted(set(example_keys) - set(keys))
        extra = sorted(set(keys) - set(example_keys))

    print(f"검사 파일: {args.file} (키 {len(keys)}개)")
    if example is not None:
        print(f"예시 파일: {example}")
    print()

    issue_count = len(problems) + len(missing) + len(extra)
    if problems:
        print(f"[문제 {len(problems)}건]")
        for problem in problems:
            print(f"  - {problem}")
    if missing:
        print(f"[예시 파일에 있지만 빠진 키 {len(missing)}개]")
        for key in missing:
            print(f"  - {key}")
    if extra:
        print(f"[예시 파일에 없는 추가 키 {len(extra)}개]")
        for key in extra:
            print(f"  - {key}")

    if issue_count == 0:
        print("문제가 없습니다. .env 파일이 깨끗합니다.")
        return 0
    print()
    print(f"총 {issue_count}건의 문제가 발견됐습니다. (값은 표시하지 않았습니다)")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
