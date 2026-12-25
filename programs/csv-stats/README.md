# 17. CSV 요약 통계 (csv-stats)

CSV의 행/열 수, 열별 결측·고유값 개수, 숫자 열의 합·평균·중앙값·최소·최대·표준편차를 보여줍니다.

- 작성자: ?
- 요구 사항: Python 3.8+ (표준 라이브러리만 사용)

## 사용법

```bash
python main.py sales.csv
python main.py data.tsv --delimiter '\t'   # 탭 구분
python main.py excel.csv --encoding cp949  # 엑셀 한글 파일
python main.py raw.csv --no-header         # 헤더 없는 파일
```

## 옵션 / 참고

- `-d/--delimiter` 구분자, `--encoding` 인코딩(기본 utf-8-sig)
- 숫자/문자 혼합 열은 구분해서 표시합니다.

자세한 도움말은 `python main.py --help` 를 참고하세요.
