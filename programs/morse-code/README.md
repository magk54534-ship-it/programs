# morse-code — 모스부호 변환

작성자: ?

영문·숫자·일부 문장부호와 모스부호를 서로 변환합니다.
**한글은 자모 단위 표준이 따로 있어 지원하지 않습니다.** 글자는 공백, 단어는 `/`로 구분합니다.

## 사용법

```bash
python3 main.py encode "SOS 123"
python3 main.py decode "... --- ... / .---- ..--- ...--"
python3 main.py --help
```

## 옵션

- `mode`: `encode`(텍스트→모스부호) 또는 `decode`(모스부호→텍스트)
- `내용`: 변환할 텍스트 또는 모스부호
