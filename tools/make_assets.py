#!/usr/bin/env python3
"""Generate all SOULGRUB artwork procedurally (original art, no game assets)."""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
W, H = 1920, 1080
EMBER = (255, 122, 26)
EMBER2 = (255, 176, 66)
ASH = (214, 205, 190)

def font(size, bold=True):
    return ImageFont.truetype(SERIF if bold else SERIF_R, size)

def background():
    rnd = random.Random(42)
    img = Image.new("RGB", (W, H), (4, 4, 6))
    d = ImageDraw.Draw(img, "RGBA")
    # vertical gradient sky
    for y in range(H):
        t = y / H
        r = int(6 + 26 * t); g = int(6 + 14 * t); b = int(10 + 12 * (1 - t))
        d.line([(0, y), (W, y)], fill=(r, g, b))
    # pale moon + halo (upper right)
    mx, my, mr = 1520, 210, 95
    for i in range(6, 0, -1):
        d.ellipse([mx-mr-i*36, my-mr-i*36, mx+mr+i*36, my+mr+i*36],
                  fill=(240, 220, 180, 7))
    d.ellipse([mx-mr, my-mr, mx+mr, my+mr], fill=(232, 216, 188))
    for _ in range(26):  # craters
        cx, cy = mx+rnd.randint(-70, 70), my+rnd.randint(-70, 70)
        if (cx-mx)**2 + (cy-my)**2 < (mr-14)**2:
            cr = rnd.randint(4, 16)
            d.ellipse([cx-cr, cy-cr, cx+cr, cy+cr], fill=(205, 188, 158, 120))
    # stars / ash
    for _ in range(420):
        x, y = rnd.randint(0, W), rnd.randint(0, int(H*0.75))
        s = rnd.choice([1, 1, 2])
        a = rnd.randint(40, 200)
        d.ellipse([x, y, x+s, y+s], fill=(230, 225, 210, a))
    # layered mountains
    for layer, (base, amp, col) in enumerate([
            (640, 150, (16, 15, 22)), (740, 120, (11, 10, 16)), (850, 90, (7, 6, 10))]):
        pts = [(0, H)]
        x = 0
        while x <= W:
            pts.append((x, base - abs(math.sin(x/310.0 + layer*2.1)) * amp
                        - rnd.randint(0, 40)))
            x += 90
        pts.append((W, H))
        d.polygon(pts, fill=col)
    # ground mist bands
    mist = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(mist)
    for i in range(9):
        y = 800 + i*30
        md.ellipse([-200, y, W+200, y+70], fill=(190, 190, 205, 10))
    img = Image.alpha_composite(img.convert("RGBA"),
                                mist.filter(ImageFilter.GaussianBlur(28)))
    d = ImageDraw.Draw(img, "RGBA")
    # ---- bonfire: coiled sword in ash mound (centre-left) ----
    bx, by = 470, 905
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([bx-380, by-240, bx+380, by+180], fill=(255, 110, 20, 70))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(120)))
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon([(bx-230, by+70), (bx-90, by-6), (bx+90, by-6), (bx+230, by+70)],
              fill=(10, 9, 12))  # ash mound
    # sword: blade into ground, crossguard, grip, pommel (slight tilt)
    ang = math.radians(-7)
    def rot(x, y):
        return (bx + x*math.cos(ang) - y*math.sin(ang),
                by + x*math.sin(ang) + y*math.cos(ang))
    d.polygon([rot(-7, -330), rot(7, -330), rot(3, 10), rot(-3, 10)],
              fill=(196, 198, 205))                       # blade
    d.polygon([rot(-7, -330), rot(0, -330), rot(0, 10), rot(-3, 10)],
              fill=(140, 142, 152))                       # blade shade
    d.rectangle([rot(-72, -356), rot(72, -338)], fill=(120, 96, 58))  # guard
    d.rectangle([rot(-11, -428), rot(11, -356)], fill=(52, 38, 28))   # grip
    px, py = rot(0, -446)
    d.ellipse([px-17, py-17, px+17, py+17], fill=(150, 118, 66))      # pommel
    # flames: layered teardrops
    for (fw, fh, col) in [(150, 300, (255, 84, 10, 90)), (105, 240, (255, 130, 22, 120)),
                          (64, 175, (255, 180, 60, 160)), (34, 110, (255, 225, 150, 200))]:
        pts = []
        for t in range(21):
            a = t/20*math.pi
            pts.append((bx - math.sin(a)*fw/2 + math.sin(a*3)*10, by - math.sin(a/2)*fh))
        for t in range(20, -1, -1):
            a = t/20*math.pi
            pts.append((bx + math.sin(a)*fw/2 + math.cos(a*2)*10, by - math.sin(a/2)*fh))
        d.polygon(pts, fill=col)
    # redraw sword in front of the flames, bold silhouette
    d.polygon([rot(-13, -360), rot(13, -360), rot(5, 14), rot(-5, 14)],
              fill=(28, 26, 32))
    d.polygon([rot(-13, -360), rot(-3, -360), rot(-1, 14), rot(-5, 14)],
              fill=(205, 208, 216))
    d.polygon([rot(-96,-392),rot(96,-392),rot(96,-362),rot(-96,-362)], fill=(34,28,24))
    d.polygon([rot(-96,-392),rot(96,-392),rot(96,-384),rot(-96,-384)], fill=(168,126,70))
    d.polygon([rot(-16,-492),rot(16,-492),rot(16,-392),rot(-16,-392)], fill=(24,19,16))
    px, py = rot(0, -516)
    d.ellipse([px-24, py-24, px+24, py+24], fill=(34, 28, 24),
              outline=(168, 126, 70), width=4)
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    d = ImageDraw.Draw(img, "RGBA")
    # rising embers
    for _ in range(240):
        x = bx + rnd.gauss(0, 190); y = by - rnd.random()**1.6 * 640
        s = rnd.choice([2, 2, 3, 4]); a = rnd.randint(90, 255)
        d.ellipse([x, y, x+s, y+s], fill=EMBER + (a,) if rnd.random() < .6
                  else EMBER2 + (a,))
    for _ in range(90):  # drifting ash everywhere
        x, y = rnd.randint(0, W), rnd.randint(0, H); s = rnd.choice([2, 3])
        d.ellipse([x, y, x+s, y+s], fill=(200, 195, 185, rnd.randint(30, 110)))
    # title baked top-left (always renders, font-independent)
    d.text((120, 92), "S O U L G R U B", font=font(74), fill=(233, 224, 205))
    d.line([(124, 196), (700, 196)], fill=EMBER + (255,), width=3)
    d.text((124, 216), "Choose your fate, Ashen One.", font=font(30, False),
           fill=(168, 158, 142))
    # vignette
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-W*0.25, -H*0.25, W*1.25, H*1.25], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(220))
    black = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    img = Image.composite(img, black, vig)
    # film grain
    grain = Image.effect_noise((W, H), 14).convert("L")
    img = Image.blend(img.convert("RGB"),
                      Image.merge("RGB", (grain, grain, grain)), 0.045)
    img.save(os.path.join(ROOT, "background.png"))
    return img

def slice_png(name, w, h, draw_fn):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(img, "RGBA"), w, h)
    img.save(os.path.join(ROOT, name))

def selection():
    # GRUB sliced-image set for the selected menu row (ember frame, dark fill)
    def c(d, w, h):
        d.rectangle([0, 0, w-1, h-1], fill=(58, 26, 10, 215))
    def n(d, w, h): d.rectangle([0, 0, w-1, h-1], fill=(58, 26, 10, 215)); d.line([(0,0),(w,0)], fill=EMBER+(255,), width=2)
    def s(d, w, h): d.rectangle([0, 0, w-1, h-1], fill=(58, 26, 10, 215)); d.line([(0,h-2),(w,h-2)], fill=EMBER+(255,), width=2)
    def w_(d, w, h): d.rectangle([0, 0, w-1, h-1], fill=(58, 26, 10, 215)); d.line([(0,0),(0,h)], fill=EMBER+(255,), width=3)
    def e(d, w, h): d.rectangle([0, 0, w-1, h-1], fill=(58, 26, 10, 215)); d.line([(w-2,0),(w-2,h)], fill=EMBER+(255,), width=2)
    def corner(x0, y0):
        def f(d, w, h):
            d.rectangle([0, 0, w-1, h-1], fill=(58, 26, 10, 215))
            d.line([(x0, y0), (w-1-x0, y0)], fill=EMBER+(255,), width=2)
            d.line([(x0, y0), (x0, h-1-y0)], fill=EMBER+(255,), width=2)
        return f
    slice_png("select_c.png", 64, 64, c)
    slice_png("select_n.png", 64, 8, n);  slice_png("select_s.png", 64, 8, s)
    slice_png("select_w.png", 8, 64, w_); slice_png("select_e.png", 8, 64, e)
    slice_png("select_nw.png", 8, 8, corner(0, 0)); slice_png("select_ne.png", 8, 8, corner(7, 0))
    slice_png("select_sw.png", 8, 8, corner(0, 7)); slice_png("select_se.png", 8, 8, corner(7, 7))
    # terminal / menu panel box
    def tc(d, w, h): d.rectangle([0, 0, w-1, h-1], fill=(8, 8, 11, 205))
    def tb(d, w, h): d.rectangle([0, 0, w-1, h-1], fill=(8, 8, 11, 205)); d.line([(0,0),(w,0)], fill=(110, 84, 52, 255), width=2)
    def tbs(d, w, h): d.rectangle([0, 0, w-1, h-1], fill=(8, 8, 11, 205)); d.line([(0,h-2),(w,h-2)], fill=(110, 84, 52, 255), width=2)
    def tbw(d, w, h): d.rectangle([0, 0, w-1, h-1], fill=(8, 8, 11, 205)); d.line([(0,0),(0,h)], fill=(110, 84, 52, 255), width=2)
    def tbe(d, w, h): d.rectangle([0, 0, w-1, h-1], fill=(8, 8, 11, 205)); d.line([(w-2,0),(w-2,h)], fill=(110, 84, 52, 255), width=2)
    slice_png("terminal_c.png", 64, 64, tc)
    slice_png("terminal_n.png", 64, 8, tb); slice_png("terminal_s.png", 64, 8, tbs)
    slice_png("terminal_w.png", 8, 64, tbw); slice_png("terminal_e.png", 8, 64, tbe)
    for nm, (x0, y0) in {"nw": (0, 0), "ne": (7, 0), "sw": (0, 7), "se": (7, 7)}.items():
        def f(d, w, h, x0=x0, y0=y0):
            d.rectangle([0, 0, w-1, h-1], fill=(8, 8, 11, 205))
            d.line([(x0, y0), (w-1-x0, y0)], fill=(110, 84, 52, 255), width=2)
            d.line([(x0, y0), (x0, h-1-y0)], fill=(110, 84, 52, 255), width=2)
        slice_png(f"terminal_{nm}.png", 8, 8, f)

def icons():
    # Simple original glyphs, 48x48, ember/ash palette.
    defs = {
        "linux": ("L", EMBER), "ubuntu": ("U", (233, 84, 32)),
        "debian": ("D", (215, 10, 83)), "arch": ("A", (23, 147, 209)),
        "archlinux": ("A", (23, 147, 209)), "fedora": ("F", (41, 101, 188)),
        "windows": ("W", (0, 164, 239)), "opensuse": ("S", (115, 186, 37)),
        "manjaro": ("M", (53, 191, 92)), "mint": ("M", (146, 184, 113)),
        "gentoo": ("G", (122, 92, 158)), "void": ("V", (71, 128, 97)),
        "nixos": ("N", (126, 186, 228)), "kali": ("K", (92, 138, 196)),
        "pop": ("P", (72, 185, 199)), "endeavouros": ("E", (127, 63, 191)),
        "memtest": ("T", ASH), "efi": ("E", ASH), "uefi": ("E", ASH),
        "unknown": ("?", ASH), "shutdown": ("⏻", EMBER), "restart": ("↻", EMBER),
        "settings": ("⚙", ASH), "recovery": ("R", ASH),
    }
    os.makedirs(os.path.join(ROOT, "icons"), exist_ok=True)
    for name, (glyph, col) in defs.items():
        img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.ellipse([3, 3, 45, 45], outline=col + (255,), width=3,
                  fill=(10, 10, 13, 190))
        f = font(26)
        box = d.textbbox((0, 0), glyph, font=f)
        d.text(((48-(box[2]-box[0]))/2-box[0], (48-(box[3]-box[1]))/2-box[1]),
               glyph, font=f, fill=col + (255,))
        img.save(os.path.join(ROOT, "icons", name + ".png"))

def preview(bg):
    img = bg.convert("RGBA").copy()
    d = ImageDraw.Draw(img, "RGBA")
    # menu panel (matches theme.txt geometry: left 38%, top 30%, w 44%)
    x, y, w = int(W*0.38), int(H*0.30), int(W*0.44)
    entries = [("Arch Linux", "arch", True), ("Ubuntu", "ubuntu", False),
               ("Windows Boot Manager", "windows", False),
               ("UEFI Firmware Settings", "efi", False)]
    row_h, pad = 64, 26
    h = pad*2 + row_h*len(entries)
    d.rectangle([x, y, x+w, y+h], fill=(8, 8, 11, 205),
                outline=(110, 84, 52, 255), width=2)
    for i, (label, icon, sel) in enumerate(entries):
        ry = y + pad + i*row_h
        if sel:
            d.rectangle([x+14, ry+4, x+w-14, ry+row_h-4],
                        fill=(58, 26, 10, 230), outline=EMBER+(255,), width=2)
        ic = Image.open(os.path.join(ROOT, "icons", icon + ".png"))
        img.alpha_composite(ic, (x+34, ry+8))
        d = ImageDraw.Draw(img, "RGBA")
        d.text((x+104, ry+16), label, font=font(28, sel),
               fill=(255, 214, 160) if sel else (196, 186, 168))
    d.text((x, y+h+34), "Booting in 5 seconds…   ↑↓ choose   Enter: light the bonfire   e: edit",
           font=font(24, False), fill=(168, 158, 142))
    d.text((120, H-86), "YOU DIED  —  press Enter to be reborn.",
           font=font(26), fill=(178, 34, 34))
    img.convert("RGB").save(os.path.join(ROOT, "assets", "preview.png"))
    img.convert("RGB").resize((1280, 720)).save(
        os.path.join(ROOT, "assets", "preview-small.png"))

if __name__ == "__main__":
    bg = background(); selection(); icons(); preview(bg)
    print("assets generated in", ROOT)
