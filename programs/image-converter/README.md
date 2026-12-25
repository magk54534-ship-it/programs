# image-converter — 이미지 포맷 변환

이미지를 png/jpg/webp/bmp/gif로 변환합니다. 폴더 일괄 변환을 지원하고, 투명 배경을 jpg로 바꿀 때는 배경색을 채웁니다. Pillow가 필요합니다 (`pip install Pillow`).

## 사용법

```bash
python3 main.py photo.png -f jpg --quality 85
python3 main.py ./images -f webp --out-dir ./webp-out
python3 main.py logo.png -f jpg --background "#000000"
```

작성자: ?
