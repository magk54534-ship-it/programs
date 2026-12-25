#!/usr/bin/env python3
"""비밀번호 강도 검사 - 길이, 문자 종류, 반복·연속 패턴, 흔한 비밀번호 여부를 분석합니다.

입력한 비밀번호는 화면에 다시 표시하지 않고, 파일에도 저장하지 않습니다.
"""
import argparse
import getpass
import json
import math
import re
import sys

__author__ = "?"

# 자주 쓰이는 흔한 비밀번호 목록 (소문자 기준). 일부만 담았으며,
# 목록에 없다고 해서 반드시 안전한 것은 아닙니다.
COMMON_PASSWORDS = {
    "123456", "123456789", "12345678", "12345", "1234567", "1234567890",
    "111111", "123123", "1234", "654321", "7777777", "555555", "000000",
    "987654321", "112233", "121212", "123321", "159753", "102030",
    "password", "password1", "password123", "passw0rd", "p@ssw0rd",
    "qwerty", "qwerty123", "qwertyuiop", "1q2w3e4r", "1q2w3e", "qazwsx",
    "abc123", "abcd1234", "iloveyou", "monkey", "dragon", "football",
    "baseball", "sunshine", "master", "shadow", "superman", "batman",
    "letmein", "welcome", "admin", "admin123", "login", "princess",
    "solo", "starwars", "freedom", "whatever", "trustno1", "computer",
    "internet", "samsung", "korea", "seoul", "kimchi", "love123",
    "hello123", "test1234", "abcd", "aaaaaa", "asdfgh", "zxcvbn",
    "1qaz2wsx", "q1w2e3r4", "pass123", "secret", "secret123", "god123",
    "angel", "flower", "happy123", "summer", "winter", "spring", "autumn",
}

KEYBOARD_ROWS = ("qwertyuiop", "asdfghjkl", "zxcvbnm", "1234567890")


class KoreanArgumentParser(argparse.ArgumentParser):
    """인자 오류 시 한국어 메시지와 종료 코드 1을 사용합니다."""

    def error(self, message: str) -> None:
        self.print_usage(sys.stderr)
        print(f"오류: 인자가 올바르지 않습니다: {message}", file=sys.stderr)
        print("도움말을 보려면 --help 옵션을 사용하세요.", file=sys.stderr)
        raise SystemExit(1)


def char_classes(password: str) -> dict[str, int]:
    """문자 종류별 개수를 셉니다."""
    classes = {"소문자": 0, "대문자": 0, "숫자": 0, "특수문자": 0, "공백": 0, "기타 문자": 0}
    for ch in password:
        if "a" <= ch <= "z":
            classes["소문자"] += 1
        elif "A" <= ch <= "Z":
            classes["대문자"] += 1
        elif "0" <= ch <= "9":
            classes["숫자"] += 1
        elif ch.isspace():
            classes["공백"] += 1
        elif ch.isascii():
            classes["특수문자"] += 1
        else:
            classes["기타 문자"] += 1
    return classes


def pool_size(classes: dict[str, int]) -> int:
    """사용된 문자 종류로 추측 후보 문자 수를 추정합니다."""
    sizes = {"소문자": 26, "대문자": 26, "숫자": 10, "특수문자": 33, "공백": 1, "기타 문자": 50}
    return sum(sizes[name] for name, count in classes.items() if count > 0)


def normalize_leet(text: str) -> str:
    """p@ssw0rd 같은 치환을 원래 글자로 되돌려 흔한 비밀번호와 대조합니다."""
    table = str.maketrans({"@": "a", "0": "o", "1": "l", "3": "e", "4": "a", "5": "s", "7": "t", "$": "s", "!": "i"})
    return text.lower().translate(table)


def find_patterns(password: str) -> list[str]:
    """반복·연속 패턴을 찾아 설명 목록으로 반환합니다."""
    found: list[str] = []
    lower = password.lower()

    if re.search(r"(.)\1{2,}", password):
        found.append("같은 문자가 3번 이상 반복됩니다.")
    # 두 글자 이상 덩어리가 그대로 반복되는 경우 (예: abcabc)
    for size in range(2, len(password) // 2 + 1):
        chunk = password[:size]
        if chunk * (len(password) // size) == password[: size * (len(password) // size)] and len(password) >= size * 2:
            found.append("같은 문자열 덩어리가 반복됩니다.")
            break
    # 연속된 숫자/알파벳 (abc, 123, cba, 321 등)
    seq_len = 1
    max_seq = 1
    direction = 0
    for prev, cur in zip(lower, lower[1:]):
        diff = ord(cur) - ord(prev)
        if diff in (1, -1) and prev.isalnum() and cur.isalnum():
            if diff == direction:
                seq_len += 1
            else:
                seq_len = 2
                direction = diff
            max_seq = max(max_seq, seq_len)
        else:
            seq_len = 1
            direction = 0
    if max_seq >= 3:
        found.append(f"연속된 문자/숫자 패턴이 있습니다. (최대 {max_seq}자 연속)")
    # 키보드 배열 순서 (qwerty, asdf 등)
    keyboard_found = False
    for row in KEYBOARD_ROWS:
        for length in range(min(len(lower), len(row)), 3, -1):
            if any(lower[i : i + length] in row or lower[i : i + length] in row[::-1]
                   for i in range(len(lower) - length + 1)):
                keyboard_found = True
                break
        if keyboard_found:
            break
    if keyboard_found:
        found.append("키보드 배열 순서대로 친 패턴이 있습니다. (예: qwerty)")
    if re.search(r"(19|20)\d{2}", password):
        found.append("연도로 보이는 숫자가 들어 있습니다. 생년 등 개인정보라면 피하세요.")
    return found


def format_guesses(guesses: float) -> str:
    """예상 추측 횟수를 읽기 쉽게 표시합니다."""
    if guesses < 1000:
        return f"약 {guesses:.0f}번"
    if guesses >= 10**20:
        return f"약 10^{math.log10(guesses):.0f} 번"
    units = [(10**16, "경"), (10**12, "조"), (10**8, "억"), (10**4, "만")]
    for value, name in units:
        if guesses >= value:
            return f"약 {guesses / value:.1f}{name} 번 (10^{math.log10(guesses):.0f} 수준)"
    return f"약 {guesses:,.0f}번"


def analyze(password: str) -> dict:
    """비밀번호를 분석해 결과 dict를 반환합니다. 비밀번호 자체는 담지 않습니다."""
    classes = char_classes(password)
    used = [name for name, count in classes.items() if count > 0]
    pool = pool_size(classes)
    patterns = find_patterns(password)

    lower = password.lower()
    leet = normalize_leet(password)
    is_common = lower in COMMON_PASSWORDS or leet in COMMON_PASSWORDS
    contains_common = (not is_common) and any(
        word in lower or word in leet for word in COMMON_PASSWORDS if len(word) >= 5
    )

    # 기본 엔트로피: 길이 × log2(후보 문자 수)
    entropy = len(password) * math.log2(pool) if pool > 1 else 0.0
    # 패턴이 있으면 공격자가 훨씬 빨리 찾으므로 엔트로피를 깎습니다.
    penalty = 0.0
    penalty += 12.0 * len(patterns)
    if contains_common:
        penalty += 25.0
    effective = max(entropy - penalty, 1.0)
    guesses = 2.0 ** effective
    if is_common:
        # 흔한 비밀번호는 사전 공격으로 거의 바로 뚫립니다.
        guesses = min(guesses, 10_000.0)
        effective = math.log2(guesses)

    if guesses < 10**6:
        grade = "매우 약함"
    elif guesses < 10**10:
        grade = "약함"
    elif guesses < 10**14:
        grade = "보통"
    elif guesses < 10**18:
        grade = "강함"
    else:
        grade = "매우 강함"

    tips: list[str] = []
    if is_common:
        tips.append("흔한 비밀번호 목록에 있는 비밀번호입니다. 완전히 다른 것으로 바꾸세요.")
    elif contains_common:
        tips.append("흔한 단어나 패턴이 포함되어 있습니다. 그 부분을 다른 표현으로 바꾸세요.")
    if len(password) < 12:
        tips.append("길이를 12자 이상으로 늘리세요. 길이가 강도에 가장 큰 영향을 줍니다.")
    if len(used) < 3:
        tips.append("대문자·소문자·숫자·특수문자를 섞어 문자 종류를 3가지 이상 사용하세요.")
    if patterns:
        tips.append("반복·연속·키보드 패턴을 없애고 무작위에 가깝게 만드세요.")
    if grade in ("강함", "매우 강함") and not tips:
        tips.append("좋은 비밀번호입니다. 다른 사이트와 같은 비밀번호를 재사용하지 마세요.")
    tips.append("사이트마다 다른 비밀번호를 쓰고, 가능하면 2단계 인증을 켜세요.")

    return {
        "길이": len(password),
        "문자 종류": {name: count for name, count in classes.items() if count > 0},
        "패턴": patterns,
        "흔한 비밀번호 여부": is_common,
        "흔한 패턴 포함 여부": contains_common,
        "엔트로피 비트(추정)": round(effective, 1),
        "예상 추측 횟수": format_guesses(guesses),
        "등급": grade,
        "개선 팁": tips,
    }


def main(argv: list[str] | None = None) -> int:
    parser = KoreanArgumentParser(
        description="비밀번호 강도 검사: 길이, 문자 종류, 반복·연속 패턴, 흔한 비밀번호 여부를 분석해 등급과 개선 팁을 보여줍니다. 입력한 비밀번호는 저장하지 않습니다."
    )
    parser.add_argument(
        "password",
        nargs="?",
        default=None,
        help="검사할 비밀번호 (생략하면 화면에 보이지 않게 입력받음, 권장)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="결과를 JSON 형식으로 출력 (비밀번호 자체는 포함되지 않음)",
    )
    args = parser.parse_args(argv)

    password = args.password
    if password is None:
        try:
            password = getpass.getpass("검사할 비밀번호를 입력하세요 (화면에 표시되지 않습니다): ")
        except (EOFError, KeyboardInterrupt):
            print("\n오류: 입력이 취소되었습니다.", file=sys.stderr)
            return 1
    if not password:
        print("오류: 비밀번호가 비어 있습니다.", file=sys.stderr)
        return 1

    result = analyze(password)
    # 분석이 끝나면 참조를 지웁니다. (파일에 저장한 적은 없습니다.)
    del password

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    print("\n[비밀번호 강도 검사 결과]")
    print(f"  길이: {result['길이']}자")
    kinds = ", ".join(f"{name} {count}자" for name, count in result["문자 종류"].items())
    print(f"  문자 종류: {kinds}")
    print(f"  흔한 비밀번호 목록 대조: {'일치함 (위험)' if result['흔한 비밀번호 여부'] else '일치 없음'}")
    if result["패턴"]:
        print("  발견된 패턴:")
        for pattern in result["패턴"]:
            print(f"    - {pattern}")
    else:
        print("  발견된 패턴: 없음")
    print(f"  추정 엔트로피: 약 {result['엔트로피 비트(추정)']}비트")
    print(f"  예상 추측 횟수: {result['예상 추측 횟수']}")
    print(f"  등급: {result['등급']}")
    print("\n[개선 팁]")
    for tip in result["개선 팁"]:
        print(f"  - {tip}")
    if args.password is not None:
        print("\n주의: 명령줄 인자로 넘긴 비밀번호는 셸 기록에 남을 수 있습니다. 다음에는 인자 없이 실행해 숨김 입력을 사용하세요.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n중단되었습니다.", file=sys.stderr)
        sys.exit(1)
