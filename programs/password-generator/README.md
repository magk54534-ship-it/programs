# 13. 안전한 비밀번호 생성기 (password-generator)

암호학적으로 안전한 `secrets` 모듈로 비밀번호를 생성합니다. 선택한 문자 종류가 최소 1개씩 포함되며, 엔트로피 기반 강도를 표시합니다.

- 작성자: ?
- 요구 사항: Python 3.8+ (표준 라이브러리만 사용)

## 사용법

```bash
python main.py                       # 길이 16, 1개
python main.py --length 20 --count 5
python main.py --no-symbols --no-ambiguous  # 기호·헷갈리는 문자 제외
```

## 옵션 / 참고

- `-l/--length` 길이(기본 16), `-c/--count` 개수
- `--no-symbols/--no-digits/--no-upper/--no-lower` 종류 제외
- 비밀번호는 표준 출력, 강도 정보는 표준 오류로 출력되어 파이프 사용에 편리합니다.

자세한 도움말은 `python main.py --help` 를 참고하세요.
