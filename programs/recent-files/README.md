# 최근 수정 파일 찾기

author: ?

## 설명

최근 N일 안에 수정된 파일을 최신순으로, 상대 시간(예: 3시간 전)과 함께 보여줍니다. 확장자 필터를 지원합니다.

표준 라이브러리만 사용하며 Python 3.8 이상에서 동작합니다. 자세한 옵션은 `python3 main.py --help`를 참고하세요.

## 사용법 예시

```bash
python3 main.py ~/Documents --days 3
python3 main.py . --days 0 -n 50 --ext py txt
python3 main.py . --ext jpg png --min-size 1000000
```
