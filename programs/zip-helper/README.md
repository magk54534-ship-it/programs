# ZIP 압축/해제/목록

author: ?

## 설명

ZIP 압축·해제·내용 목록을 제공합니다. 해제 시 ../ 같은 경로 탈출(zip-slip)을 차단합니다.

표준 라이브러리만 사용하며 Python 3.8 이상에서 동작합니다. 자세한 옵션은 `python3 main.py --help`를 참고하세요.

## 사용법 예시

```bash
python3 main.py zip backup.zip ./docs photo.jpg
python3 main.py list backup.zip
python3 main.py unzip backup.zip -d ./restored
```
