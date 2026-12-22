from pathlib import Path
import json
import numpy as np
from PIL import Image
from mcp.server.fastmcp import FastMCP

app = FastMCP("figures")

@app.tool()
def dominant_color(figure: str) -> str:
    """Определить основной цвет в центре рисунка 4.4 или 4.5."""
    if figure not in {"4.4", "4.5"}:
        raise ValueError("Нет такого рисунка")
    path = Path(__file__).parent / "figures" / (figure + ".png")
    with Image.open(path) as im:
        w, h = im.size
        box = [w//3, h//3, 2*w//3, 2*h//3]
        crop = im.convert("RGB").crop(box)
    hue, sat, val = np.asarray(crop.convert("HSV")).transpose(2,0,1)
    deg = hue.astype(float) * 360 / 255
    valid = (sat >= 45) & (val >= 45)
    labels = ["красный","оранжевый","жёлтый","зелёный","голубой","синий","фиолетовый"]
    bins = np.digitize(deg, [15,45,75,165,200,255,345]) % len(labels)
    counts = np.bincount(bins[valid], minlength=len(labels))
    best = int(counts.argmax())
    share = float(counts[best] / valid.size)
    rgb = np.median(np.asarray(crop), axis=(0,1)).astype(int).tolist()
    return json.dumps(dict(figure=figure, box=box, rgb=rgb, share=share,
                           color=labels[best] if share > .5 else "Не знаю"), ensure_ascii=False)

if __name__ == "__main__":
    app.run(transport="stdio")
