#!/usr/bin/env python3
"""Draw a newspaper front page for Friday 27 November 2026.

Pure Python 3 standard library. Renders one 1024x1024 PNG,
"THE WORLD", with the day's lead story (Brent crude near $96 as
the Gulf war widens) plus five story cards, a world-in-brief row
and a news ticker. Deterministic: same bytes on every run.
"""

import os
import struct
import zlib

W = 1024
H = 1024

# --- palette -------------------------------------------------------
PAPER = (247, 243, 232)
INK = (18, 18, 18)
RED = (178, 34, 28)
NAVY = (24, 52, 96)
TEAL = (18, 96, 92)
GOLD = (196, 148, 44)
GREY = (110, 108, 100)
LIGHT = (232, 226, 210)
SKY = (176, 208, 224)
SEA = (34, 84, 120)
SAND = (214, 186, 130)
FLAME = (232, 120, 32)
WHITE = (255, 255, 255)
CREAM = (252, 248, 236)

# --- canvas --------------------------------------------------------
CANVAS = bytearray(W * H * 3)


def new_canvas():
    for i in range(0, len(CANVAS), 3):
        CANVAS[i] = PAPER[0]
        CANVAS[i + 1] = PAPER[1]
        CANVAS[i + 2] = PAPER[2]


def put(x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        CANVAS[i] = col[0]
        CANVAS[i + 1] = col[1]
        CANVAS[i + 2] = col[2]


def fill_rect(x, y, w, h, col):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            CANVAS[i] = col[0]
            CANVAS[i + 1] = col[1]
            CANVAS[i + 2] = col[2]


def hline(x, y, w, col, thick=1):
    fill_rect(x, y, w, thick, col)


def vline(x, y, h, col, thick=1):
    fill_rect(x, y, thick, h, col)


def rect_outline(x, y, w, h, col, thick=2):
    hline(x, y, w, col, thick)
    hline(x, y + h - thick, w, col, thick)
    vline(x, y, h, col, thick)
    vline(x + w - thick, y, h, col, thick)


def disc(cx, cy, r, col):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        for xx in range(cx - dx, cx + dx + 1):
            put(xx, cy + dy, col)


def tri(x0, y0, x1, y1, x2, y2, col):
    pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
    (ax, ay), (bx, by), (cx, cy) = pts
    for y in range(ay, cy + 1):
        xs = []
        for (px, py), (qx, qy) in (((ax, ay), (bx, by)),
                                   ((bx, by), (cx, cy)),
                                   ((ax, ay), (cx, cy))):
            if py == qy:
                continue
            if min(py, qy) <= y <= max(py, qy):
                t = (y - py) / (qy - py)
                xs.append(px + t * (qx - px))
        if len(xs) >= 2:
            for xx in range(int(min(xs)), int(max(xs)) + 1):
                put(xx, y, col)


# --- bitmap font: 5x7 glyphs, drawn from scratch -------------------
# Each glyph is 7 rows of 5 characters; '#' is ink, '.' is empty.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
}
FONT.update({
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "$": ("..#..", ".####", "#.#.#", ".#.#.", "..#.#", "####.", "..#.."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "<": ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    ">": (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "•": (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
})


def glyph(ch):
    ch = ch.upper()
    if ch in FONT:
        return FONT[ch]
    if ch in "’‘":
        return FONT["'"]
    if ch in "—–":
        return FONT["-"]
    return FONT[" "]


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, col):
    cx = x
    for ch in s:
        g = glyph(ch)
        for r in range(7):
            row = g[r]
            for c in range(5):
                if row[c] == "#":
                    fill_rect(cx + c * scale, y + r * scale, scale, scale, col)
        cx += 6 * scale
    return cx


def draw_text_c(x, y, w, s, scale, col):
    tw = text_w(s, scale)
    draw_text(x + (w - tw) // 2, y, s, scale, col)


def wrap(s, max_w, scale):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(x, y, w, s, scale, col, leading=None):
    """Draw wrapped paragraph; returns y just below the last line."""
    if leading is None:
        leading = 9 * scale
    for line in wrap(s, w, scale):
        draw_text(x, y, line, scale, col)
        y += leading
    return y


# --- PNG writer ------------------------------------------------------
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        start = y * W * 3
        raw += CANVAS[start:start + W * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# --- page furniture --------------------------------------------------
def draw_card(x, y, w, h, kicker, kcol, headline, body):
    fill_rect(x, y, w, h, CREAM)
    rect_outline(x, y, w, h, INK, 2)
    draw_text(x + 12, y + 10, kicker, 2, kcol)
    hy = y + 32
    for line in wrap(headline, w - 24, 2):
        draw_text(x + 12, hy, line, 2, INK)
        hy += 17
    para(x + 12, hy + 4, w - 24, body, 1, INK, leading=9)


def draw_lead_illustration(x, y, w):
    # sky, sun, clouds
    fill_rect(x, y, w, 112, SKY)
    disc(x + w - 70, y + 38, 24, GOLD)
    fill_rect(x + 30, y + 22, 90, 14, WHITE)
    fill_rect(x + 55, y + 36, 110, 12, WHITE)
    fill_rect(x + w - 210, y + 70, 80, 12, WHITE)
    # oil derrick
    fill_rect(x + 48, y + 32, 10, 80, INK)
    fill_rect(x + 138, y + 32, 10, 80, INK)
    hline(x + 48, y + 52, 100, INK, 6)
    hline(x + 48, y + 74, 100, INK, 6)
    hline(x + 48, y + 94, 100, INK, 6)
    fill_rect(x + 38, y + 24, 120, 10, INK)
    tri(x + 82, y + 24, x + 98, y - 14, x + 114, y + 24, FLAME)
    tri(x + 88, y + 24, x + 98, y + 2, x + 108, y + 24, RED)
    # storage tank
    fill_rect(x + 195, y + 72, 90, 40, GREY)
    tri(x + 195, y + 72, x + 240, y + 48, x + 285, y + 72, INK)
    # sea
    fill_rect(x, y + 112, w, 100, SEA)
    for wy in (y + 128, y + 152, y + 176, y + 196):
        for sx in range(x + 12, x + w - 40, 64):
            hline(sx, wy, 40, WHITE, 3)
    # tanker
    fill_rect(x + 302, y + 132, 240, 30, INK)
    tri(x + 542, y + 132, x + 572, y + 147, x + 542, y + 162, INK)
    fill_rect(x + 322, y + 112, 60, 20, RED)
    fill_rect(x + 402, y + 107, 26, 25, GOLD)
    fill_rect(x + 452, y + 117, 80, 15, TEAL)
    disc(x + 415, y + 98, 7, GREY)
    disc(x + 424, y + 86, 6, GREY)
    disc(x + 432, y + 75, 5, WHITE)


def draw_brief(x, y, w, h, kicker, headline, body, icon):
    fill_rect(x, y, w, h, CREAM)
    rect_outline(x, y, w, h, INK, 2)
    draw_text(x + 14, y + 12, kicker, 2, RED)
    hy = y + 34
    for line in wrap(headline, w - 28, 2):
        draw_text(x + 14, hy, line, 2, INK)
        hy += 17
    iy = hy + 8
    if icon == "factory":
        fill_rect(x + 14, iy + 18, 70, 26, NAVY)
        fill_rect(x + 84, iy + 6, 14, 38, INK)
        tri(x + 84, iy + 6, x + 91, iy - 12, x + 98, iy + 6, FLAME)
        tri(x + 14, iy + 18, x + 49, iy - 2, x + 84, iy + 18, RED)
    elif icon == "train":
        fill_rect(x + 14, iy + 8, 96, 30, TEAL)
        fill_rect(x + 26, iy + 16, 16, 12, WHITE)
        fill_rect(x + 52, iy + 16, 16, 12, WHITE)
        fill_rect(x + 78, iy + 16, 16, 12, WHITE)
        hline(x + 8, iy + 42, 120, INK, 4)
    else:  # house
        fill_rect(x + 20, iy + 16, 84, 28, SAND)
        tri(x + 14, iy + 16, x + 62, iy - 8, x + 110, iy + 16, RED)
        fill_rect(x + 52, iy + 28, 20, 16, INK)
    para(x + 14, iy + 56, w - 28, body, 2, INK, leading=18)


def build():
    new_canvas()
    # masthead
    disc(178, 63, 30, NAVY)
    hline(148, 63, 60, WHITE, 3)
    vline(178, 33, 60, WHITE, 3)
    draw_text(247, 28, "THE WORLD", 10, INK)
    hline(28, 108, 968, GOLD, 4)
    hline(28, 114, 968, INK, 2)
    draw_text_c(28, 124, 968, "FRIDAY 27 NOVEMBER 2026", 2, RED)
    hline(28, 146, 968, INK, 2)

    # lead panel
    lx, ly, lw, lh = 28, 158, 620, 458
    fill_rect(lx, ly, lw, lh, CREAM)
    rect_outline(lx, ly, lw, lh, INK, 3)
    draw_text(lx + 20, ly + 14, "GULF WAR - OIL", 2, RED)
    hy = ly + 40
    for line in wrap("BRENT NEAR $96 AS GULF WAR WIDENS", lw - 40, 4):
        draw_text(lx + 20, hy, line, 4, INK)
        hy += 38
    para(lx + 20, hy + 10, lw - 40,
         "A strike on the Jazan refinery and mine attacks on two "
         "tankers in the Strait of Hormuz pushed Brent crude close "
         "to $96 a barrel. OPEC+ meets on Sunday to weigh its "
         "response as the war widens.", 2, INK, leading=18)
    draw_lead_illustration(lx + 20, ly + 246, lw - 40)

    # right column: five story cards
    cx, cw = 668, 328
    cards = [
        ("TARIFFS", RED, "TRUMP STANDS FIRM ON TARIFFS",
         "The president holds the line on duties despite market pressure and warnings from allies."),
        ("RUSSIA", NAVY, "KIM HALTS ARMS TO RUSSIA",
         "North Korea suspends weapons shipments to Moscow, a sharp turn in the war's supply chain."),
        ("EUROPE", TEAL, "EU LEADERS MEET ON BUDGET",
         "Leaders gather in Brussels to settle the bloc's next budget and aid for Ukraine."),
        ("SERBIA", NAVY, "SERBIA SETS EARLY VOTE FOR 27 DEC",
         "Belgrade calls a snap election for 27 December after weeks of street protests."),
        ("UKRAINE", RED, "UKRAINE HITS RUSSIAN BASES",
         "Kyiv's long-range strikes reach airfields and depots deep inside Russia."),
    ]
    cy = 158
    for kicker, kcol, head, body in cards:
        draw_card(cx, cy, cw, 90, kicker, kcol, head, body)
        cy += 94

    # world in brief
    draw_text_c(28, 636, 968, "AROUND THE WORLD", 3, NAVY)
    hline(28, 662, 968, INK, 2)
    draw_brief(28, 676, 304, 208, "ASIA", "THAI BLAST, HK ANNIVERSARY",
               "A blast hits a Thai refinery. Hong Kong marks a year since the tower fire.", "factory")
    draw_brief(360, 676, 304, 208, "EUROPE", "ESTONIA SHUTS RAIL BORDER",
               "Estonia closes its rail border with Russia. The UN backs Palestinian recovery.", "train")
    draw_brief(692, 676, 304, 208, "BRITAIN", "BURGLARY AT ROYAL HOME",
               "Police arrest suspects after a burglary at the Waleses' country home.", "house")

    # ticker
    hline(28, 898, 968, GOLD, 3)
    fill_rect(28, 904, 968, 54, INK)
    para(44, 913, 936,
         "THAI REFINERY BLAST - ESTONIA CLOSES RAIL BORDER - HK TOWER-FIRE "
         "ANNIVERSARY - UN BACKS PALESTINE RECOVERY - WALESES BURGLARY ARRESTS",
         2, WHITE, leading=18)

    # footer
    draw_text_c(28, 974, 968, "THE WORLD - FRIDAY 27 NOVEMBER 2026", 2, GREY)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    build()
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
