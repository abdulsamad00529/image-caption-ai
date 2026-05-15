"""Helper script to download sample images. Run once before starting the app."""
import requests
from pathlib import Path
from PIL import Image, ImageDraw
import io

SAMPLE_DIR = Path(__file__).parent / "sample_images"
SAMPLE_DIR.mkdir(exist_ok=True)

SAMPLES = {
    "nature.jpg": "https://picsum.photos/seed/nature/800/600",
    "city.jpg": "https://picsum.photos/seed/city/800/600",
    "food.jpg": "https://picsum.photos/seed/food/800/600",
    "workspace.jpg": "https://picsum.photos/seed/workspace/800/600",
}

FALLBACK_COLORS = {
    "nature.jpg": ("#4CAF50", "#2E7D32", "Nature"),
    "city.jpg": ("#1565C0", "#0D47A1", "City"),
    "food.jpg": ("#FF7043", "#BF360C", "Food"),
    "workspace.jpg": ("#546E7A", "#263238", "Workspace"),
}


def make_fallback(path: Path, bg: str, fg: str, label: str):
    img = Image.new("RGB", (800, 600), bg)
    draw = ImageDraw.Draw(img)
    draw.rectangle([50, 50, 750, 550], outline=fg, width=6)
    draw.text((400, 300), f"Sample: {label}", fill=fg, anchor="mm")
    img.save(path)
    print(f"  Created fallback: {path.name}")


for filename, url in SAMPLES.items():
    dest = SAMPLE_DIR / filename
    if dest.exists():
        print(f"  Already exists: {filename}")
        continue
    try:
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
        img = Image.open(io.BytesIO(resp.content)).convert("RGB")
        img.save(dest)
        print(f"  Downloaded: {filename}")
    except Exception as e:
        print(f"  Download failed ({e}), using fallback for {filename}")
        bg, fg, label = FALLBACK_COLORS[filename]
        make_fallback(dest, bg, fg, label)

print("Done.")
