"""Conservative, model-free blur screening. No changes to original images."""
from PIL import ImageFilter, ImageStat

def screen(image, threshold=40):
    im = image.copy()
    im.thumbnail((768, 768))
    gray = im.convert("L")
    w, h = gray.size
    if min(w, h) < 48 or ImageStat.Stat(gray).stddev[0] < 8:
        return {"decision": "review", "peak": None}
    edges = gray.filter(ImageFilter.Kernel((3, 3), (0,1,0,1,-4,1,0,1,0), scale=1, offset=128))
    scores = []
    for y in range(3):
        for x in range(3):
            box = (x*w//3+1, y*h//3+1, (x+1)*w//3-1, (y+1)*h//3-1)
            scores.append(ImageStat.Stat(edges.crop(box)).var[0])
    peak = max(scores)
    return {"decision": "hold" if peak < threshold else "keep", "peak": round(peak, 2)}
