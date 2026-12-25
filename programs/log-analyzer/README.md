# log-analyzer — 로그 분석

로그 파일에서 레벨(TRACE/DEBUG/INFO/WARN/ERROR/CRITICAL)별 개수, 시간대별 분포, 키워드 등장 줄 수, 자주 반복되는 에러 메시지를 집계합니다. `HH:MM` 또는 `HH:MM:SS` 시각 표기를 인식합니다.

## 사용법

```bash
python3 main.py app.log
python3 main.py app.log --keyword timeout --keyword "connection refused" --top 10
```

작성자: ?
