#!/usr/bin/env python3
"""1 Blue Paw, 9 Prints, 0 Confessions — procedural single-frame gag.

Draws a large orange cat sitting innocently beside its own blue
paw-print trail leading back to a tipped paint can. Deterministic:
fixed coordinates only, no unseeded randomness, no network.
"""
import os
from PIL import Image, ImageDraw

W = H = 1024

# palette
WALL_TOP = (253, 243, 219)
WALL_BOT = (247, 222, 179)
FLOOR_TOP = (198, 139, 92)
FLOOR_BOT = (150, 98, 60)
FLOOR_LINE = (128, 84, 52)
ORANGE = (243, 146, 44)
ORANGE_DARK = (214, 110, 28)
ORANGE_LIGHT = (255, 184, 96)
CREAM = (255, 240, 214)
OUTLINE = (74, 42, 22)
BLUE = (20, 80, 255)
BLUE_DARK = (12, 52, 190)
BLUE_LIGHT = (90, 150, 255)
CAN_GREY = (205, 210, 218)
CAN_DARK = (120, 128, 140)
PINK = (244, 140, 160)
SHADOW = (90, 58, 32)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw_background(d):
    horizon = 600
    for y in range(horizon):
        d.line([(0, y), (W, y)], fill=lerp(WALL_TOP, WALL_BOT, y / horizon))
    for y in range(horizon, H):
        d.line([(0, y), (W, y)], fill=lerp(FLOOR_TOP, FLOOR_BOT, (y - horizon) / (H - horizon)))
    # skirting board
    d.rectangle([0, horizon - 14, W, horizon + 6], fill=(255, 252, 244))
    d.line([(0, horizon + 6), (W, horizon + 6)], fill=FLOOR_LINE, width=4)
    # floor planks (perspective-ish horizontals + a few verticals)
    for i, y in enumerate([660, 725, 800, 885, 975]):
        d.line([(0, y), (W, y)], fill=FLOOR_LINE, width=3)
    for x in [140, 360, 580, 800]:
        d.line([(x, horizon + 6), (x - 40, H)], fill=FLOOR_LINE, width=3)
    # soft wall tiles hint
    for x in range(0, W, 128):
        d.line([(x, 0), (x, horizon - 14)], fill=(240, 216, 178), width=2)
    for y in range(0, horizon, 120):
        d.line([(0, y), (W, y)], fill=(240, 216, 178), width=2)


def paw_print(d, cx, cy, angle_deg, scale=1.0, alpha_col=BLUE):
    """Draw one paw print: main pad + 4 toes, rotated by angle."""
    import math
    a = math.radians(angle_deg)
    def rot(dx, dy):
        return (cx + (dx * math.cos(a) - dy * math.sin(a)) * scale,
                cy + (dx * math.sin(a) + dy * math.cos(a)) * scale)
    # main pad: smooth rotated ellipse (16-gon) so it reads as a pad, not a blob
    pad = []
    for i in range(16):
        t = 2 * math.pi * i / 16
        pad.append(rot(13 * math.cos(t), 11 * math.sin(t) + 2))
    d.polygon(pad, fill=alpha_col)
    # toes: four ovals with clear gaps so each print counts at a glance
    for dx, dy, r in [(-15, -13, 5.2), (-5, -17, 5.6), (5, -17, 5.6), (15, -13, 5.2)]:
        x, y = rot(dx, dy)
        d.ellipse([x - r * scale, y - r * scale * 1.3, x + r * scale, y + r * scale * 1.3], fill=alpha_col)


def draw_paint_can_and_spill(d):
    # spill puddle: irregular blob (many points) so it looks poured, not a plate
    spill = [(55, 845), (95, 818), (155, 806), (220, 808), (275, 822), (320, 845),
             (335, 868), (305, 890), (245, 902), (175, 905), (110, 898), (65, 878), (48, 862)]
    d.polygon(spill, fill=BLUE)
    shine = [(95, 848), (150, 834), (215, 836), (255, 850), (230, 870), (160, 876), (110, 866)]
    d.polygon(shine, fill=BLUE_LIGHT)
    # small splatter dots (fixed coords, deterministic)
    for (x, y, r) in [(345, 835, 7), (360, 860, 5), (335, 895, 6), (70, 915, 6), (300, 915, 5)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=BLUE)
    # tipped can lying on its side, mouth facing right toward cat
    # body
    d.rounded_rectangle([95, 735, 235, 825], radius=18, fill=CAN_GREY, outline=OUTLINE, width=6)
    # rim / mouth ellipse on right end
    d.ellipse([205, 735, 250, 825], fill=BLUE_DARK, outline=OUTLINE, width=6)
    d.ellipse([216, 752, 242, 808], fill=BLUE)
    # label band
    d.rectangle([125, 735, 165, 825], fill=BLUE, outline=OUTLINE, width=4)
    # drip from mouth to puddle
    d.polygon([(240, 800), (285, 820), (270, 845), (235, 828)], fill=BLUE)
    # lid on floor
    d.ellipse([300, 770, 360, 800], fill=CAN_GREY, outline=OUTLINE, width=5)
    d.ellipse([312, 778, 348, 792], fill=BLUE)


def draw_trail(d):
    # 9 BIG prints in a clear S-curve across the foreground floor,
    # from the spill to the blue paw. Drawn AFTER the cat shadow zone
    # logic: prints sit in front (lower y band) so none hide behind body.
    prints = [
        (270, 858, 38, 1.3),
        (310, 906, 32, 1.35),
        (352, 870, 40, 1.35),
        (392, 918, 34, 1.4),
        (434, 880, 40, 1.4),
        (474, 922, 34, 1.45),
        (512, 886, 40, 1.45),
        (540, 924, 36, 1.5),
        (560, 882, 42, 1.5),
    ]
    for (x, y, ang, s) in prints:
        paw_print(d, x, y, ang, s, BLUE)
    return len(prints)


def draw_cat(d):
    cx = 640
    # contact shadow (soft, not a black blob)
    d.ellipse([cx - 265, 850, cx + 265, 925], fill=(122, 82, 48))
    # tail curled around right side on floor, tucked behind haunch
    d.arc([cx + 70, 745, cx + 345, 930], start=295, end=155, fill=OUTLINE, width=48)
    d.arc([cx + 70, 745, cx + 345, 930], start=295, end=155, fill=ORANGE, width=36)
    # tail stripes only (arc end reads as the tip)
    d.line([(cx + 300, 772), (cx + 314, 794)], fill=ORANGE_DARK, width=9)
    d.line([(cx + 315, 845), (cx + 335, 838)], fill=ORANGE_DARK, width=9)
    # body: big sitting pear shape
    d.ellipse([cx - 210, 470, cx + 210, 880], fill=ORANGE, outline=OUTLINE, width=7)
    # haunches
    d.ellipse([cx - 235, 700, cx - 90, 880], fill=ORANGE, outline=OUTLINE, width=6)
    d.ellipse([cx + 90, 700, cx + 235, 880], fill=ORANGE, outline=OUTLINE, width=6)
    # belly cream
    d.ellipse([cx - 110, 580, cx + 110, 860], fill=CREAM)
    # body stripes
    for (x0, y0, x1, y1) in [(cx - 190, 560, cx - 140, 575), (cx - 200, 610, cx - 145, 625),
                             (cx + 140, 575, cx + 190, 560), (cx + 145, 625, cx + 200, 610)]:
        d.line([(x0, y0), (x1, y1)], fill=ORANGE_DARK, width=10)
    # front legs: two upright, paws together at bottom centre
    leg_w = 64
    lx = cx - leg_w - 6
    rx = cx + 6
    for x in (lx, rx):
        d.rounded_rectangle([x, 640, x + leg_w, 875], radius=26, fill=ORANGE, outline=OUTLINE, width=6)
    # paws: left paw (viewer left, nearest trail) is a big BLUE sock-paw
    # so the single clue reads at thumbnail size; right paw stays clean.
    d.rounded_rectangle([lx - 6, 790, lx + leg_w + 6, 895], radius=24, fill=BLUE, outline=OUTLINE, width=7)
    d.rounded_rectangle([rx - 6, 830, rx + leg_w + 6, 895], radius=24, fill=ORANGE_LIGHT, outline=OUTLINE, width=7)
    # toe lines on clean paw + white toe beans hint on blue paw
    for dx in (24, 48):
        d.line([(rx + dx, 845), (rx + dx, 882)], fill=OUTLINE, width=4)
    for dx in (20, 38, 54):
        d.line([(lx + dx, 852), (lx + dx, 884)], fill=BLUE_DARK, width=4)
    # gentle wavy paint edge where the blue sock meets the orange leg
    d.polygon([(lx + 2, 794), (lx + 18, 786), (lx + 32, 794), (lx + 46, 786),
               (lx + 62, 794), (lx + 62, 808), (lx + 2, 808)], fill=BLUE)
    # head: large circle, shifted slightly right (turned away from can on left)
    hx, hy, hr = cx + 25, 350, 175
    # ears
    d.polygon([(hx - 140, hy - 95), (hx - 165, hy - 205), (hx - 55, hy - 145)], fill=ORANGE, outline=OUTLINE, width=7)
    d.polygon([(hx + 140, hy - 95), (hx + 165, hy - 205), (hx + 55, hy - 145)], fill=ORANGE, outline=OUTLINE, width=7)
    d.polygon([(hx - 128, hy - 115), (hx - 142, hy - 175), (hx - 80, hy - 138)], fill=PINK)
    d.polygon([(hx + 128, hy - 115), (hx + 142, hy - 175), (hx + 80, hy - 138)], fill=PINK)
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=ORANGE, outline=OUTLINE, width=7)
    # forehead stripes
    for dx in (-40, 0, 40):
        d.line([(hx + dx, hy - 150), (hx + dx, hy - 105)], fill=ORANGE_DARK, width=11)
    # muzzle cream, pushed hard right to sell the 3/4 "looking away" turn
    d.ellipse([hx + 5, hy + 45, hx + 165, hy + 150], fill=CREAM)
    # HALF-OPEN innocent eyes (not asleep): white + pupil glancing far
    # right, heavy upper lids. Far eye narrower (perspective of the turn).
    # far (left) eye
    d.ellipse([hx - 88, hy - 28, hx - 28, hy + 30], fill=(255, 255, 255), outline=OUTLINE, width=5)
    d.ellipse([hx - 46, hy - 12, hx - 26, hy + 18], fill=OUTLINE)
    d.rectangle([hx - 90, hy - 30, hx - 26, hy - 6], fill=ORANGE)
    d.arc([hx - 88, hy - 28, hx - 28, hy + 30], start=180, end=360, fill=OUTLINE, width=7)
    # near (right) eye, bigger
    d.ellipse([hx + 52, hy - 32, hx + 128, hy + 34], fill=(255, 255, 255), outline=OUTLINE, width=5)
    d.ellipse([hx + 98, hy - 14, hx + 124, hy + 20], fill=OUTLINE)
    d.ellipse([hx + 106, hy - 8, hx + 114, hy + 0], fill=(255, 255, 255))
    d.rectangle([hx + 50, hy - 34, hx + 130, hy - 8], fill=ORANGE)
    d.arc([hx + 52, hy - 32, hx + 128, hy + 34], start=180, end=360, fill=OUTLINE, width=8)
    # raised innocent brows
    d.arc([hx - 85, hy - 62, hx - 30, hy - 30], start=200, end=330, fill=OUTLINE, width=6)
    d.arc([hx + 55, hy - 66, hx + 125, hy - 32], start=200, end=330, fill=OUTLINE, width=6)
    # nose + small smug mouth, shifted right with the muzzle
    d.polygon([(hx + 88, hy + 74), (hx + 118, hy + 74), (hx + 103, hy + 92)], fill=PINK, outline=OUTLINE, width=3)
    d.line([(hx + 103, hy + 92), (hx + 103, hy + 106)], fill=OUTLINE, width=4)
    d.arc([hx + 103, hy + 92, hx + 138, hy + 122], start=300, end=90, fill=OUTLINE, width=4)
    d.arc([hx + 68, hy + 92, hx + 103, hy + 122], start=90, end=240, fill=OUTLINE, width=4)
    # whiskers: long ones sweep right (direction of gaze), short on far side
    for dy in (78, 96, 114):
        d.line([(hx + 135, hy + dy), (hx + 220, hy + dy - 10)], fill=OUTLINE, width=4)
    for dy in (82, 98):
        d.line([(hx + 15, hy + dy), (hx - 55, hy + dy - 4)], fill=OUTLINE, width=4)
    # cheek stripes
    d.line([(hx - 150, hy + 30), (hx - 110, hy + 40)], fill=ORANGE_DARK, width=9)
    d.line([(hx + 140, hy + 30), (hx + 105, hy + 40)], fill=ORANGE_DARK, width=9)


def main():
    img = Image.new("RGB", (W, H), WALL_TOP)
    d = ImageDraw.Draw(img)
    draw_background(d)
    draw_paint_can_and_spill(d)
    draw_cat(d)
    # trail last: foreground prints stay fully visible, ending at blue paw
    n = draw_trail(d)
    assert n == 9, n
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_main = os.path.join(out_dir, "entry.png")
    img.save(out_main, format="PNG", optimize=True)
    here = os.path.dirname(os.path.abspath(__file__))
    out_local = os.path.join(here, "entry.png")
    try:
        img.save(out_local, format="PNG", optimize=True)
    except OSError:
        pass
    print(f"wrote {out_main} prints={n}")


if __name__ == "__main__":
    main()
