# 16. JSON 포맷터 (json-formatter)

파일 또는 표준 입력의 JSON을 들여쓰기로 정렬하거나 한 줄로 압축하고, 키 정렬과 유효성 검증을 지원합니다. 한글은 기본적으로 그대로 출력됩니다.

- 작성자: ?
- 요구 사항: Python 3.8+ (표준 라이브러리만 사용)

## 사용법

```bash
python main.py data.json                  # 들여쓰기 2칸으로 정렬
python main.py data.json --sort-keys      # 키 알파벳순 정렬
python main.py data.json --compact        # 한 줄 압축
python main.py data.json --validate       # 유효성 검증만
cat data.json | python main.py -c         # 표준 입력
```

## 옵션 / 참고

- `--indent N` 들여쓰기, `-c/--compact` 압축, `-s/--sort-keys` 키 정렬
- `-v/--validate` 검증만, `-o` 파일 저장, `--ascii` 유니코드 이스케이프
- 잘못된 JSON이면 오류 위치(줄/열)를 알려줍니다.

자세한 도움말은 `python main.py --help` 를 참고하세요.
