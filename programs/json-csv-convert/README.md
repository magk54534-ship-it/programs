# JSON ↔ CSV 변환 (json-csv-convert)

JSON 객체 배열과 CSV 표를 서로 변환합니다. 입력 파일 확장자로 방향을 자동 감지합니다(`.json` → CSV, `.csv` → JSON). 중첩 객체는 점 표기(`user.name`)로 평탄화하고, 항목마다 키가 달라도 없는 값은 빈칸으로 채웁니다.

- 작성자: ?
- 요구 사항: Python 3.10+ (표준 라이브러리만 사용)

## 사용법

```bash
# JSON 배열 → CSV (출력: data.csv, 엑셀 한글용 utf-8-sig)
python main.py data.json

# CSV → JSON (출력: data.json)
python main.py data.csv

# 출력 파일 지정
python main.py users.json -o users_table.csv

# 확장자가 다를 때 방향 강제 지정
python main.py export.txt --to csv -o export.csv
```

변환 예시:

```json
[{"name": "홍길동", "user": {"age": 30}}, {"name": "김철수"}]
```

```csv
name,user.age
홍길동,30
김철수,
```

## 옵션

| 옵션 | 설명 |
|---|---|
| `input` | 입력 파일 `.json` 또는 `.csv` (필수) |
| `-o, --output 출력파일` | 출력 경로 (기본: 입력 이름에 반대 확장자) |
| `--to csv\|json` | 방향 강제 지정 (기본: 확장자로 자동 감지) |
| `--encoding 인코딩` | 입력 인코딩 강제 지정 (기본: utf-8-sig → cp949 자동 시도) |

## 주의

- JSON은 객체의 배열이어야 합니다. 객체 하나만 있으면 1행짜리 표로 변환합니다.
- 중첩 객체는 `부모.자식` 점 표기 열로 펼쳐지고, CSV → JSON 변환 시 다시 중첩 객체로 복원됩니다.
- 배열 값은 JSON 문자열(예: `["a","b"]`)로 한 칸에 담깁니다. CSV에서 되돌릴 때는 문자열 그대로 남습니다.
- `null`과 없는 키는 빈칸이 되며, CSV → JSON에서는 빈칸인 키를 생략합니다.
- CSV → JSON 변환 시 숫자·불리언도 문자열로 남습니다(타입 추론 없음). JSON → CSV에서는 `true`/`false`로 표기됩니다.
- 열 순서는 데이터에 처음 등장한 순서대로 정해집니다.

자세한 도움말은 `python main.py --help`를 참고하세요.
