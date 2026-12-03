"""Draw fictional dashcam stills of a level crossing (no real footage needed, nothing to license).
frames/active.png  : gates down, red lights flashing, train approaching from the left
frames/clear.png   : gates up, lights off, no train, road clear beyond the tracks"""
from pathlib import Path
from PIL import Image, ImageDraw

def frame(path, active):
    W, H = 960, 540
    im = Image.new("RGB", (W, H), (150, 190, 230)); d = ImageDraw.Draw(im)
    d.rectangle([0, 250, W, H], fill=(95, 140, 70))                                  # grass
    d.polygon([(380, 250), (580, 250), (900, H), (60, H)], fill=(70, 70, 75))         # road in perspective
    for y in (330, 360):                                                              # rails across the road
        d.line([(0, y), (W, y)], fill=(120, 110, 100), width=6)
    for x in range(0, W, 40): d.rectangle([x, 325, x + 14, 368], fill=(90, 70, 50))   # sleepers
    for y in (330, 360): d.line([(0, y), (W, y)], fill=(185, 185, 190), width=4)
    d.line([(480, 380), (480, 540)], fill=(240, 220, 90), width=6)                    # centre line
    # signal mast with crossbuck and two lamps
    d.rectangle([636, 150, 646, 400], fill=(40, 40, 40))
    d.line([(600, 150), (682, 200)], fill="white", width=12); d.line([(600, 200), (682, 150)], fill="white", width=12)
    d.rectangle([606, 215, 676, 255], fill=(20, 20, 20))
    for cx, lit in ((622, active), (660, active)):
        d.ellipse([cx - 14, 221, cx + 14, 249], fill=(255, 30, 30) if lit else (70, 20, 20))
        if lit: d.ellipse([cx - 24, 211, cx + 24, 259], outline=(255, 120, 120), width=3)
    # gate arm: horizontal across the road when down, vertical when up
    if active:
        for i in range(10): d.rectangle([380 + i * 26, 300, 380 + (i + 1) * 26, 312], fill=(220, 30, 30) if i % 2 else "white")
        d.rectangle([20, 270, 330, 320], fill=(60, 60, 140)); d.rectangle([30, 280, 90, 300], fill=(200, 220, 240))   # train coming from the left
        for x in (60, 150, 240, 310): d.ellipse([x - 12, 312, x + 12, 336], fill=(30, 30, 30))
    else:
        for i in range(8): d.rectangle([630, 140 - (i + 1) * 14, 642, 140 - i * 14], fill=(220, 30, 30) if i % 2 else "white")
    d.rectangle([0, 0, W, 28], fill=(0, 0, 0)); d.text((10, 8), "DASHCAM 2026-12-02 FICTIONAL TEST FRAME  50 km/h", fill="white")
    path.parent.mkdir(exist_ok=True); im.save(path)

if __name__ == "__main__":
    frame(Path("frames/active.png"), True); frame(Path("frames/clear.png"), False); print("wrote frames/active.png frames/clear.png")
