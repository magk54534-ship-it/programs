# image-info — 이미지 정보 조회

이미지의 포맷, 색상 모드, 픽셀 크기, 프레임 수, 파일 용량, DPI를 보여줍니다. 폴더를 주면 안의 이미지를 일괄 조회합니다. Pillow가 필요합니다 (`pip install Pillow`).

## 사용법

```bash
python3 main.py photo.png
python3 main.py ./images -r          # 폴더 재귀 탐색
python3 main.py a.png b.jpg --json   # JSON 출력
```

작성자: ?
