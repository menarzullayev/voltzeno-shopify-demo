"""Remove the studio background from the product photos (BiRefNet lite, MIT, run locally).

Originals in images/ are never changed; results go to images/cutout/ under the same names.
"""
import pathlib, sys, time

import numpy as np
import onnxruntime as ort
from PIL import Image

import import_products as ip

MODEL = "E:/ai/models/birefnet-lite/model_fp16.onnx"
OUT = ip.IMAGES / "cutout"
MEAN, STD = np.array([0.485, 0.456, 0.406]), np.array([0.229, 0.224, 0.225])

def sources():
    files = [f for handle in ip.catalog.BY_HANDLE for f in ip.image_files(handle)]
    return files

def cut(session, path):
    image = Image.open(path).convert("RGB")
    small = (np.asarray(image.resize((1024, 1024), Image.LANCZOS), np.float32) / 255 - MEAN) / STD
    name, kind = session.get_inputs()[0].name, session.get_inputs()[0].type
    tensor = small.transpose(2, 0, 1)[None].astype(np.float16 if "float16" in kind else np.float32)
    logits = session.run(None, {name: tensor})[-1][0, 0].astype(np.float32)
    alpha = 1 / (1 + np.exp(-logits))
    mask = Image.fromarray((alpha * 255).astype(np.uint8)).resize(image.size, Image.LANCZOS)
    out = image.convert("RGBA")
    out.putalpha(mask)
    return out, float((alpha > 0.5).mean())

def main(only):
    OUT.mkdir(exist_ok=True)
    options = ort.SessionOptions()
    options.log_severity_level = 3
    session = ort.InferenceSession(MODEL, options, providers=["CPUExecutionProvider"])
    files = [f for f in sources() if not only or any(o in f.name for o in only)]
    start, odd = time.monotonic(), []
    for n, path in enumerate(files, 1):
        result, covered = cut(session, path)
        result.save(OUT / path.name, optimize=True)
        # A product shot should cover a modest part of the frame; anything else needs a look.
        if not 0.05 < covered < 0.75:
            odd.append((path.name, round(covered, 2)))
        spent = time.monotonic() - start
        print(f"Progress: {n}/{len(files)} {path.name} covered {covered:.0%}; elapsed {spent:.0f}s, ETA {spent / n * (len(files) - n):.0f}s", flush=True)
    print("DONE", len(files), "files; to check by eye:", odd or "none")

if __name__ == "__main__":
    main(sys.argv[1:])
