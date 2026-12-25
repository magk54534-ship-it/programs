# CSV 합치기 (csv-merge)

헤더가 같은 CSV 파일 여러 개를 하나로 합칩니다. 헤더가 다르면 어떤 파일이 기준과 다른지 알려주고 중단하므로, 엉뚱한 파일이 섞이는 사고를 막을 수 있습니다. 출력은 엑셀에서 한글이 깨지지 않는 utf-8-sig로 저장됩니다.

- 작성자: ?
- 요구 사항: Python 3.10+ (표준 라이브러리만 사용)

## 사용법

```bash
# 월별 파일을 하나로 합치기
python main.py 1월.csv 2월.csv 3월.csv -o 전체.csv

# 각 행의 출처 파일명을 _source 열로 추가
python main.py a.csv b.csv --add-source -o merged.csv

# 와일드카드로 한 번에 (셸이 파일 목록으로 펼쳐줌)
python main.py data/*.csv -o merged.csv

# 탭 구분 파일(TSV) 합치기
python main.py a.tsv b.tsv --delimiter '\t' -o merged.tsv
```

## 옵션

| 옵션 | 설명 |
|---|---|
| `CSV파일...` | 합칠 파일들 (2개 이상) |
| `-o, --output 출력파일` | 출력 경로 (기본 `merged.csv`) |
| `--add-source` | 맨 앞에 `_source` 출처 열 추가 |
| `--encoding 인코딩` | 입력 인코딩 강제 지정 (기본: utf-8-sig → cp949 자동 시도) |
| `-d, --delimiter 구분자` | 구분자 (기본 쉼표, 탭은 `'\t'`) |

## 주의

- 모든 파일의 헤더(열 이름과 순서)가 첫 파일과 정확히 같아야 합니다. 다르면 해당 파일명을 알려주고 중단하며, 출력 파일은 만들지 않습니다.
- 출력 파일이 입력 파일 중 하나와 같으면 오류로 중단합니다.
- 헤더보다 열이 적은 행은 빈칸으로 채웁니다. 빈 줄은 무시합니다.
- 입력 인코딩은 파일마다 utf-8-sig → cp949 순으로 자동 시도하므로, 인코딩이 섞인 파일들도 합칠 수 있습니다.
- 완료 후 파일별 행 수와 전체 행 수 요약을 보여줍니다.

자세한 도움말은 `python main.py --help`를 참고하세요.
