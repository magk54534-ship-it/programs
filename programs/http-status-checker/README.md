# http-status-checker — URL 상태 확인

`urllib`로 URL의 HTTP 상태 코드, 응답 시간, 콘텐츠 타입/크기를 확인합니다. 여러 URL을 한 번에 검사할 수 있습니다.

## 사용법

```bash
python3 main.py https://example.com
python3 main.py example.com https://www.python.org --timeout 5
python3 main.py http://example.com --no-follow   # 리다이렉트 3xx와 Location 확인
python3 main.py https://example.com --method HEAD
```

작성자: ?
