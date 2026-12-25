# image-resizer — 이미지 리사이즈

비율을 유지하며 이미지 크기를 조절합니다. 폴더를 주면 안의 이미지를 일괄 처리합니다. Pillow가 필요합니다 (`pip install Pillow`).

## 사용법

```bash
python3 main.py photo.jpg --width 800                 # 너비 800px, 비율 유지
python3 main.py photo.jpg --scale 0.5 -o small.jpg    # 절반 크기
python3 main.py ./images --width 1024 --height 1024 --out-dir ./out --quality 85
python3 main.py photo.jpg --width 400 --height 400 --no-keep-ratio  # 비율 무시
```

기본 출력은 `이름_resized.확장자`이며, 기존 파일은 `--overwrite` 없이는 덮어쓰지 않습니다.

작성자: ?
