# port-checker — TCP 포트 열림 확인

소켓 연결을 시도해 TCP 포트가 열려 있는지 확인합니다. 잘 알려진 포트는 서비스명을 함께 표시합니다.

> ⚠️ 본인 소유이거나 점검 권한이 있는 대상에만 사용하세요.

## 사용법

```bash
python3 main.py 127.0.0.1 22,80,443
python3 main.py localhost 8000-8010 --timeout 1
```

작성자: ?
