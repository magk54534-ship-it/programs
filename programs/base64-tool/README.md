# 15. Base64 도구 (base64-tool)

텍스트 또는 파일을 Base64로 인코딩하고, 반대로 디코딩합니다. 바이너리 파일도 처리할 수 있습니다.

- 작성자: ?
- 요구 사항: Python 3.8+ (표준 라이브러리만 사용)

## 사용법

```bash
python main.py -t "안녕하세요"               # 인코딩
python main.py -d -t "7JWI64WV7ZWY7IS47JqU"  # 디코딩
python main.py image.png -o image.b64        # 파일 인코딩
python main.py -d image.b64 -o image.png     # 파일 복원
python main.py -t "긴 텍스트..." --wrap 76    # 76자마다 줄바꿈
```

## 옵션 / 참고

- `-d/--decode` 디코딩 모드, `-o/--output` 파일 저장, `--wrap N` 줄바꿈

자세한 도움말은 `python main.py --help` 를 참고하세요.
