#!/usr/bin/env python3
"""Draw the Cutest Puppy.

A pure-stdlib (Python 3.13) program that draws one cute puppy with code --
circles, ellipses, polygons and arcs -- onto a canvas, supersampled for
smooth edges, and writes it as a PNG to /output/entry.png.

Fully deterministic: fixed geometry, fixed colours, no randomness, no
timestamps, no network. Running it twice writes byte-identical output.
"""

import math
import os
import struct
import zlib

# ---------------------------------------------------------------- canvas ----
W, H = 900, 900          # logical canvas size (final image size)
SS = 2                   # supersampling factor for smooth edges
SW, SH = W * SS, H * SS  # supersampled canvas size


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    """Blend two RGB colours."""
    return (int(lerp(c1[0], c2[0], t)), int(lerp(c1[1], c2[1], t)),
            int(lerp(c1[2], c2[2], t)))


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def span(self, y, x0, x1, col):
        """Fill a horizontal run of pixels on row y with col (RGB tuple)."""
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w - 1, x1)
        if x1 < x0:
            return
        base = (y * self.w + x0) * 3
        n = x1 - x0 + 1
        row = self.px
        r, g, b = col
        # Fill by repeating a 3-byte pattern.
        row[base:base + n * 3] = bytes((r, g, b)) * n

    def ellipse(self, cx, cy, rx, ry, col):
        """Filled ellipse, centre/radii given in supersampled pixels."""
        if rx <= 0 or ry <= 0:
            return
        y0 = max(0, int(math.floor(cy - ry)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry)))
        for y in range(y0, y1 + 1):
            dy = (y + 0.5 - cy) / ry
            if abs(dy) >= 1.0:
                continue
            dx = rx * math.sqrt(1.0 - dy * dy)
            self.span(y, int(math.ceil(cx - dx)), int(math.floor(cx + dx)), col)

    def circle(self, cx, cy, r, col):
        self.ellipse(cx, cy, r, r, col)

    def poly(self, pts, col):
        """Filled polygon (list of (x, y) in supersampled pixels)."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y0 = max(0, int(math.floor(min(ys))))
        y1 = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y0, y1 + 1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                x1, y1p = pts[i]
                x2, y2p = pts[(i + 1) % n]
                if (y1p <= yc < y2p) or (y2p <= yc < y1p):
                    t = (yc - y1p) / (y2p - y1p)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(y, int(math.ceil(xs[i])), int(math.floor(xs[i + 1])), col)

    def round_rect(self, x0, y0, x1, y1, r, col):
        """Filled rounded rectangle."""
        self.poly([(x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r),
                   (x1 - r, y1), (x0 + r, y1), (x0, y1 - r), (x0, y0 + r)], col)
        self.circle(x0 + r, y0 + r, r, col)
        self.circle(x1 - r, y0 + r, r, col)
        self.circle(x0 + r, y1 - r, r, col)
        self.circle(x1 - r, y1 - r, r, col)

    def disc_line(self, x0, y0, x1, y1, r, col):
        """Thick line drawn as a chain of discs (for curves and strokes)."""
        length = math.hypot(x1 - x0, y1 - y0)
        steps = max(1, int(length / (r * 0.6)) + 1)
        for i in range(steps + 1):
            t = i / steps
            self.circle(lerp(x0, x1, t), lerp(y0, y1, t), r, col)

    def arc(self, cx, cy, r, a0, a1, width, col):
        """Arc stroke from angle a0 to a1 (radians), drawn as discs."""
        steps = max(8, int(abs(a1 - a0) * r / (width * 0.5)) + 1)
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            self.circle(cx + r * math.cos(a), cy + r * math.sin(a), width, col)


# Scale logical (900-space) coordinates into supersampled pixels.
def S(v):
    return v * SS


# ---------------------------------------------------------------- colours ---
CREAM_TOP = (255, 243, 224)
CREAM_BOT = (255, 214, 186)
DOT = (255, 228, 205)
FUR = (246, 201, 138)       # golden head fur
FUR_DARK = (224, 164, 92)   # shading / muzzle shadow
EAR = (176, 122, 63)        # floppy ear brown
EAR_DARK = (146, 96, 44)
EAR_INNER = (205, 150, 88)
OUTLINE = (122, 78, 32)     # warm dark brown outline
EYE = (43, 28, 18)
NOSE = (74, 42, 30)
NOSE_HI = (150, 90, 70)
TONGUE = (244, 130, 150)
TONGUE_DARK = (226, 96, 118)
BLUSH = (255, 170, 165)
WHITE = (255, 255, 255)
BOW = (214, 69, 92)
BOW_DARK = (178, 44, 66)
COLLAR = (214, 69, 92)
TAG = (255, 214, 110)
PAW = (246, 201, 138)


# ---------------------------------------------------------------- drawing ---
def draw_heart(cv, cx, cy, s, col):
    """Small heart from two circles and a triangle."""
    cv.circle(cx - s * 0.38, cy - s * 0.15, s * 0.42, col)
    cv.circle(cx + s * 0.38, cy - s * 0.15, s * 0.42, col)
    cv.poly([(cx - s * 0.72, cy - s * 0.05), (cx + s * 0.72, cy - s * 0.05),
             (cx, cy + s * 0.85)], col)


def draw_pawprint(cv, cx, cy, s, col):
    """Tiny paw print: one big pad + three toes."""
    cv.ellipse(cx, cy + s * 0.28, s * 0.42, s * 0.32, col)
    cv.circle(cx - s * 0.42, cy - s * 0.18, s * 0.20, col)
    cv.circle(cx, cy - s * 0.32, s * 0.20, col)
    cv.circle(cx + s * 0.42, cy - s * 0.18, s * 0.20, col)


def draw_background(cv):
    # Vertical gradient, warm cream to soft peach.
    for y in range(SH):
        t = y / (SH - 1)
        col = mix(CREAM_TOP, CREAM_BOT, t)
        cv.span(y, 0, SW - 1, col)
    # Faint polka dots.
    dots = [(120, 130, 26), (780, 110, 30), (90, 470, 22), (820, 430, 26),
            (180, 760, 28), (760, 780, 24), (450, 90, 18), (60, 250, 14),
            (850, 640, 16), (330, 830, 16), (620, 850, 14)]
    for x, y, r in dots:
        cv.circle(S(x), S(y), S(r), DOT)
    # Soft glow behind the puppy.
    for i in range(14):
        r = S(430 - i * 12)
        t = i / 13.0
        cv.circle(S(450), S(470), r, mix((255, 236, 205), CREAM_BOT, t * 0.4))
    # Floating hearts and paw prints.
    draw_heart(cv, S(140), S(250), S(26), (255, 190, 196))
    draw_heart(cv, S(772), S(300), S(20), (255, 190, 196))
    draw_heart(cv, S(800), S(660), S(24), (255, 205, 205))
    draw_heart(cv, S(105), S(640), S(18), (255, 205, 205))
    draw_pawprint(cv, S(690), S(120), S(22), (240, 190, 150))
    draw_pawprint(cv, S(200), S(120), S(18), (240, 190, 150))


def draw_ears(cv):
    # Floppy ears hang IN FRONT of the head's sides, wide and long so they
    # read clearly at first glance. Left ear: big rounded teardrop.
    cv.poly([(S(306), S(252)), (S(206), S(288)), (S(156), S(398)),
             (S(150), S(540)), (S(186), S(630)), (S(256), S(656)),
             (S(302), S(600)), (S(296), S(480)), (S(290), S(360))], EAR)
    cv.ellipse(S(228), S(500), S(48), S(118), EAR)
    cv.ellipse(S(226), S(508), S(28), S(82), EAR_INNER)
    # Right ear, mirrored.
    cv.poly([(S(594), S(252)), (S(694), S(288)), (S(744), S(398)),
             (S(750), S(540)), (S(714), S(630)), (S(644), S(656)),
             (S(598), S(600)), (S(604), S(480)), (S(610), S(360))], EAR)
    cv.ellipse(S(672), S(500), S(48), S(118), EAR)
    cv.ellipse(S(674), S(508), S(28), S(82), EAR_INNER)


def draw_head(cv):
    # Head: big soft circle. A slightly larger dark ellipse underneath gives
    # a clean outline that hugs the head instead of a floating ring.
    cv.ellipse(S(450), S(452), S(258), S(242), OUTLINE)
    cv.ellipse(S(450), S(452), S(250), S(234), FUR)
    # Forehead highlight patch (lighter fur).
    cv.ellipse(S(450), S(300), S(120), S(62), (250, 216, 160))
    # Soft fur tuft on top of the head: two overlapping light ellipses.
    cv.ellipse(S(436), S(224), S(30), S(22), (250, 216, 160))
    cv.ellipse(S(466), S(222), S(26), S(20), (250, 216, 160))


def draw_eyes(cv):
    for cx in (342, 558):
        # Eye white sparkle area is skipped: big dark glossy eyes.
        cv.circle(S(cx), S(408), S(46), EYE)
        cv.circle(S(cx), S(408), S(46), EYE)
        # Big white highlight (top-left) and small one (bottom-right).
        cv.circle(S(cx - 16), S(392), S(16), WHITE)
        cv.circle(S(cx + 18), S(424), S(7), WHITE)
        # Tiny eyelashes.
        cv.disc_line(S(cx - 34), S(368), S(cx - 46), S(352), S(4), EYE)
        cv.disc_line(S(cx + 34), S(368), S(cx + 46), S(352), S(4), EYE)
    # Eyebrows: gentle arcs above the eyes.
    cv.arc(S(342), S(352), S(52), math.radians(205), math.radians(335), S(6), OUTLINE)
    cv.arc(S(558), S(352), S(52), math.radians(205), math.radians(335), S(6), OUTLINE)


def draw_muzzle(cv):
    # Cream muzzle patch.
    cv.ellipse(S(450), S(540), S(150), S(96), (252, 228, 178))
    # Nose: big soft rounded triangle.
    cv.poly([(S(404), S(486)), (S(496), S(486)), (S(470), S(534)),
             (S(450), S(542)), (S(430), S(534))], NOSE)
    cv.ellipse(S(450), S(500), S(46), S(20), NOSE)
    cv.ellipse(S(432), S(494), S(14), S(8), NOSE_HI)
    # Smile: two curves from the nose down and out.
    cv.arc(S(412), S(540), S(46), math.radians(20), math.radians(150), S(5), OUTLINE)
    cv.arc(S(488), S(540), S(46), math.radians(30), math.radians(160), S(5), OUTLINE)
    # Tongue: a wide rounded shape hanging out below the smile.
    cv.round_rect(S(410), S(556), S(490), S(620), S(18), TONGUE)
    cv.ellipse(S(450), S(622), S(42), S(50), TONGUE)
    cv.disc_line(S(450), S(600), S(450), S(652), S(4), TONGUE_DARK)
    # Blush cheeks.
    cv.ellipse(S(288), S(528), S(34), S(20), BLUSH)
    cv.ellipse(S(612), S(528), S(34), S(20), BLUSH)


def draw_body(cv):
    # Chest / shoulders peeking in at the bottom.
    cv.ellipse(S(450), S(880), S(300), S(150), FUR)
    cv.ellipse(S(450), S(820), S(210), S(80), (250, 216, 160))
    # Red collar: an elliptical arc hugging the chest's top edge, just under
    # the chin, with a gold tag hanging from its centre.
    for i in range(121):
        t = math.radians(200 + 140 * i / 120)
        cv.circle(S(450) + S(280) * math.cos(t), S(880) + S(130) * math.sin(t),
                  S(15), COLLAR)
    cv.circle(S(450), S(776), S(26), TAG)
    cv.circle(S(450), S(776), S(18), (255, 232, 150))
    cv.disc_line(S(450), S(764), S(450), S(788), S(3), (200, 150, 40))
    # Front paws at the bottom corners of the chest.
    for cx in (300, 600):
        cv.ellipse(S(cx), S(872), S(92), S(56), FUR)
        cv.ellipse(S(cx), S(856), S(80), S(40), (252, 228, 178))
        for dx in (-28, 0, 28):
            cv.disc_line(S(cx + dx), S(856), S(cx + dx), S(880), S(3), OUTLINE)


def draw_bow(cv):
    # Little red bow on the right ear.
    bx, by = S(700), S(268)
    cv.poly([(bx, by), (bx - S(52), by - S(30)), (bx - S(52), by + S(30))], BOW)
    cv.poly([(bx, by), (bx + S(52), by - S(30)), (bx + S(52), by + S(30))], BOW)
    cv.circle(bx, by, S(14), BOW_DARK)
    cv.circle(bx, by, S(8), (255, 140, 160))


def render():
    cv = Canvas(SW, SH)
    draw_background(cv)
    draw_head(cv)
    draw_ears(cv)   # floppy ears hang in front of the head's sides
    draw_eyes(cv)
    draw_muzzle(cv)
    draw_body(cv)
    draw_bow(cv)
    return cv


# ------------------------------------------------------------------ png ------
def encode_png(rgb, w, h):
    """Encode raw RGB bytes as a PNG (filter 0, fixed zlib level)."""
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return c

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def downsample(cv):
    """Box-average the supersampled canvas down to W x H."""
    out = bytearray(W * H * 3)
    src = cv.px
    for y in range(H):
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * SW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += src[i]
                    g += src[i + 1]
                    b += src[i + 2]
            n = SS * SS
            o = (y * W + x) * 3
            out[o] = r // n
            out[o + 1] = g // n
            out[o + 2] = b // n
    return bytes(out)


def main():
    out_path = os.environ.get("PUPPY_OUT", "/output/entry.png")
    cv = render()
    rgb = downsample(cv)
    png = encode_png(rgb, W, H)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(png)
    print(f"wrote {out_path}: {len(png)} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
