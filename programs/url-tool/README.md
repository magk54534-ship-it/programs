# 20. URL 도구 (url-tool)

URL 퍼센트 인코딩/디코딩과, 스킴·호스트·경로·쿼리 파라미터 분해를 지원합니다.

- 작성자: ?
- 요구 사항: Python 3.8+ (표준 라이브러리만 사용)

## 사용법

```bash
python main.py encode "안녕 세상"          # 퍼센트 인코딩
python main.py decode "%EC%95%88%EB%85%95" # 디코딩
python main.py parse "https://example.com:8080/search?q=파이썬&page=2#top"
```

## 옵션 / 참고

- `encode`(`--safe`로 제외 문자 지정) / `decode` / `parse` 세 명령
- parse는 쿼리 파라미터를 키=값 목록으로 분해해 보여줍니다.

자세한 도움말은 `python main.py --help` 를 참고하세요.
