"""Draws the original (own-work) textures: compass, digits 0-9, the FPS label and
the two spawn-sphere tints.
Run from the project folder:  python tools/make_textures.py
Layouts match the UV regions used by the geometry files, so the models do not change.
Needs Pillow:  pip install pillow
"""
import os
from PIL import Image

OUT = os.path.join(os.path.dirname(__file__), "..", "BedrockSeer_RP", "textures")

# 5x7 pixel font (own design). '#' = pixel on.
FONT = {
 "0": ["01110","10001","10011","10101","11001","10001","01110"],
 "1": ["00100","01100","00100","00100","00100","00100","01110"],
 "2": ["01110","10001","00001","00110","01000","10000","11111"],
 "3": ["11110","00001","00001","01110","00001","00001","11110"],
 "4": ["00010","00110","01010","10010","11111","00010","00010"],
 "5": ["11111","10000","11110","00001","00001","10001","01110"],
 "6": ["00110","01000","10000","11110","10001","10001","01110"],
 "7": ["11111","00001","00010","00100","01000","01000","01000"],
 "8": ["01110","10001","10001","01110","10001","10001","01110"],
 "9": ["01110","10001","10001","01111","00001","00010","01100"],
 "N": ["10001","11001","10101","10011","10001","10001","10001"],
 "S": ["01111","10000","10000","01110","00001","00001","11110"],
 "E": ["11111","10000","10000","11110","10000","10000","11111"],
 "W": ["10001","10001","10001","10101","10101","11011","10001"],
 "F": ["11111","10000","10000","11110","10000","10000","10000"],
 "P": ["11110","10001","10001","11110","10000","10000","10000"],
}
NAVY = (22, 34, 70, 255)
EDGE = (60, 90, 160, 255)
WHITE = (250, 250, 250, 255)
SHADOW = (8, 12, 30, 255)

def glyph(img, ch, x0, y0, scale, color, shadow=None):
    rows = FONT[ch]
    if shadow:
        glyph(img, ch, x0 + scale // 2 or 1, y0 + scale // 2 or 1, scale, shadow)
    for r, row in enumerate(rows):
        for c, bit in enumerate(row):
            if bit == "1":
                for dy in range(scale):
                    for dx in range(scale):
                        x, y = x0 + c * scale + dx, y0 + r * scale + dy
                        if 0 <= x < img.width and 0 <= y < img.height:
                            img.putpixel((x, y), color)

def panel(img, x0, y0, x1, y1):
    """navy rectangle with a lighter 1px edge (x1,y1 exclusive)"""
    for y in range(y0, y1):
        for x in range(x0, x1):
            edge = x in (x0, x1 - 1) or y in (y0, y1 - 1)
            img.putpixel((x, y), EDGE if edge else NAVY)

def digits():
    for d in "0123456789":
        im = Image.new("RGBA", (64, 64), NAVY)
        panel(im, 16, 32, 32, 48)                     # face region used by the model
        glyph(im, d, 19, 33, 2, WHITE, SHADOW)        # 10x14 digit, centred in the 16x16 face
        im.save(os.path.join(OUT, f"num_{d}.png"))

def fps():
    im = Image.new("RGBA", (224, 32), NAVY)
    panel(im, 16, 16, 112, 32)                        # front face of the title box
    x = 16 + (96 - (3 * 10 + 2 * 2)) // 2
    for i, ch in enumerate("FPS"):
        glyph(im, ch, x + i * 12, 17, 2, WHITE, SHADOW)
    im.save(os.path.join(OUT, "fps.png"))

def compass():
    """Arms (8x16 strips at u 16..24) are pointed arrows, tip at the top row (outer end).
    Letters live on separate 12x14 panels beyond the ring: top face of uv (64, v0) is x 78..90."""
    im = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    spec = {  # name: (arm v offset, letter panel v offset, tip colour, base colour)
        "N": (0, 0, (225, 40, 40), (120, 10, 10)),
        "S": (16, 16, (225, 225, 225), (150, 150, 150)),
        "E": (32, 32, (235, 200, 60), (150, 110, 10)),
        "W": (48, 48, (80, 150, 255), (20, 50, 140)),
    }
    for ch, (av, lv, tip, base) in spec.items():
        for r in range(16):
            half = min(3, r // 3)
            t = r / 15
            col = tuple(int(tip[i] * (1 - t) + base[i] * t) for i in range(3)) + (255,)
            for x in range(20 - half, 21 + half + 1):
                im.putpixel((x, av + r), col)
        glyph(im, ch, 78 + 1, lv, 2, tip + (255,), SHADOW)     # 10x14 letter inside the 12x14 panel
    # ring: 32x32 face at (32..64, 64..96), centre (47.5, 79.5)
    cx, cy = 47.5, 79.5
    for y in range(64, 96):
        for x in range(32, 64):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if 12.0 <= d <= 14.2:
                shade = 0.5 + 0.5 * ((x - 32) / 32)
                im.putpixel((x, y), (int(40 + 60 * shade), int(110 + 60 * shade), 255, 255))
            elif d <= 14.2 and (abs(x - cx) < 0.9 or abs(y - cy) < 0.9) and d > 9:
                im.putpixel((x, y), (200, 225, 255, 255))
    im.save(os.path.join(OUT, "compass.png"))

def sphere_tints():
    """Flat see-through fills: green for the inner (24 block) sphere, red for the outer."""
    for name, rgba in (("sphere_inner", (0, 255, 0, 64)), ("sphere_outer", (255, 0, 0, 64))):
        Image.new("RGBA", (16, 16), rgba).save(os.path.join(OUT, f"{name}.png"))

if __name__ == "__main__":
    digits(); fps(); compass(); sphere_tints(); print("textures written to", os.path.abspath(OUT))
