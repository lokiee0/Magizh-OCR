import argparse
import json
from collections import Counter
from pathlib import Path
import unicodedata
import regex

def norm(text):
    return " ".join(unicodedata.normalize("NFC", text).split())

def edit(a, b):
    if len(b) > len(a):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(row[-1] + 1, prev[j] + 1, prev[j-1] + (x != y)))
        prev = row
    return prev[-1]

def score(references, predictions):
    if not references or references.keys() != predictions.keys():
        raise ValueError("Nonempty references and predictions must have identical sample IDs")
    total = Counter()
    per_sample = {}
    for sample_id, ref in references.items():
        ref, pred = norm(ref), norm(predictions[sample_id])
        if not ref:
            raise ValueError(f"Blank reference: {sample_id}")
        rg, pg = regex.findall(r"\X", ref), regex.findall(r"\X", pred)
        rw, pw = ref.split(), pred.split()
        row = dict(grapheme_edits=edit(rg, pg), reference_graphemes=len(rg),
                   word_edits=edit(rw, pw), reference_words=len(rw), empty_predictions=int(not pred))
        total.update(row)
        per_sample[sample_id] = summary(row)
    return dict(samples=len(references), overall=summary(total), per_sample=per_sample)

def summary(row):
    return {**row, "cer_pct":100 * row["grapheme_edits"] / row["reference_graphemes"],
            "wer_pct":100 * row["word_edits"] / row["reference_words"]}

def load(path, field):
    rows = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            obj = json.loads(line)
            sample_id, value = obj["id"], obj[field]
            if not isinstance(sample_id, str) or not sample_id.strip() or not isinstance(value, str) or sample_id in rows:
                raise ValueError(f"Invalid or duplicate sample ID: {sample_id!r}")
            rows[sample_id] = value
    return rows

def main():
    p = argparse.ArgumentParser(description="Score OCR with micro-averaged grapheme CER and word WER.")
    p.add_argument("references"); p.add_argument("predictions")
    a = p.parse_args()
    print(json.dumps(score(load(a.references, "reference"), load(a.predictions, "prediction")), indent=2))

if __name__ == "__main__":
    main()
