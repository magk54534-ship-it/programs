# 빈 폴더 찾기/삭제

author: ?

## 설명

중첩된 빈 폴더까지 찾아 목록을 보여줍니다. --apply 없이는 삭제하지 않으며 루트 폴더는 지우지 않습니다.

표준 라이브러리만 사용하며 Python 3.8 이상에서 동작합니다. 자세한 옵션은 `python3 main.py --help`를 참고하세요.

## 사용법 예시

```bash
python3 main.py ~/Documents
python3 main.py . --apply
python3 main.py . --ignore-hidden --apply
```
