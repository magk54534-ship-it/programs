# uuid-generator — UUID 생성

작성자: ?

UUID v4(무작위)/v1(시간·MAC 기반)을 생성하거나 기존 UUID를 검증합니다.
v1은 생성 시간과 MAC 주소 정보를 포함할 수 있으니 주의하세요.

## 사용법

```bash
python3 main.py                        # v4 1개
python3 main.py --count 3 --uppercase
python3 main.py --version 1 --no-hyphens
python3 main.py --validate 550e8400-e29b-41d4-a716-446655440000
python3 main.py --help
```

## 옵션

- `--version 1|4`: UUID 버전 (기본 4)
- `-n, --count 개수`: 생성 개수 1~10000 (기본 1)
- `--uppercase`: 대문자 출력
- `--no-hyphens`: 하이픈 없는 32자리 출력
- `--validate UUID`: 형식·버전 검증 모드
