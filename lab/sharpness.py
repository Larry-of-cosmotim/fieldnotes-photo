"""Conservative, model-free blur screening. No changes to original images."""
from PIL import ImageFilter, ImageStat

def screen(image, threshold=20, peak_override=120):
    im = image.copy()
    im.thumbnail((768, 768))
    gray = im.convert("L")
    w, h = gray.size
    if min(w, h) < 48 or ImageStat.Stat(gray).stddev[0] < 8:
        return {"decision": "review", "peak": None}
    edges = gray.filter(ImageFilter.Kernel((3, 3), (0,1,0,1,-4,1,0,1,0), scale=1, offset=128))
    scores = []
    for y in range(4):
        for x in range(4):
            box = (x*w//4+1, y*h//4+1, (x+1)*w//4-1, (y+1)*h//4-1)
            scores.append(ImageStat.Stat(edges.crop(box)).var[0])
    # Insist on detail in three tiles, or one very sharp subject.
    scores.sort(reverse=True)
    peak, third = scores[0], scores[2]
    keep = third >= threshold or peak >= peak_override
    return {"decision": "keep" if keep else "hold",
            "peak": round(peak, 2), "third": round(third, 2)}
