# Magizh OCR · மகிழ்

Magizh turns **printed Tamil in an image into text you can copy or search**. Run it from a terminal on your own computer with PaddleOCR Tamil v5. You get the text, where each line appears in the image, and how confident the model was.

**Status: early prototype.** It reads PNG and JPEG images. The basic demo needs no GPU, API key, or training. Real scans, invoices, and handwriting still need testing.

## Try it on a sample

Run these commands from the project folder on Linux (64-bit x86, Python 3.12).

**1. Install Magizh's dependencies**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

**2. Make a sample Tamil image and read it**

```bash
mkdir -p runs
curl -fL 'https://raw.githubusercontent.com/google/fonts/main/ofl/notosanstamil/NotoSansTamil%5Bwdth,wght%5D.ttf' -o runs/NotoSansTamil.ttf
python -m magizh.make_sample runs/NotoSansTamil.ttf runs/demo-input
python -m magizh.ocr runs/demo-input/images --out runs/demo-output
```

The first run downloads the public PaddleOCR models. Images are read from disk, not uploaded. The demo uses [Noto Sans Tamil](https://github.com/google/fonts/tree/main/ofl/notosanstamil); if Pillow reports missing Tamil text shaping support, use a Pillow build with libraqm.

**3. See what it read**

```bash
python - <<'PY'
import json
from pathlib import Path

row = json.loads(Path("runs/demo-output/predictions.jsonl").read_text().splitlines()[0])
print(row["prediction"])
PY
```

The first line should read **தமிழ் மொழி இனிமையானது**. The full output is in `runs/demo-output/predictions.jsonl`; timing and model details are in `runs/demo-output/run.json`. Use fresh input/output directory names when repeating the demo.

## Try your own image

Put one or more `.png`, `.jpg`, or `.jpeg` files in a folder. Give each image a different base name and pick a new output directory.

```bash
python -m magizh.ocr /path/to/images --out runs/my-first-ocr
```

For this preview, stick to synthetic or licensed examples. Do not commit documents, labels, OCR output, or model weights. See the [data boundaries](docs/data-boundary.md).

## What we've measured

The same four-line synthetic page was read without errors on the LOQ's CPU and RTX 3050. Median warm time over five runs was **0.991 s on CPU** and **0.052 s on GPU**. This checks that the pipeline works; it does not establish speed or accuracy on real documents. The quick start above uses CPU.

To score the sample or run the scorer's unit tests:

```bash
python -m magizh.score runs/demo-input/references.jsonl runs/demo-output/predictions.jsonl
python -m unittest discover -s tests -v
```

The scorer reports how many characters (counted as Unicode grapheme clusters) and words differ from the reference. For your own references, use one JSON line per image: `{"id":"image-filename-without-extension","reference":"expected text"}`.

Next: validate licensed historical scans and measure invoices and forms separately. See the [PaddleOCR documentation](https://www.paddleocr.ai/main/en/version3.x/pipeline_usage/OCR.html) for model details. Code license: [Apache 2.0](LICENSE).
