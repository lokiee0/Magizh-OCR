import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw, ImageFont, features

PAGE = (
    "தமிழ் மொழி இனிமையானது",
    "இது ஒரு மாதிரி ஆவணம்",
    "பெயர்: மலர்",
    "மொத்தம்: 1250",
)

def main():
    p = argparse.ArgumentParser(description="Render a synthetic test page with no personal data.")
    p.add_argument("font", type=Path, help="Path to a Tamil TrueType font")
    p.add_argument("output", type=Path, help="New directory for generated fixture")
    a = p.parse_args()
    if not features.check("raqm"):
        p.error("Pillow needs libraqm support to shape Tamil text correctly")
    if a.output.exists():
        p.error(f"Output already exists: {a.output}")
    a.output.parent.mkdir(parents=True, exist_ok=True)
    font = ImageFont.truetype(str(a.font), 48, layout_engine=ImageFont.Layout.RAQM)
    with TemporaryDirectory(dir=a.output.parent) as temp:
        output = Path(temp)
        (output / "images").mkdir()
        img = Image.new("RGB", (1320, 480), "white")
        draw = ImageDraw.Draw(img)
        for index, line in enumerate(PAGE):
            draw.text((70, 40 + index*95), line, font=font, fill="black", language="ta")
        img.save(output / "images" / "ta-synthetic-01.png")
        (output / "references.jsonl").write_text(json.dumps(
            dict(id="ta-synthetic-01", reference="\n".join(PAGE)), ensure_ascii=False)+"\n", encoding="utf-8")
        output.rename(a.output)

if __name__ == "__main__":
    main()
