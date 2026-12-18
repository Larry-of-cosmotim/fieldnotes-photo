"""Run one bounded, local-only scene extraction trial."""
import base64, io, json, os, sys, urllib.request
from pathlib import Path
from PIL import Image, ImageOps

BASE = Path(__file__).resolve().parents[1]
FIELDS = {"scene": {"type": "string"}, "review": {"type": "boolean"}}
for key in ("subjects", "background"):
    FIELDS[key] = {"type": "array", "items": {"type": "string"}, "maxItems": 4}

def plan(root, manifest):
    rows = json.loads(manifest.read_text())
    if not isinstance(rows, list) or not 1 <= len(rows) <= 30:
        raise ValueError("Expected 1 to 30 explicit paths")
    paths = [(root / name).resolve() for name in rows]
    if len(set(paths)) != len(paths) or any(not p.is_relative_to(root) or not p.is_file() for p in paths):
        raise ValueError("Duplicate, missing or out-of-root input")
    return paths

def read_photo(path):
    with Image.open(path) as im:
        im.thumbnail((896, 896))
        frame = ImageOps.exif_transpose(im).convert("RGB")
        frame.info.clear()
        buf = io.BytesIO()
        frame.save(buf, "JPEG")
    request = dict(model="gemma4:e4b", stream=False, think=False,
        prompt=(BASE / "prompts/scene-v1.txt").read_text(),
        images=[base64.b64encode(buf.getvalue()).decode()],
        format=dict(type="object", properties=FIELDS, required=list(FIELDS)),
        options=dict(temperature=0, num_predict=160))
    client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate",
        json.dumps(request).encode(), {"Content-Type":"application/json"})
    with client.open(req, timeout=90) as res:
        result = json.loads(json.load(res)["response"])
    if set(result) != set(FIELDS):
        raise ValueError("Unexpected output fields")
    return result

if __name__ == "__main__":
    os.umask(0o077)
    root = Path(os.environ["PHOTO_ROOT"]).resolve()
    manifest, output = [Path(s).resolve() for s in sys.argv[1:]]
    if any(p.is_relative_to(BASE) for p in (manifest, output)) or output.is_relative_to(root):
        raise ValueError("Keep data outside Git and output outside originals")
    paths = plan(root, manifest)
    with output.open("x") as out:
        for index, path in enumerate(paths):
            print(json.dumps(dict(index=index, **read_photo(path))), file=out, flush=True)
