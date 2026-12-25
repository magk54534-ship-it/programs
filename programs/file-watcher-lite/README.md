# 폴더 변경 감시

author: ?

## 설명

폴링 방식으로 폴더를 감시해 파일 추가/삭제/수정을 시간과 함께 로그로 남깁니다.

표준 라이브러리만 사용하며 Python 3.8 이상에서 동작합니다. 자세한 옵션은 `python3 main.py --help`를 참고하세요.

## 사용법 예시

```bash
python3 main.py ./watch --interval 1
python3 main.py . --duration 60 --log-file watch.log
```
