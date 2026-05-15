"""Generate richer sample images using PIL drawing primitives."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import random, math

SAMPLE_DIR = Path(__file__).parent / "sample_images"
SAMPLE_DIR.mkdir(exist_ok=True)

W, H = 800, 600


def nature():
    img = Image.new("RGB", (W, H), "#87CEEB")  # sky blue
    draw = ImageDraw.Draw(img)
    # Gradient sky
    for y in range(H // 2):
        r = int(135 + (y / (H / 2)) * 30)
        g = int(206 + (y / (H / 2)) * 10)
        b = int(235 - (y / (H / 2)) * 50)
        draw.line([(0, y), (W, y)], fill=(r, g, b))
    # Ground
    draw.rectangle([0, H // 2, W, H], fill="#3a7d44")
    # Hills
    for cx, cy, r in [(200, 350, 180), (600, 370, 200), (400, 340, 160)]:
        draw.ellipse([cx - r, cy - r // 2, cx + r, cy + r // 2], fill="#2d6a35")
    # Sun
    draw.ellipse([620, 50, 700, 130], fill="#FFD700")
    # Clouds
    for cx, cy in [(150, 80), (450, 60), (700, 100)]:
        for dx, dy in [(0, 0), (30, -10), (-30, -10), (15, -25), (-15, -25)]:
            draw.ellipse([cx + dx - 30, cy + dy - 20, cx + dx + 30, cy + dy + 20], fill="white")
    # Tree trunk + crown
    draw.rectangle([370, 380, 390, 470], fill="#5C3317")
    draw.ellipse([320, 300, 440, 400], fill="#1a5c2a")
    img.save(SAMPLE_DIR / "nature.jpg")
    print("Generated nature.jpg")


def city():
    img = Image.new("RGB", (W, H), "#1a1a2e")
    draw = ImageDraw.Draw(img)
    # Night sky gradient
    for y in range(H):
        v = int(26 + (y / H) * 20)
        draw.line([(0, y), (W, y)], fill=(v, v, v + 30))
    # Stars
    rng = random.Random(42)
    for _ in range(120):
        x, y = rng.randint(0, W), rng.randint(0, H // 2)
        draw.ellipse([x, y, x + 2, y + 2], fill="white")
    # Buildings
    buildings = [
        (0, 250, 100, H, "#2c3e50"),
        (80, 180, 180, H, "#34495e"),
        (160, 220, 260, H, "#2c3e50"),
        (240, 150, 340, H, "#1e3a5f"),
        (320, 200, 420, H, "#34495e"),
        (400, 120, 500, H, "#2c3e50"),
        (480, 170, 580, H, "#1e3a5f"),
        (560, 210, 660, H, "#34495e"),
        (640, 160, 740, H, "#2c3e50"),
        (720, 240, 800, H, "#34495e"),
    ]
    for x0, y0, x1, y1, col in buildings:
        draw.rectangle([x0, y0, x1, y1], fill=col)
        # Windows
        for wx in range(x0 + 10, x1 - 5, 18):
            for wy in range(y0 + 10, y1 - 10, 22):
                if rng.random() > 0.4:
                    draw.rectangle([wx, wy, wx + 10, wy + 14], fill="#FFD700")
    # Reflection on ground
    draw.rectangle([0, H - 60, W, H], fill="#0d1b2a")
    img.save(SAMPLE_DIR / "city.jpg")
    print("Generated city.jpg")


def food():
    img = Image.new("RGB", (W, H), "#F5F0E8")
    draw = ImageDraw.Draw(img)
    # Table surface
    draw.rectangle([0, H // 2, W, H], fill="#D4A574")
    # Plate
    draw.ellipse([200, 150, 600, 500], fill="white", outline="#ccc", width=3)
    draw.ellipse([220, 170, 580, 480], fill="#FFFEF0")
    # Pasta / food blob
    draw.ellipse([260, 200, 540, 450], fill="#F4A460")
    # Sauce
    draw.ellipse([300, 240, 500, 410], fill="#C0392B")
    # Garnish dots (herbs)
    for x, y in [(350, 280), (420, 310), (380, 350), (450, 270), (320, 360)]:
        draw.ellipse([x - 8, y - 8, x + 8, y + 8], fill="#2ECC71")
    # Fork
    draw.rectangle([620, 160, 635, 480], fill="#AAA", outline="#888", width=1)
    for i in range(4):
        draw.rectangle([621 + i * 4, 160, 623 + i * 4, 210], fill="#888")
    # Shadow
    draw.ellipse([210, 480, 590, 520], fill="#C4956A")
    img.save(SAMPLE_DIR / "food.jpg")
    print("Generated food.jpg")


def workspace():
    img = Image.new("RGB", (W, H), "#ECF0F1")
    draw = ImageDraw.Draw(img)
    # Desk surface
    draw.rectangle([0, 350, W, H], fill="#8B6914")
    # Monitor
    draw.rectangle([230, 80, 570, 360], fill="#2C3E50", outline="#1a252f", width=4)
    draw.rectangle([245, 95, 555, 345], fill="#1ABC9C")
    # Screen content lines
    for i, y in enumerate(range(115, 330, 28)):
        col = "#ffffff" if i % 3 != 1 else "#F39C12"
        draw.rectangle([265, y, 265 + (200 if i % 2 == 0 else 150), y + 16], fill=col)
    # Monitor stand
    draw.rectangle([383, 360, 417, 400], fill="#2C3E50")
    draw.rectangle([340, 395, 460, 410], fill="#2C3E50")
    # Keyboard
    draw.rectangle([200, 415, 560, 460], fill="#BDC3C7", outline="#95A5A6", width=2)
    for row in range(3):
        for col in range(12):
            kx = 210 + col * 29
            ky = 420 + row * 13
            draw.rectangle([kx, ky, kx + 24, ky + 10], fill="#ECF0F1", outline="#AAB7B8", width=1)
    # Coffee mug
    draw.rectangle([620, 310, 690, 390], fill="white", outline="#BDC3C7", width=2)
    draw.rectangle([630, 320, 680, 360], fill="#6F4E37")
    draw.arc([685, 330, 710, 370], 270, 90, fill="#BDC3C7", width=3)
    # Notebook
    draw.rectangle([60, 330, 200, 480], fill="#E74C3C", outline="#C0392B", width=2)
    for ly in range(355, 475, 20):
        draw.line([(75, ly), (185, ly)], fill="#F1948A", width=1)
    # Pencil
    draw.rectangle([80, 290, 90, 335], fill="#F1C40F")
    draw.polygon([(80, 290), (85, 270), (90, 290)], fill="#E67E22")
    img.save(SAMPLE_DIR / "workspace.jpg")
    print("Generated workspace.jpg")


nature()
city()
food()
workspace()
print("All sample images generated.")
