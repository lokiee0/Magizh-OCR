import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from magizh.ocr import main


class OcrTests(unittest.TestCase):
    def test_missing_image_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            images = Path(temp) / "missing"
            output = Path(temp) / "results"
            with patch.object(sys, "argv", ["ocr", str(images), "--out", str(output)]), \
                 patch("sys.stderr") as stderr:
                with self.assertRaises(SystemExit) as error:
                    main()
            self.assertEqual(error.exception.code, 2)
            self.assertIn("Image directory does not exist", "".join(call.args[0] for call in stderr.write.call_args_list))
            self.assertFalse(output.exists())

    def test_failed_prediction_leaves_no_output(self):
        class FakeOCR:
            def __init__(self, **config):
                self.calls = 0

            def predict(self, image):
                self.calls += 1
                if self.calls == 2:
                    raise RuntimeError("prediction failed")
                return [{}]

        with tempfile.TemporaryDirectory() as temp:
            images = Path(temp) / "images"
            images.mkdir()
            (images / "page.png").touch()
            output = Path(temp) / "results"
            with patch.dict(sys.modules, {"paddleocr": types.SimpleNamespace(PaddleOCR=FakeOCR)}), \
                 patch.object(sys, "argv", ["ocr", str(images), "--out", str(output)]):
                with self.assertRaisesRegex(RuntimeError, "prediction failed"):
                    main()
            self.assertFalse(output.exists())

    def test_prediction_and_metadata(self):
        class Box:
            def tolist(self):
                return [[0, 0], [1, 0], [1, 1], [0, 1]]

        class FakeOCR:
            def __init__(self, **config):
                self.config = config

            def predict(self, image):
                return [{"rec_texts": ["தமிழ்"], "rec_scores": [0.9], "rec_polys": [Box()]}]

        with tempfile.TemporaryDirectory() as temp:
            images = Path(temp) / "images"
            images.mkdir()
            (images / "page.png").touch()
            output = Path(temp) / "results"
            with patch.dict(sys.modules, {"paddleocr": types.SimpleNamespace(PaddleOCR=FakeOCR)}), \
                 patch("magizh.ocr.version", return_value="test"), \
                 patch.object(sys, "argv", ["ocr", str(images), "--out", str(output)]):
                main()
            row = json.loads((output / "predictions.jsonl").read_text())
            meta = json.loads((output / "run.json").read_text())
            self.assertEqual(row, {"id": "page", "prediction": "தமிழ்", "confidence": [0.9],
                                   "boxes": [[[0, 0], [1, 0], [1, 1], [0, 1]]]})
            self.assertEqual(meta["config"]["lang"], "ta")
            self.assertEqual(meta["pages"][0]["id"], "page")

    def test_mismatched_prediction_fields_leave_no_output(self):
        class FakeOCR:
            def __init__(self, **config):
                pass

            def predict(self, image):
                return [{"rec_texts": ["தமிழ்"], "rec_scores": [], "rec_polys": []}]

        with tempfile.TemporaryDirectory() as temp:
            images = Path(temp) / "images"
            images.mkdir()
            (images / "page.png").touch()
            output = Path(temp) / "results"
            with patch.dict(sys.modules, {"paddleocr": types.SimpleNamespace(PaddleOCR=FakeOCR)}), \
                 patch.object(sys, "argv", ["ocr", str(images), "--out", str(output)]):
                with self.assertRaisesRegex(ValueError, "text, confidence, and box counts differ"):
                    main()
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
