# 파일 분할/합치기

author: ?

## 설명

큰 파일을 조각(.part001...)으로 나누고 매니페스트(JSON)에 SHA-256을 기록합니다. 합칠 때 무결성을 검증합니다.

표준 라이브러리만 사용하며 Python 3.8 이상에서 동작합니다. 자세한 옵션은 `python3 main.py --help`를 참고하세요.

## 사용법 예시

```bash
python3 main.py split movie.mp4 --size 100MB
python3 main.py merge movie.mp4.manifest.json
python3 main.py merge movie.mp4.manifest.json -o restored.mp4 --force
```
