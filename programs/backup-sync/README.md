# 폴더 백업 동기화

author: ?

## 설명

원본에서 새 파일과 변경된 파일만 대상 폴더로 복사합니다. 대상의 파일은 삭제하지 않으며 --dry-run으로 미리 볼 수 있습니다.

표준 라이브러리만 사용하며 Python 3.8 이상에서 동작합니다. 자세한 옵션은 `python3 main.py --help`를 참고하세요.

## 사용법 예시

```bash
python3 main.py ~/Documents /mnt/backup/docs --dry-run
python3 main.py ~/Documents /mnt/backup/docs
python3 main.py . ../backup --verify --exclude '*.tmp' __pycache__
```
