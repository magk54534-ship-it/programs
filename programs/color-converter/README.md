# 18. 색상 변환기 (color-converter)

HEX / RGB / HSL / HSV 표기를 자동 감지해 네 가지 형식으로 모두 변환해 보여줍니다.

- 작성자: ?
- 요구 사항: Python 3.8+ (표준 라이브러리만 사용)

## 사용법

```bash
python main.py '#FF5733'
python main.py '#F53'                  # 축약 HEX
python main.py 'rgb(255, 87, 51)'
python main.py 'hsl(11, 100%, 60%)'
python main.py 'hsv(11, 80%, 100%)'
```

## 옵션 / 참고

- 지원 입력: `#RRGGBB`, `#RGB`, `rgb(r,g,b)`, `hsl(h,s%,l%)`, `hsv(h,s%,v%)`
- 셸에서 `#`가 주석으로 처리되지 않도록 따옴표로 감싸세요.

자세한 도움말은 `python main.py --help` 를 참고하세요.
