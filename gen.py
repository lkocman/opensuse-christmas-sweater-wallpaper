#!/usr/bin/env python3
"""Ugly-sweater pixel wallpaper generator (openSUSE). Writes opensuse-christmas-{sweater,lcp,kudos}.svg (3840x2160)."""
import os
import random
import re
import xml.etree.ElementTree as ET

W, H = 384, 216          # grid cells
CELL = 10                # px per cell -> 3840x2160

PALETTES = {
    "sweater": dict(
        bg="#3d6b2e", mint="#8fd6a3", mint2="#c5ecd0", white="#f4f4ef",
        orange="#f2875a", blue="#3f6fd6", dark="#2b2b2b", eye="#3a4a40",
        accent="#f2875a",
    ),
    "lcp": dict(
        bg="#301a14", mint="#42cd42", mint2="#20caa3", white="#fff8ee",
        orange="#f68946", blue="#00c8ff", dark="#b8aeab", eye="#301a14",
        accent="#ff5b45", yellow="#d4cb1b", purple="#a498ff",
    ),
    # openSUSE Kudos winter theme: frost = 70% Butterfly Blue + 30% Plum Purple,
    # background = 40% frost on black, fading to the 30% footer mix
    "kudos": dict(
        bg="#144a66", bg2="#0f384d", mint="#9be4ff", mint2="#00c8ff", white="#fff8ee",
        orange="#a498ff", blue="#00c8ff", dark="#06121a", eye="#0f384d",
        accent="#00c8ff", purple="#a498ff", green="#42cd42", red="#ff5b45",
        # Radish Red fair-isle borders
        zig="#ff5b45", bdot_a="#ff5b45", bdot_b="#fff8ee", bdia_a="#fff8ee", bdia_b="#00c8ff",
    ),
}

# ---------------------------------------------------------------- sprites
CHAM = [  # small chameleon facing right (traced from the sweater); W eye, E pupil
    ".....#####........",
    "....#######.####..",
    "..###############.",
    ".#############WWW#",
    "###...########WEW#",
    "##.###.#######WWW#",
    "##.#.#.###########",
    ".##.##.#....#.....",
    "..###..##..##.....",
]


def make_big():
    """Big fair-isle chameleon: the small one doubled, rounded, knitted."""
    sm = CHAM
    sh, sw = len(sm), len(sm[0])
    filled = lambda x, y: 0 <= y < sh and 0 <= x < sw and sm[y][x] != "."
    g = [["." for _ in range(sw * 2)] for _ in range(sh * 2)]
    for sy in range(sh):                     # legs (sx > 6 on rows 7-8) drawn below
        for sx in range(sw):
            if not filled(sx, sy) or (sy >= 7 and sx > 6):
                continue
            for dy in (0, 1):
                for dx in (0, 1):
                    g[2 * sy + dy][2 * sx + dx] = "#"
            for dx in (-1, 1):               # round convex corners
                for dy in (-1, 1):
                    if not (filled(sx + dx, sy) or filled(sx, sy + dy) or filled(sx + dx, sy + dy)):
                        g[2 * sy + (dy > 0)][2 * sx + (dx > 0)] = "."
    # legs: back leg with foot forward, front leg block with foot forward
    for y in range(14, 18):
        for x in (14, 15, 23, 24, 25):
            g[y][x] = "#"
    for y in (16, 17):
        for x in (16, 17, 26, 27):
            g[y][x] = "#"
    # eye: octagonal white with 2x2 pupil
    for y in range(6, 12):
        for x in range(28, 34):
            g[y][x] = "E"
    for x, y in ((28, 6), (33, 6), (28, 11), (33, 11)):
        g[y][x] = "#"
    for y in (8, 9):
        for x in (30, 31):
            g[y][x] = "K"
    # knit body: left band, collar, belly band and diamond motifs
    def body(x, y):
        sx, sy = x // 2, y // 2
        return g[y][x] == "#" and (sy <= 3 and sx <= 12 or 4 <= sy <= 6 and 7 <= sx <= 12)
    for y in range(1, 14):
        collar = 21 + (y * 4) // 13
        xs = [x for x in range(collar) if body(x, y)]
        for i, x in enumerate(xs):
            if i < 2 and 2 <= y <= 9 or y == 13:
                g[y][x] = "W"
                continue
            mx, my = x % 6, y % 6
            ring = lambda cx, cy: abs(mx - cx) + abs(my - cy) == 1
            if ring(0, 0) or ring(3, 3) or ring(6, 0) or ring(0, 6) or ring(6, 6) or (mx, my) in ((3, 0), (0, 3)):
                g[y][x] = "W"
        for x in (collar, collar + 1):
            if g[y][x] == "#":
                g[y][x] = "W"
    return ["".join(r) for r in g]


BIG = make_big()


def with_scarf(rows, cells):
    """Wrap a red/white striped scarf (kudos winter Geeko) over the given cells."""
    g = [list(r) for r in rows]
    for x, y, c in cells:
        if 0 <= y < len(g) and 0 <= x < len(g[0]):
            g[y][x] = c
    return ["".join(r) for r in g]


CHAM_SCARF = with_scarf(CHAM, [(x, y, "R" if (x + y) % 2 == 0 else "S")
                               for y in range(2, 7) for x in (11, 12)]
                        + [(10, 7, "R"), (10, 8, "S")])


def _big_scarf():
    cells = []
    for y in range(1, 14):
        c0 = 21 + (y * 4) // 13
        for x in range(c0 - 1, c0 + 3):
            if BIG[y][x] != ".":
                cells.append((x, y, "R" if ((y + x - c0) // 2) % 2 == 0 else "S"))
    for y in range(13, 18):                     # hanging end with fringe
        for x in (20, 21):
            c = "R" if (y // 2) % 2 == 0 else "S"
            if y == 17 and x == 21:
                c = "."
            cells.append((x, y, c))
    return with_scarf(BIG, cells)


BIG_SCARF = _big_scarf()

SNOWMAN = [
    "....KKK....",
    "....KKK....",
    "....BBB....",
    "..KKKKKKK..",
    "...WWWWW...",
    "...WKWKW...",
    "...WWWOOO..",
    "...WWWWW...",
    "..BBBBBBB..",
    "..WWWBBWW..",
    ".WWWWBWWWW.",
    ".WWWWKWWWW.",
    ".WWWWWWWWW.",
    ".WWWWKWWWW.",
    "..WWWWWWW..",
    "...WWWWW...",
]

PENGUIN = [
    "....W....",
    "...BBB...",
    "..BBBBB..",
    "..WWWWW..",
    ".KKKKKKK.",
    ".KWWKWWK.",
    ".KWKOKWK.",
    "KKWWOWWKK",
    "KKWWWWWKK",
    "KWWWWWWWK",
    "KWWWWWWWK",
    ".KWWWWWK.",
    "OOO...OOO",
]

HERE = os.path.dirname(os.path.abspath(__file__))


def kudos_heart_symbol():
    """The vector heart + chameleon tail + snow cap from the openSUSE Kudos
    winter logo (assets/kudos-heart.svg), as a reusable <symbol>."""
    root = ET.parse(os.path.join(HERE, "assets", "kudos-heart.svg")).getroot()
    svgns = "{http://www.w3.org/2000/svg}"

    def clean(e):
        for k in list(e.attrib):
            if k.startswith("{") and "xlink" not in k:
                del e.attrib[k]
            elif "xlink" in k:          # keep href and xlink:href for old renderers
                e.attrib["href"] = e.attrib.pop(k)
        if e.get("id"):
            e.set("id", "kh-" + e.get("id"))
        for k, v in list(e.attrib.items()):
            e.attrib[k] = re.sub(r"url\(#([^)]+)\)", r"url(#kh-\1)", v)
            if k == "href" and v.startswith("#"):
                e.attrib[k] = "#kh-" + v[1:]
                e.attrib["xlink:href"] = e.attrib[k]
        for c in list(e):
            if not c.tag.startswith(svgns):
                e.remove(c)
            else:
                clean(c)

    clean(root)
    inner = "".join(ET.tostring(c, encoding="unicode") for c in root)
    inner = inner.replace("ns0:", "").replace(' xmlns:ns0="http://www.w3.org/2000/svg"', "")
    return (f'<symbol id="kudos-heart" viewBox="{KH_BOX[0]} {KH_BOX[1]} {KH_BOX[2]} {KH_BOX[3]}" '
            f'style="shape-rendering:geometricPrecision">{inner}</symbol>')


KH_BOX = (30.7, 35.5, 411.7, 364.5)     # bbox of heart+tail in logo coords
KH_W = 26                                 # width in grid cells
KH_H = KH_W * KH_BOX[3] / KH_BOX[2]
KH_CX = 0.59                              # heart centre (without tail) as fraction of width



SPARK = [  # small kudos snowflake
    "B.B.B",
    ".BBB.",
    "BB.BB",
    ".BBB.",
    "B.B.B",
]

HEART = [
    ".O.O.",
    "OOOOO",
    ".OOO.",
    "..O..",
]

CROSS = [
    "O.O",
    ".O.",
    "O.O",
]

DIAMOND = [
    ".W.",
    "W.W",
    ".W.",
]


def mirror_quadrant(q):
    rows = [r + r[-2::-1] for r in q]
    return rows + rows[-2::-1]


# bold Nordic star (upper-left quadrant incl. centre row/col), 15x15
STAR = mirror_quadrant([
    "......M",
    ".MM..MM",
    ".M.M.MM",
    "..MMM.M",
    "...MM..",
    ".MM....",
    "MMMM..M",
])

# thin snowflake 13x13
THIN = mirror_quadrant([
    "......W",
    "....W.W",
    ".....WW",
    ".W....W",
    "..W.W.W",
    "...W.WW",
    "WWWWWW.",
])

FONT = {
    "o": [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###.", ".....", "....."],
    "p": [".....", ".....", "####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "e": [".....", ".....", ".###.", "#...#", "#####", "#....", ".####", ".....", "....."],
    "n": [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#", ".....", "....."],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####.", ".....", "....."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.", ".....", "....."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####", ".....", "....."],
}


class Canvas:
    def __init__(self):
        self.px = {}
        self.uses = []          # (symbol id, x, y, w, h) vector overlays
        self.reserved = set()   # cells covered by overlays

    def use(self, sym, x, y, w, h):
        self.uses.append((sym, x, y, w, h))
        for yy in range(int(y), int(y + h) + 1):
            for xx in range(int(x), int(x + w) + 1):
                self.reserved.add((xx, yy))

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H and c:
            self.px[(x, y)] = c

    def sprite(self, rows, x0, y0, cmap, scale=1, flip=False):
        for y, row in enumerate(rows):
            if flip:
                row = row[::-1]
            for x, ch in enumerate(row):
                c = cmap.get(ch)
                if not c:
                    continue
                for dy in range(scale):
                    for dx in range(scale):
                        self.set(x0 + x * scale + dx, y0 + y * scale + dy, c)

    def svg(self, bg, bg2=None, defs=""):
        out = [
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W*CELL}" height="{H*CELL}" '
            f'viewBox="0 0 {W} {H}" shape-rendering="crispEdges">',
        ]
        if bg2:
            defs += (f'<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">'
                     f'<stop offset="0" stop-color="{bg}"/><stop offset="1" stop-color="{bg2}"/>'
                     f'</linearGradient>')
            bg = "url(#bg)"
        if defs:
            out.append(f"<defs>{defs}</defs>")
        out.append(f'<rect width="{W}" height="{H}" fill="{bg}"/>')
        by_color = {}
        for y in range(H):
            x = 0
            while x < W:
                c = self.px.get((x, y))
                if c is None:
                    x += 1
                    continue
                x1 = x
                while self.px.get((x1 + 1, y)) == c:
                    x1 += 1
                by_color.setdefault(c, []).append(f"M{x} {y}h{x1-x+1}v1h-{x1-x+1}z")
                x = x1 + 1
        for c, parts in by_color.items():
            out.append(f'<path fill="{c}" d="{"".join(parts)}"/>')
        for sym, x, y, w, h in self.uses:
            out.append(f'<use href="#{sym}" xlink:href="#{sym}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"/>')
        out.append("</svg>")
        return "\n".join(out)


def build(p, variant):
    lcp, kudos = variant == "lcp", variant == "kudos"
    cv = Canvas()
    rnd = random.Random(42)
    confetti = [p["orange"], p["blue"]] + ([p["yellow"], p["purple"], p["accent"]] if lcp else [])
    if kudos:
        confetti = [p["blue"], p["purple"], p["white"]]

    # ---- fair-isle borders (top and bottom, mirrored)
    def border(y0, sign):
        def Y(o):
            return y0 + sign * o
        for x in range(W):
            if x % 3 == 0:
                cv.set(x, Y(1), p.get("bdot_a", p["orange"]) if (x // 3) % 2 else p.get("bdot_b", p["mint"]))
            # zigzag band
            t = x % 16
            tri = t if t <= 8 else 16 - t
            cv.set(x, Y(4 + tri), p.get("zig", p["white"]))
            cv.set(x, Y(4 + (8 - tri)), p.get("zig", p["white"]))
            if x % 3 == 1:
                cv.set(x, Y(15), p.get("bdot_a", p["orange"]) if (x // 3) % 2 == 0 else p.get("bdot_b", p["mint"]))
        for i, x in enumerate(range(0, W + 8, 8)):
            c = p.get("bdia_a", p["orange"]) if i % 2 else p.get("bdia_b", p["mint2"])
            cv.sprite(DIAMOND, x - 1, Y(8) - 1, {"W": c})
            cv.set(x, Y(8), p["white"] if i % 2 else p["orange"])

    border(0, 1)
    border(H - 1, -1)

    # ---- confetti (tiny 2-3 pixel shapes)
    shapes = [[(0, 0), (1, 0), (1, 1)], [(0, 0), (0, 1), (1, 1)], [(0, 0), (1, 0)], [(0, 1), (1, 0), (2, 1)]]
    for band_y in (19, H - 23):
        for x in range(4, W, 14):
            c = confetti[rnd.randrange(len(confetti))]
            for dx, dy in shapes[rnd.randrange(len(shapes))]:
                cv.set(x + rnd.randrange(4) + dx, band_y + rnd.randrange(3) + dy, c)

    cham = {"#": p["mint"], "W": p["white"], "E": p["eye"]}
    small = CHAM
    if kudos:
        cham.update(R=p["red"], S=p["white"])
        small = CHAM_SCARF

    # ---- small chameleon rows
    for i, x in enumerate(range(-6, W, 30)):
        cv.sprite(small, x, 26 + (i % 2) * 2, cham)
        cv.sprite(small, x + 12, H - 37 + ((i + 1) % 2) * 2, cham, flip=True)

    snowman = {"K": p["dark"] if not lcp else p["purple"], "B": p["blue"], "W": p["white"], "O": p["orange"]}
    penguin = {"K": {"lcp": "#140b08", "kudos": p["dark"]}.get(variant, "#222222"), "B": p["blue"], "W": p["white"], "O": p["orange"]}
    thin = {"W": p["white"]}
    star = {"M": p["mint2"] if not lcp else p["mint2"]}

    # ---- character rows
    row_a = 40
    row_b = H - 62
    items = ["snow", "thin", "peng", "thin", "snow", "thin", "peng", "thin", "snow", "thin", "peng", "thin"]
    step = W // len(items)
    for i, kind in enumerate(items):
        cx = i * step + step // 2
        for k, yb in enumerate((row_a, row_b)):
            kk = items[(i + 2 * k) % len(items)]
            jitter = ((i * 7 + k * 3) % 5) - 2
            if kk == "snow" and kudos:
                cv.use("kudos-heart", cx - round(KH_W * KH_CX), yb - 2 + jitter, KH_W, round(KH_H, 2))
            elif kk == "snow":
                cv.sprite(SNOWMAN, cx - 5, yb + jitter, snowman)
            elif kk == "peng":
                cv.sprite(PENGUIN, cx - 4, yb + 2 + jitter, penguin)
            else:
                cv.sprite(THIN, cx - 6, yb + 1 + jitter, thin)

    # ---- bold star rows + sparkles
    for k, yb in enumerate((64, H - 85)):
        for i in range(7):
            cx = 26 + i * 55 + (k * 27)
            if cx > W - 8:
                cx -= W - 20
            cv.sprite(STAR, cx - 6, yb + ((i + k) % 3) * 3 - 3, star)
    for _ in range(70):
        x, y = rnd.randrange(4, W - 4), rnd.randrange(56, H - 56)
        if 60 <= y < 157 and all((x + dx, y + dy) not in cv.px and (x + dx, y + dy) not in cv.reserved
                                 for dx in range(-3, 4) for dy in range(-3, 4)):
            if kudos and rnd.random() < 0.3:
                cv.sprite(SPARK, x - 2, y - 2, {"B": p["blue"]})
            elif rnd.random() < 0.25:
                cv.sprite(DIAMOND, x - 1, y - 1, {"W": p["white"]})
            elif rnd.random() < 0.3:
                cv.sprite(CROSS, x - 1, y - 1, {"O": confetti[rnd.randrange(len(confetti))]})
            else:
                cv.set(x, y, p["white"])

    # ---- centre: big chameleons facing the text
    scale = 2
    big_w = len(BIG[0]) * scale
    text = "openSUSE"
    ts = 3
    tw = len(text) * 6 * ts - ts
    cy = H // 2
    tx = (W - tw) // 2
    ty = cy - (7 * ts) // 2
    gap = 12
    by = cy - (len(BIG) * scale) // 2 + 2

    # clear area around centre
    for (x, y) in list(cv.px):
        if by - 8 <= y <= by + len(BIG) * scale + 4:
            del cv.px[(x, y)]
    cv.uses = [u for u in cv.uses if not (by - 8 <= u[2] + u[4] and u[2] <= by + len(BIG) * scale + 4)]

    lx = tx - gap - big_w
    rx = tx + tw + gap
    bigmap = {"#": p["mint"], "W": p["white"], "E": p["white"], "K": p["eye"]}
    big = BIG
    if kudos:
        bigmap.update(R=p["red"], S=p["white"])
        big = BIG_SCARF
    cv.sprite(big, lx, by, bigmap, scale=scale)
    cv.sprite(big, rx, by, bigmap, scale=scale, flip=True)
    for i, ch in enumerate(text):
        cv.sprite(FONT[ch], tx + i * 6 * ts, ty, {"#": p["white"]}, scale=ts)
        if kudos and i < 4:             # candy-cane "open", striped like the scarf
            for y in range(ty, ty + 9 * ts):
                for x in range(tx + i * 6 * ts, tx + i * 6 * ts + 5 * ts):
                    if cv.px.get((x, y)) == p["white"] and ((x + y) // 3) % 2 == 0:
                        cv.set(x, y, p["red"])

    if kudos:
        hx = W / 2 - KH_W * KH_CX
        cv.use("kudos-heart", round(hx, 2), ty - KH_H - 3, KH_W, round(KH_H, 2))
        cv.use("kudos-heart", round(hx, 2), ty + 27, KH_W, round(KH_H, 2))
        for cell in cv.reserved:        # nothing pixelated underneath the centre hearts
            if by - 8 <= cell[1] <= by + len(BIG) * scale + 4 or abs(cell[1] - cy) < 50:
                cv.px.pop(cell, None)
    else:
        heart = {"O": p["orange"] if not lcp else p["accent"]}
        cv.sprite(HEART, W // 2 - 2, by - 6, heart)
        cv.sprite(HEART, W // 2 - 2, by + len(BIG) * scale - 2, heart)

    return cv.svg(p["bg"], p.get("bg2"), kudos_heart_symbol() if kudos else "")


if __name__ == "__main__":
    import os
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "leap16")
    for name, pal in PALETTES.items():
        path = os.path.join(here, f"opensuse-christmas-{name}.svg")
        with open(path, "w") as f:
            f.write(build(pal, name))
        print(path)
