# 14. 해시 도구 (hash-tool)

파일 또는 텍스트의 md5/sha1/sha256/sha512 해시를 계산하고, 기대값과 비교하는 검증 모드를 지원합니다. 큰 파일도 청크 단위로 읽습니다.

- 작성자: ?
- 요구 사항: Python 3.8+ (표준 라이브러리만 사용)

## 사용법

```bash
python main.py file.zip                        # sha256 (기본)
python main.py --algo md5 a.txt b.txt          # 여러 파일
python main.py --text "hello"                  # 텍스트 해시
python main.py file.zip --verify <해시값>       # 검증 (일치 시 종료코드 0)
```

## 옵션 / 참고

- `-a/--algo` 알고리즘 선택, `-t/--text` 텍스트 입력
- `-v/--verify` 검증 모드: 불일치 시 종료코드 1

자세한 도움말은 `python main.py --help` 를 참고하세요.
