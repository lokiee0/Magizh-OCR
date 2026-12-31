import argparse
from importlib.metadata import version
import json
from pathlib import Path
import platform
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

def main():
    p = argparse.ArgumentParser(description="Run the Magizh CPU OCR smoke test against an image directory.")
    p.add_argument("images", type=Path)
    p.add_argument("--out", type=Path, required=True, help="New directory for OCR results")
    p.add_argument("--threads", type=int, default=4)
    a = p.parse_args()
    if not a.images.is_dir():
        p.error(f"Image directory does not exist: {a.images}")
    files = sorted(x for x in a.images.iterdir() if x.is_file() and x.suffix.lower() in {".png", ".jpg", ".jpeg"})
    if not files or len({x.stem for x in files}) != len(files) or a.threads < 1:
        p.error("Supply supported images with unique filename stems and a positive thread count")
    if a.out.exists():
        p.error(f"Output already exists: {a.out}")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    from paddleocr import PaddleOCR
    config = dict(lang="ta", ocr_version="PP-OCRv5", device="cpu",
                  text_detection_model_name="PP-OCRv5_mobile_det",
                  text_recognition_model_name="ta_PP-OCRv5_mobile_rec",
                  use_doc_orientation_classify=False, use_doc_unwarping=False,
                  use_textline_orientation=False, enable_mkldnn=False, cpu_threads=a.threads)
    start = perf_counter()
    engine = PaddleOCR(**config)
    setup_seconds = perf_counter()-start
    start = perf_counter()
    list(engine.predict(str(files[0])))
    warmup_seconds = perf_counter()-start
    with TemporaryDirectory(dir=a.out.parent) as temp:
        output = Path(temp)
        timings = []
        with (output / "predictions.jsonl").open("w", encoding="utf-8") as dest:
            for image in files:
                start = perf_counter()
                results = list(engine.predict(str(image)))
                elapsed = perf_counter()-start
                if len(results) != 1:
                    raise ValueError(f"{image.name}: expected exactly one result, got {len(results)}")
                result = results[0]
                text = result["rec_texts"]
                if len(text) != len(result["rec_scores"]) or len(text) != len(result["rec_polys"]):
                    raise ValueError(f"{image.name}: text, confidence, and box counts differ")
                timings.append({"id":image.stem,"seconds":elapsed})
                print(json.dumps({"id":image.stem,"prediction":"\n".join(text),
                                  "confidence":[float(x) for x in result["rec_scores"]],
                                  "boxes":[x.tolist() for x in result["rec_polys"]]},
                                 ensure_ascii=False), file=dest)
        meta = dict(config=config, platform=platform.platform(), arch=platform.machine(),
                    python=platform.python_version(),
                    packages={x:version(x) for x in ("paddleocr","paddlepaddle","paddlex","regex")},
                    setup_seconds=setup_seconds, warmup_seconds=warmup_seconds, pages=timings,
                    median_warm_inference_seconds=median(x["seconds"] for x in timings))
        (output / "run.json").write_text(json.dumps(meta, indent=2)+"\n", encoding="utf-8")
        output.rename(a.out)

if __name__ == "__main__":
    main()
