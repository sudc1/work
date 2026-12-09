#!/usr/bin/env python3
"""업무챙김판(index.html)에 OCR 엔진을 넣는 빌드 스크립트.

assets/ 에 원본을 두고 실행하면 index.html 끝의 OCR 자산 블록을 다시 만든다.
  - <script id="ocrTess">      tesseract.min.js (페이지에 Tesseract 전역을 놓는 로더)
  - <script id="ocrW">         worker.min.js — 언어 목록 버그 1군데 패치, gzip+base64
  - <script id="ocrC">         tesseract-core-simd-lstm.wasm.js (wasm 내장형), gzip+base64
  - <script id="ocrL">         kor.traineddata (tessdata_fast), gzip+base64
"""
import base64, gzip, hashlib, pathlib, sys

root = pathlib.Path(__file__).resolve().parent
assets = root / 'assets'
index = root.parent / 'index.html'

def b64gz_bytes(raw: bytes) -> str:
    return base64.b64encode(gzip.compress(raw, 9)).decode()

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]

worker_src = (assets / 'worker.min.js').read_text(encoding='utf-8')
PATCH_FROM = 't:t.data})).join("+")'
PATCH_TO = 't:t.code})).join("+")'
if worker_src.count(PATCH_FROM) != 1:
    sys.exit('worker.min.js 패치 지점을 찾지 못했습니다(버전 확인 필요)')
worker_src = worker_src.replace(PATCH_FROM, PATCH_TO)

tess = (assets / 'tesseract.min.js').read_text(encoding='utf-8')
meta = {
    'worker': (assets / 'worker.min.js', 'worker.min.js (1군데 패치)'),
    'core': (assets / 'tesseract-core-simd-lstm.wasm.js', 'tesseract.js-core 5.1.1 simd-lstm'),
    'kor': (assets / 'kor.traineddata', 'tessdata_fast kor'),
}

block = """<!-- ─── OCR 자산 (Tesseract.js 5.1.1 · tesseract.js-core 5.1.1 · tessdata_fast kor) · Apache-2.0
     원본: https://github.com/naptha/tesseract.js / https://github.com/tesseract-ocr/tessdata_fast
     worker.min.js 는 언어 데이터를 객체로 넘길 때 쓰는 식 한 곳(t:t.data → t:t.code)만 고쳤습니다.
     전부 gzip+base64 로 넣어 두고 [글자로 인식]을 처음 누를 때 메모리에서 풉니다. 외부 요청 없음.
     worker.min.js sha256:{w} · core sha256:{c} · kor sha256:{k}
     다시 만들려면 ocr-build/build_ocr.py (원본은 ocr-build/assets) -->
<script id="ocrTess">{tess}</script>
<script id="ocrW" type="text/plain">
{worker_b64}
</script>
<script id="ocrC" type="text/plain">
{core_b64}
</script>
<script id="ocrL" type="text/plain">
{kor_b64}
</script>
""".format(
    tess=tess,
    worker_b64=b64gz_bytes(worker_src.encode()),
    core_b64=b64gz_bytes(meta['core'][0].read_bytes()),
    kor_b64=b64gz_bytes(meta['kor'][0].read_bytes()),
    w=sha(meta['worker'][0]), c=sha(meta['core'][0]), k=sha(meta['kor'][0]),
)

html = index.read_text(encoding='utf-8')
start_marker = '<!-- ─── OCR 자산'
if start_marker in html:
    html = html.split(start_marker)[0].rstrip() + '\n\n' + block + '</body>\n</html>\n'
else:
    html = html.replace('</body>\n</html>', block + '</body>\n</html>')
index.write_text(html, encoding='utf-8')
print('index.html', round(index.stat().st_size / 1e6, 2), 'MB')
