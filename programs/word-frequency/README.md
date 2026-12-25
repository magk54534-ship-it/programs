# 12. 단어 빈도 분석기 (word-frequency)

파일 또는 직접 입력한 텍스트에서 한글·영문 단어의 등장 횟수를 세어 상위 N개를 비율과 막대 그래프로 보여줍니다.

- 작성자: ?
- 요구 사항: Python 3.8+ (표준 라이브러리만 사용)

## 사용법

```bash
python main.py article.txt --top 20
python main.py --text "사과 바나나 사과 포도 사과" --top 3
python main.py article.txt --min-length 2 --case-sensitive
```

## 옵션 / 참고

- `-n/--top` 상위 개수(기본 10), `-m/--min-length` 최소 단어 길이
- 파일 생략 시 표준 입력, `-t/--text`로 직접 입력 가능

자세한 도움말은 `python main.py --help` 를 참고하세요.
