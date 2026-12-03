#!/usr/bin/env python3
"""Ugly-sweater pixel wallpaper generator (openSUSE). Writes opensuse-christmas-{sweater,lcp}.svg (3840x2160)."""
import random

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
}

# ---------------------------------------------------------------- sprites
CHAM = [  # small chameleon facing right; W = eye white, E = pupil
    ".......########.......",
    ".....############.####",
    "...##############WWWW#",
    "..###############WEEW#",
    ".######..########WEEW#",
    ".####.##..#######WWWW#",
    "####.#..#.##########..",
    "###..##.#.#########...",
    ".###....#..##...##....",
    "..#######..##...##....",
    "...........##...##....",
]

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

    def svg(self, bg):
        out = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*CELL}" height="{H*CELL}" '
            f'viewBox="0 0 {W} {H}" shape-rendering="crispEdges">',
            f'<rect width="{W}" height="{H}" fill="{bg}"/>',
        ]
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
        out.append("</svg>")
        return "\n".join(out)


def build(p, lcp=False):
    cv = Canvas()
    rnd = random.Random(42)
    confetti = [p["orange"], p["blue"]] + ([p["yellow"], p["purple"], p["accent"]] if lcp else [])

    # ---- fair-isle borders (top and bottom, mirrored)
    def border(y0, sign):
        def Y(o):
            return y0 + sign * o
        for x in range(W):
            if x % 3 == 0:
                cv.set(x, Y(1), p["orange"] if (x // 3) % 2 else p["mint"])
            # zigzag band
            t = x % 16
            tri = t if t <= 8 else 16 - t
            cv.set(x, Y(4 + tri), p["white"])
            cv.set(x, Y(4 + (8 - tri)), p["white"])
            if x % 3 == 1:
                cv.set(x, Y(15), p["orange"] if (x // 3) % 2 == 0 else p["mint"])
        for i, x in enumerate(range(0, W + 8, 8)):
            c = p["orange"] if i % 2 else p["mint2"]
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

    # ---- small chameleon rows
    for i, x in enumerate(range(-6, W, 30)):
        cv.sprite(CHAM, x, 26 + (i % 2) * 2, cham)
        cv.sprite(CHAM, x + 12, H - 37 + ((i + 1) % 2) * 2, cham, flip=True)

    snowman = {"K": p["dark"] if not lcp else p["purple"], "B": p["blue"], "W": p["white"], "O": p["orange"]}
    penguin = {"K": "#222222" if not lcp else "#140b08", "B": p["blue"], "W": p["white"], "O": p["orange"]}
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
            if kk == "snow":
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
        if 60 <= y < 157 and all((x + dx, y + dy) not in cv.px for dx in range(-3, 4) for dy in range(-3, 4)):
            if rnd.random() < 0.25:
                cv.sprite(DIAMOND, x - 1, y - 1, {"W": p["white"]})
            elif rnd.random() < 0.3:
                cv.sprite(CROSS, x - 1, y - 1, {"O": confetti[rnd.randrange(len(confetti))]})
            else:
                cv.set(x, y, p["white"])

    # ---- centre: big chameleons facing the text
    scale = 3
    big_w = len(CHAM[0]) * scale
    text = "openSUSE"
    ts = 3
    tw = len(text) * 6 * ts - ts
    cy = H // 2
    tx = (W - tw) // 2
    ty = cy - (7 * ts) // 2
    gap = 12
    by = cy - (len(CHAM) * scale) // 2 - 2

    # clear area around centre
    for (x, y) in list(cv.px):
        if by - 6 <= y <= by + len(CHAM) * scale + 6:
            del cv.px[(x, y)]

    lx = tx - gap - big_w
    rx = tx + tw + gap
    cv.sprite(CHAM, lx, by, cham, scale=scale)
    cv.sprite(CHAM, rx, by, cham, scale=scale, flip=True)
    # fair-isle knit pattern on the bodies: plus motifs on a checker of sprite pixels
    knit = p["mint2"] if not lcp else p["white"]
    for x0, flip in ((lx, False), (rx, True)):
        for sy, row in enumerate(CHAM[:8]):
            for sx in range(9, 17):
                if row[sx] != "#" or (sx + sy) % 2 or sy == 0:
                    continue
                gx = (len(row) - 1 - sx) if flip else sx
                bx, byy = x0 + gx * scale + 1, by + sy * scale + 1
                for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    cv.set(bx + dx, byy + dy, knit)

    for i, ch in enumerate(text):
        cv.sprite(FONT[ch], tx + i * 6 * ts, ty, {"#": p["white"]}, scale=ts)

    heart = {"O": p["orange"] if not lcp else p["accent"]}
    cv.sprite(HEART, W // 2 - 2, by - 9, heart)
    cv.sprite(HEART, W // 2 - 2, by + len(CHAM) * scale + 6, heart)

    return cv.svg(p["bg"])


if __name__ == "__main__":
    import os
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "leap16")
    for name, pal in PALETTES.items():
        path = os.path.join(here, f"opensuse-christmas-{name}.svg")
        with open(path, "w") as f:
            f.write(build(pal, lcp=(name == "lcp")))
        print(path)
