# OCR 자산 다시 넣기

`index.html` 끝에는 캡처 글자인식용 자산이 gzip+base64 로 들어 있습니다.

| script id | 내용 |
|---|---|
| `ocrTess` | tesseract.min.js — 페이지에 `Tesseract` 전역을 놓는 로더 |
| `ocrW` | worker.min.js (언어 목록 식 1군데 패치) |
| `ocrC` | tesseract-core-simd-lstm.wasm.js — wasm 이 base64 로 들어 있는 코어 |
| `ocrL` | kor.traineddata (tessdata_fast) |

## 다시 만들 때

```bash
python3 ocr-build/build_ocr.py     # assets/ 를 읽어 index.html 끝의 자산 블록을 새로 씀
```

- 원본 받는 곳
  - `npm pack tesseract.js@5.1.1` → `dist/tesseract.min.js`, `dist/worker.min.js`
  - `npm pack tesseract.js-core@5.1.1` → `tesseract-core-simd-lstm.wasm.js`
  - `https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/kor.traineddata` → `kor.traineddata`
- 한국어 인식 품질을 올리려면 `kor.traineddata` 를 `tessdata_best` 로 바꿀 수 있지만
  파일이 15MB(압축 후 약 7MB)라 index.html 이 10MB 를 넘습니다. 기본은 fast 입니다.
- 학습데이터를 바꾸면 `ocr-build/assets/kor.traineddata` 만 교체하고 스크립트를 다시 돌리면 됩니다.
