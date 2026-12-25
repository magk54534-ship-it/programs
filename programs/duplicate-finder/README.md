# 파일 중복 찾기

author: ?

## 설명

같은 크기의 파일을 먼저 묶고 해시(SHA-256 등)로 비교해 중복 그룹과 절약 가능한 용량을 리포트합니다. 파일은 삭제하지 않습니다.

표준 라이브러리만 사용하며 Python 3.8 이상에서 동작합니다. 자세한 옵션은 `python3 main.py --help`를 참고하세요.

## 사용법 예시

```bash
python3 main.py ~/Documents
python3 main.py . --min-size 1048576 --algo md5
python3 main.py . --json > report.json
```
