#!/usr/bin/env python3
"""Cat Crime Scene: Wordless Comedy — make.fun bounty entry.

Renders one wordless comic illustration to /output/entry.png:
a proud ginger cat sits upright beside an overturned flowerpot,
soil spilled everywhere, paw prints marching from the mess to the
cat's paws, and a leaf stuck on the cat's head. No text anywhere —
the joke reads purely from the picture.

Pure Python standard library only (zlib/struct PNG encoding by hand).
Canvas is 1024x1024, rendered at 2x supersampling and downsampled
for smooth edges.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024
SS = 2                      # supersampling factor
IW, IH = W * SS, H * SS
OUT = "/output/entry.png"

# ---------------------------------------------------------------- palette
WALL_TOP = (248, 235, 203)
WALL_BOT = (239, 214, 164)
FLOOR = (201, 154, 99)
FLOOR_DARK = (168, 123, 74)
FLOOR_LIGHT = (217, 177, 131)
BASEBOARD = (239, 224, 184)
BASEBOARD_LINE = (201, 174, 122)
GLOW = (251, 233, 184)
BEAM = (255, 243, 196)
POT = (201, 106, 59)
POT_DARK = (168, 78, 38)
POT_RIM = (224, 122, 69)
SOIL = (91, 58, 32)
SOIL_LIGHT = (122, 82, 48)
SOIL_DARK = (66, 40, 20)
LEAF = (78, 154, 63)
LEAF_DARK = (53, 112, 44)
LEAF_LIGHT = (124, 193, 99)
FLOWER = (232, 120, 150)
FLOWER_DARK = (198, 84, 116)
CAT = (232, 145, 58)
CAT_DARK = (201, 111, 30)
CAT_CREAM = (248, 205, 139)
CAT_LIGHT = (246, 178, 102)
PINK = (232, 122, 122)
PINK_INNER = (242, 160, 160)
OUTLINE = (62, 42, 23)
EYE_WHITE = (255, 252, 245)
PUPIL = (43, 26, 16)
SHADOW = (60, 40, 20)


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def blend(dst, src, alpha):
    return tuple(int(round(dst[i] * (1 - alpha) + src[i] * alpha))
                 for i in range(3))


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self):
        self.buf = bytearray(IW * IH * 3)

    def _idx(self, x, y):
        return (y * IW + x) * 3

    def set(self, x, y, color, alpha=1.0):
        if 0 <= x < IW and 0 <= y < IH:
            i = self._idx(x, y)
            if alpha >= 1.0:
                self.buf[i:i + 3] = bytes(color)
            else:
                self.buf[i] = int(round(self.buf[i] * (1 - alpha) + color[0] * alpha))
                self.buf[i + 1] = int(round(self.buf[i + 1] * (1 - alpha) + color[1] * alpha))
                self.buf[i + 2] = int(round(self.buf[i + 2] * (1 - alpha) + color[2] * alpha))

    def fill_rect(self, x0, y0, x1, y1, color, alpha=1.0):
        x0, y0 = max(0, int(x0)), max(0, int(y0))
        x1, y1 = min(IW, int(x1)), min(IH, int(y1))
        for y in range(y0, y1):
            for x in range(x0, x1):
                self.set(x, y, color, alpha)

    def vgrad(self, y0, y1, top, bot):
        for y in range(max(0, int(y0)), min(IH, int(y1))):
            t = (y - y0) / max(1, (y1 - y0))
            c = lerp(top, bot, t)
            self.fill_rect(0, y, IW, y + 1, c)

    def fill_poly(self, pts, color, alpha=1.0):
        """Scanline fill of a polygon given in supersampled coords."""
        if len(pts) < 3:
            return
        edges = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if y0 == y1:
                continue
            edges.append((x0, y0, x1, y1))
        if not edges:
            return
        ymin = max(0, int(math.floor(min(p[1] for p in pts))))
        ymax = min(IH - 1, int(math.ceil(max(p[1] for p in pts))))
        for y in range(ymin, ymax + 1):
            xs = []
            yc = y + 0.5
            for (x0, y0, x1, y1) in edges:
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    t = (yc - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa, xb = int(math.ceil(xs[k])), int(math.floor(xs[k + 1]))
                for x in range(max(0, xa), min(IW - 1, xb) + 1):
                    self.set(x, y, color, alpha)

    def ellipse_pts(self, cx, cy, rx, ry, rot=0.0, n=72):
        pts = []
        cr, sr = math.cos(rot), math.sin(rot)
        for i in range(n):
            a = 2 * math.pi * i / n
            ex, ey = rx * math.cos(a), ry * math.sin(a)
            pts.append((cx + ex * cr - ey * sr, cy + ex * sr + ey * cr))
        return pts

    def fill_ellipse(self, cx, cy, rx, ry, color, rot=0.0, alpha=1.0):
        self.fill_poly(self.ellipse_pts(cx, cy, rx, ry, rot), color, alpha)

    def fill_circle(self, cx, cy, r, color, alpha=1.0):
        self.fill_ellipse(cx, cy, r, r, color, alpha=alpha)

    def outline_ellipse(self, cx, cy, rx, ry, color, width, rot=0.0):
        pts = self.ellipse_pts(cx, cy, rx, ry, rot, n=96)
        self.polyline(pts, color, width, closed=True)

    def polyline(self, pts, color, width, closed=False):
        seq = list(pts) + ([pts[0]] if closed else [])
        r = width / 2.0
        for i in range(len(seq) - 1):
            self.thick_line(seq[i], seq[i + 1], color, width)
        for p in seq:
            self.fill_circle(p[0], p[1], r, color)

    def thick_line(self, p0, p1, color, width, alpha=1.0):
        x0, y0 = p0
        x1, y1 = p1
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        if length < 0.001:
            self.fill_circle(x0, y0, width / 2, color, alpha)
            return
        nx, ny = -dy / length * width / 2, dx / length * width / 2
        self.fill_poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                        (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)],
                       color, alpha)
        self.fill_circle(x0, y0, width / 2, color, alpha)
        self.fill_circle(x1, y1, width / 2, color, alpha)

    def bezier(self, p0, p1, p2, p3, steps=40):
        pts = []
        for i in range(steps + 1):
            t = i / steps
            mt = 1 - t
            x = (mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0]
                 + 3 * mt * t * t * p2[0] + t ** 3 * p3[0])
            y = (mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1]
                 + 3 * mt * t * t * p2[1] + t ** 3 * p3[1])
            pts.append((x, y))
        return pts

    def leaf(self, cx, cy, length, width, angle, color, vein=True):
        """A pointed leaf: two quadratic arcs meeting at tip and stem."""
        dx, dy = math.cos(angle), math.sin(angle)
        px, py = -dy, dx
        tip = (cx + dx * length, cy + dy * length)
        base = (cx - dx * length * 0.25, cy - dy * length * 0.25)
        left = (cx + px * width, cy + py * width)
        right = (cx - px * width, cy - py * width)
        ctrl_l = (cx + dx * length * 0.45 + px * width * 1.15,
                  cy + dy * length * 0.45 + py * width * 1.15)
        ctrl_r = (cx + dx * length * 0.45 - px * width * 1.15,
                  cy + dy * length * 0.45 - py * width * 1.15)
        pts = [base]
        for i in range(1, 13):
            t = i / 12
            mt = 1 - t
            pts.append((mt * mt * base[0] + 2 * mt * t * ctrl_l[0] + t * t * tip[0],
                        mt * mt * base[1] + 2 * mt * t * ctrl_l[1] + t * t * tip[1]))
        for i in range(1, 13):
            t = i / 12
            mt = 1 - t
            pts.append((mt * mt * tip[0] + 2 * mt * t * ctrl_r[0] + t * t * base[0],
                        mt * mt * tip[1] + 2 * mt * t * ctrl_r[1] + t * t * base[1]))
        self.fill_poly(pts, color)
        if vein:
            self.thick_line(base, tip, LEAF_DARK, 3 * SS)

    def downsample_png(self):
        """Average each SSxSS block into one pixel, emit PNG bytes."""
        raw = bytearray()
        for y in range(H):
            raw.append(0)  # filter: none
            for x in range(W):
                r = g = b = 0
                for dy in range(SS):
                    base = ((y * SS + dy) * IW + x * SS) * 3
                    for dx in range(SS):
                        i = base + dx * 3
                        r += self.buf[i]
                        g += self.buf[i + 1]
                        b += self.buf[i + 2]
                n = SS * SS
                raw += bytes((r // n, g // n, b // n))
        def chunk(tag, data):
            c = struct.pack(">I", len(data)) + tag + data
            return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                + chunk(b"IEND", b""))


# coordinates below are in 1024-space; multiply by SS for the canvas
def S(v):
    return v * SS


# ---------------------------------------------------------------- scene
def draw_background(cv):
    # wall with a soft vertical gradient
    cv.vgrad(0, S(672), WALL_TOP, WALL_BOT)
    # warm glow behind the cat, so the eye lands on it first
    for i, (rx, ry, a) in enumerate([(330, 330, 0.38), (260, 260, 0.34),
                                     (190, 190, 0.32)]):
        cv.fill_ellipse(S(700), S(560), S(rx), S(ry), GLOW, alpha=a)
    # soft sunbeam from the top-left window light
    cv.fill_poly([(S(0), S(0)), (S(430), S(0)), (S(190), S(672)), (S(0), S(672))],
                 BEAM, alpha=0.24)
    # floor
    cv.fill_rect(0, S(672), IW, IH, FLOOR)
    for i in range(5):
        y = 672 + i * 70
        cv.fill_rect(0, S(y), IW, S(y) + 3, FLOOR_DARK, alpha=0.55)
        cv.fill_rect(0, S(y) + 3, IW, S(y) + 7, FLOOR_LIGHT, alpha=0.35)
    # baseboard
    cv.fill_rect(0, S(640), IW, S(672), BASEBOARD)
    cv.fill_rect(0, S(640), IW, S(644), BASEBOARD_LINE, alpha=0.8)


def draw_shadow(cv, cx, cy, rx, ry, alpha=0.28):
    cv.fill_ellipse(S(cx), S(cy), S(rx), S(ry), SHADOW, alpha=alpha)


def draw_pot(cv):
    # overturned terracotta pot, lying on its side, rim pointing right
    draw_shadow(cv, 245, 880, 165, 20, alpha=0.25)
    # pot body: trapezoid rotated about its centre
    cx, cy = S(240), S(805)
    ang = math.radians(-14)
    cr, sr = math.cos(ang), math.sin(ang)

    def rot(px, py):
        return (cx + px * cr - py * sr, cy + px * sr + py * cr)

    body = [rot(-120, -70), rot(130, -92), rot(130, 92), rot(-120, 70)]
    cv.fill_poly(body, POT_DARK)                       # outline edge
    inner = [rot(-112, -61), rot(122, -82), rot(122, 82), rot(-112, 61)]
    cv.fill_poly(inner, POT)
    # base ring of the pot (the small foot, now on the left)
    foot = [rot(-120, -70), rot(-92, -63), rot(-92, 63), rot(-120, 70)]
    cv.fill_poly(foot, POT_DARK)
    # rim: ellipse at the open end, soil visible inside
    rim_c = rot(130, 0)
    cv.fill_ellipse(rim_c[0], rim_c[1], S(30), S(95), POT_RIM, rot=ang)
    cv.fill_ellipse(rim_c[0], rim_c[1], S(20), S(76), SOIL_DARK, rot=ang)
    cv.fill_ellipse(rim_c[0] + S(4), rim_c[1], S(14), S(56), SOIL, rot=ang)
    # highlight stripe along the pot body
    hi = [rot(-102, -42), rot(116, -60), rot(116, -46), rot(-102, -30)]
    cv.fill_poly(hi, POT_RIM, alpha=0.55)


def draw_plant_and_soil(cv):
    # soil spill FIRST: a wide, lumpy mound pouring out of the rim toward the cat
    mound = [(360, 818), (392, 788), (428, 802), (455, 780), (488, 802),
             (520, 812), (552, 842), (600, 872), (578, 898), (510, 906),
             (445, 892), (385, 860)]
    cv.fill_poly([(S(x), S(y)) for x, y in mound], SOIL)
    # satellite blobs: soil flung further than the main mound
    cv.fill_circle(S(612), S(892), S(13), SOIL)
    cv.fill_circle(S(392), S(896), S(10), SOIL)
    for (x, y, r) in [(430, 818, 14), (480, 848, 18), (530, 865, 15),
                      (455, 875, 12), (505, 882, 10), (560, 880, 9)]:
        cv.fill_circle(S(x), S(y), S(r), SOIL_LIGHT, alpha=0.7)
    for (x, y, r) in [(445, 832, 6), (495, 862, 5), (540, 852, 6), (470, 892, 5)]:
        cv.fill_circle(S(x), S(y), S(r), SOIL_DARK, alpha=0.8)
    # plant leaves splayed out of the tipped pot, ON TOP of the soil
    ox, oy = 375, 800
    for (ang, ln, wd, col) in [(-0.55, 120, 26, LEAF), (-0.15, 150, 28, LEAF_LIGHT),
                               (0.25, 140, 26, LEAF), (0.62, 110, 24, LEAF_DARK),
                               (-0.95, 95, 22, LEAF_DARK), (0.95, 85, 20, LEAF_LIGHT)]:
        cv.leaf(S(ox), S(oy), S(ln), S(wd), ang, col)
    # a small pink flower that fell with the plant, clear of the cat
    fx, fy = 520, 900
    for k in range(5):
        a = 2 * math.pi * k / 5 - math.pi / 2
        cv.fill_ellipse(S(fx) + math.cos(a) * S(20), S(fy) + math.sin(a) * S(20),
                        S(17), S(17), FLOWER)
    cv.fill_circle(S(fx), S(fy), S(11), FLOWER_DARK)
    cv.thick_line((S(fx) - S(10), S(fy) + S(8)), (S(fx) - S(70), S(fy) + S(34)),
                  LEAF_DARK, S(5))
    # scattered soil dots and two fallen leaves on the floor
    for (x, y, r) in [(615, 905, 5), (630, 890, 4), (600, 918, 4), (350, 905, 5),
                      (320, 890, 4), (655, 920, 4)]:
        cv.fill_circle(S(x), S(y), S(r), SOIL, alpha=0.85)
    cv.leaf(S(330), S(915), S(34), S(12), 0.5, LEAF_DARK)
    cv.leaf(S(625), S(935), S(30), S(11), -0.4, LEAF)


def draw_paw_print(cv, cx, cy, angle, scale=1.0):
    """One little paw print: pad + three toes, rotated along the trail."""
    cr, sr = math.cos(angle), math.sin(angle)

    def pt(dx, dy):
        return (S(cx) + (dx * cr - dy * sr) * SS * scale,
                S(cy) + (dx * sr + dy * cr) * SS * scale)

    cv.fill_ellipse(pt(0, 4)[0], pt(0, 4)[1], S(10) * scale, S(8) * scale,
                    SOIL_DARK, rot=angle)
    for dx in (-9, 0, 9):
        p = pt(dx, -7)
        cv.fill_circle(p[0], p[1], S(5) * scale, SOIL_DARK)


def draw_paw_trail(cv):
    # the smoking gun: muddy paw prints march from the spill to the cat,
    # alternating left/right like a real walking gait so the trail reads
    # clearly at a glance, ending right at the cat's front paws
    for (x, y, a, s) in [(462, 906, 0.15, 1.15), (520, 924, 0.05, 1.2),
                         (578, 906, -0.1, 1.2), (632, 924, 0.1, 1.2),
                         (682, 910, 0.0, 1.25)]:
        draw_paw_print(cv, x, y, a, s)


# ---------------------------------------------------------------- the cat
def draw_cat(cv):
    draw_shadow(cv, 700, 936, 195, 26, alpha=0.30)

    # tail: curled around the base, drawn behind the body
    tail_pts = cv.bezier((S(838), S(830)), (S(880), S(920)), (S(760), S(955)),
                         (S(585), S(925)), steps=48)
    cv.polyline(tail_pts, OUTLINE, S(40))
    tail_pts2 = cv.bezier((S(838), S(830)), (S(878), S(916)), (S(760), S(948)),
                          (S(592), S(922)), steps=48)
    cv.polyline(tail_pts2, CAT, S(30))
    # tail tip in cream
    cv.fill_circle(S(592), S(922), S(15), CAT_CREAM)

    # body: big sitting loaf, chest puffed out proudly
    cv.fill_ellipse(S(700), S(745), S(158), S(200), OUTLINE)
    cv.fill_ellipse(S(700), S(745), S(150), S(192), CAT)
    cv.fill_ellipse(S(700), S(775), S(96), S(148), CAT_CREAM)
    # back stripes
    for (x, y, a) in [(575, 640, 0.5), (565, 700, 0.35), (570, 760, 0.2),
                      (825, 640, -0.5), (835, 700, -0.35), (830, 760, -0.2)]:
        cv.thick_line((S(x), S(y)), (S(x) + math.cos(a) * S(34),
                                      S(y) + math.sin(a) * S(34)),
                      CAT_DARK, S(11))

    # ears (behind the head circle)
    for (base_l, tip, base_r, inner) in [
            ((598, 368), (636, 246), (684, 352), ((624, 340), (640, 276), (664, 336))),
            ((802, 368), (764, 246), (716, 352), ((776, 340), (760, 276), (736, 336)))]:
        cv.fill_poly([(S(x), S(y)) for x, y in (base_l, tip, base_r)], OUTLINE)
        cv.fill_poly([(S(x), S(y)) for x, y in
                      ((base_l[0] + 12, base_l[1] - 4), (tip[0], tip[1] + 14),
                       (base_r[0] - 12, base_r[1] - 4))], CAT)
        cv.fill_poly([(S(x), S(y)) for x, y in inner], PINK_INNER)

    # head
    cv.fill_circle(S(700), S(425), S(126), OUTLINE)
    cv.fill_circle(S(700), S(425), S(118), CAT)
    # forehead stripes
    for x in (668, 700, 732):
        cv.thick_line((S(x), S(322)), (S(x), S(352)), CAT_DARK, S(10))
    # cheek blush
    cv.fill_ellipse(S(618), S(498), S(26), S(16), PINK, alpha=0.35)
    cv.fill_ellipse(S(782), S(498), S(26), S(16), PINK, alpha=0.35)

    # big round innocent eyes, pupils lifted high: "who, me?"
    for ex in (652, 748):
        cv.fill_circle(S(ex), S(415), S(39), OUTLINE)
        cv.fill_circle(S(ex), S(415), S(35), EYE_WHITE)
        cv.fill_circle(S(ex), S(408), S(17), PUPIL)
        cv.fill_circle(S(ex) - S(6), S(401), S(6), EYE_WHITE)

    # nose + little mouth
    cv.fill_poly([(S(684), S(466)), (S(716), S(466)), (S(700), S(490))], OUTLINE)
    cv.fill_poly([(S(687), S(468)), (S(713), S(468)), (S(700), S(486))], PINK)
    cv.polyline([(S(700), S(488)), (S(691), S(504)), (S(680), S(500))],
                OUTLINE, S(5))
    cv.polyline([(S(700), S(488)), (S(709), S(504)), (S(720), S(500))],
                OUTLINE, S(5))

    # whiskers
    for (x0, y0, x1, y1) in [(604, 468, 522, 446), (604, 482, 524, 484),
                             (604, 496, 532, 516),
                             (796, 468, 878, 446), (796, 482, 876, 484),
                             (796, 496, 868, 516)]:
        cv.thick_line((S(x0), S(y0)), (S(x1), S(y1)), OUTLINE, S(4), alpha=0.75)

    # the evidence: a leaf stuck on the cat's head
    cv.leaf(S(752), S(322), S(52), S(18), -0.75, LEAF_LIGHT)
    cv.fill_circle(S(700), S(315), S(4), SOIL, alpha=0.8)

    # front paws, one still muddy from the crime
    for px in (640, 760):
        cv.fill_ellipse(S(px), S(908), S(48), S(34), OUTLINE)
        cv.fill_ellipse(S(px), S(908), S(42), S(28), CAT_CREAM)
        cv.thick_line((S(px) - S(12), S(898)), (S(px) - S(12), S(920)),
                      CAT_DARK, S(4), alpha=0.7)
        cv.thick_line((S(px) + S(12), S(898)), (S(px) + S(12), S(920)),
                      CAT_DARK, S(4), alpha=0.7)
    for (x, y, r) in [(622, 900, 6), (636, 912, 5), (652, 898, 4)]:
        cv.fill_circle(S(x), S(y), S(r), SOIL, alpha=0.85)


# ---------------------------------------------------------------- main
def main():
    cv = Canvas()
    draw_background(cv)
    draw_pot(cv)
    draw_plant_and_soil(cv)
    draw_paw_trail(cv)
    draw_cat(cv)
    data = cv.downsample_png()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(data)
    # This VM's umask is 007, so the file would land mode 0660; the
    # grader reads the output as a different user, so make it
    # world-readable (0644) right after writing.
    os.chmod(OUT, 0o644)
    print(f"wrote {OUT}: {len(data)} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
