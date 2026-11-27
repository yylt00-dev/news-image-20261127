#!/usr/bin/env python3
"""THE WORLD -- front page for Friday 27 November 2026.

Draws one newspaper front page summing up the world's news of
27 November 2026 and writes it to /output/entry.png (or to the
directory named by MAKEFUN_OUTPUT_DIR when set).

Pure Python 3 standard library: no third-party packages, no network,
no font files. The page is rasterised onto an RGB canvas with a small
hand-written 5x7 bitmap font (each glyph is seven rows of five bits),
then encoded as a PNG by hand (zlib plus the PNG chunk format).
The program is fully deterministic: the same input always produces
the same bytes, so two runs write identical files.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 226)   # newsprint cream
INK = (26, 22, 17)        # near-black
RED = (168, 28, 28)       # headline red
BLUE = (28, 74, 118)      # deep blue
GREY = (112, 104, 90)     # muted grey
PALE = (233, 225, 206)    # light panel
GOLD = (178, 140, 54)     # gold accent
TEAL = (22, 92, 82)       # teal accent
SKY = (205, 228, 238)     # pale sky
SEA = (38, 92, 126)       # sea blue
DEEPSEA = (18, 58, 88)    # deep sea
FLAME = (216, 108, 28)    # flame orange
SMOKE = (120, 114, 102)   # smoke grey
DARK = (56, 50, 42)       # dark silhouette

# ------------------------------------------------------------------ font --
# A 5x7 bitmap font. Each glyph is a tuple of seven integers; each
# integer holds one row of five pixels, bit 4 being the leftmost pixel.
# Uppercase, lowercase, digits and the punctuation the page needs.
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
}

FONT.update({
    "a": (0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    "b": (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x1E),
    "c": (0x00, 0x00, 0x0E, 0x11, 0x10, 0x11, 0x0E),
    "d": (0x01, 0x01, 0x0D, 0x13, 0x11, 0x11, 0x0F),
    "e": (0x00, 0x00, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    "f": (0x06, 0x09, 0x08, 0x1E, 0x08, 0x08, 0x08),
    "g": (0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "h": (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x11),
    "i": (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    "j": (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    "k": (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    "l": (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "m": (0x00, 0x00, 0x1A, 0x15, 0x15, 0x15, 0x15),
    "n": (0x00, 0x00, 0x16, 0x19, 0x11, 0x11, 0x11),
    "o": (0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    "p": (0x00, 0x00, 0x16, 0x19, 0x11, 0x1E, 0x10),
    "q": (0x00, 0x00, 0x0D, 0x13, 0x11, 0x0F, 0x01),
    "r": (0x00, 0x00, 0x16, 0x19, 0x10, 0x10, 0x10),
    "s": (0x00, 0x00, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    "t": (0x08, 0x08, 0x1E, 0x08, 0x08, 0x08, 0x06),
    "u": (0x00, 0x00, 0x11, 0x11, 0x11, 0x13, 0x0D),
    "v": (0x00, 0x00, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "w": (0x00, 0x00, 0x11, 0x11, 0x15, 0x15, 0x0A),
    "x": (0x00, 0x00, 0x11, 0x11, 0x0A, 0x11, 0x11),
    "y": (0x00, 0x00, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "z": (0x00, 0x00, 0x1F, 0x02, 0x04, 0x08, 0x1F),
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    '"': (0x0A, 0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00),
    "-": (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "%": (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    "*": (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
})


# ------------------------------------------------------------- canvas ----
class Canvas:
    """A plain RGB canvas backed by one bytearray."""

    def __init__(self, width, height, colour):
        self.w = width
        self.h = height
        self.px = bytearray(width * height * 3)
        self.fill(colour)

    def fill(self, colour):
        r, g, b = colour
        self.px[:] = bytes((r, g, b)) * (self.w * self.h)

    def dot(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = colour

    def fill_rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            self.px[base:base + len(row)] = row

    def rule_h(self, x, y, w, colour, thick=1):
        self.fill_rect(x, y, w, thick, colour)

    def rule_v(self, x, y, h, colour, thick=1):
        self.fill_rect(x, y, thick, h, colour)

    def border(self, x, y, w, h, colour, thick=1):
        self.rule_h(x, y, w, colour, thick)
        self.rule_h(x, y + h - thick, w, colour, thick)
        self.rule_v(x, y, h, colour, thick)
        self.rule_v(x + w - thick, y, h, colour, thick)

    def circle(self, cx, cy, r, colour):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            for xx in range(cx - dx, cx + dx + 1):
                self.dot(xx, cy + dy, colour)

    def tri(self, x0, y0, x1, y1, x2, y2, colour):
        """Fill a triangle by scanning its rows."""
        ys = sorted((y0, y1, y2))
        for y in range(ys[0], ys[2] + 1):
            xs = []
            for (ax, ay, bx, by) in ((x0, y0, x1, y1),
                                     (x1, y1, x2, y2),
                                     (x2, y2, x0, y0)):
                if ay == by:
                    continue
                if min(ay, by) <= y < max(ay, by):
                    xs.append(ax + (bx - ax) * (y - ay) / (by - ay))
            if len(xs) >= 2:
                xa, xb = int(min(xs)), int(max(xs))
                for x in range(xa, xb + 1):
                    self.dot(x, y, colour)

    def segment(self, x0, y0, x1, y1, colour, thick=1):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            x = int(round(x0 + (x1 - x0) * t))
            y = int(round(y0 + (y1 - y0) * t))
            self.fill_rect(x - thick // 2, y - thick // 2,
                           thick, thick, colour)


# -------------------------------------------------------------- text -----
def glyph_width(text, scale):
    """Pixel width of text at the given scale (6 units per glyph)."""
    if not text:
        return 0
    return (len(text) * 6 - 1) * scale


def put_text(cv, x, y, text, scale, colour):
    """Draw text with its top-left corner at (x, y). Unknown glyphs
    are skipped (treated as a blank)."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch)
        if glyph is not None:
            for row, bits in enumerate(glyph):
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        cv.fill_rect(cx + col * scale, y + row * scale,
                                     scale, scale, colour)
        cx += 6 * scale
    return cx - x - scale if text else 0


def put_centred(cv, cx, y, text, scale, colour):
    put_text(cv, cx - glyph_width(text, scale) // 2, y, text, scale, colour)


def wrap_lines(text, max_width, scale):
    """Greedy word wrap; returns a list of lines fitting max_width."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        line = ""
        for word in words:
            trial = word if not line else line + " " + word
            if glyph_width(trial, scale) <= max_width or not line:
                line = trial
            else:
                lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


def put_para(cv, x, y, text, max_width, scale, colour, leading=None):
    """Draw a wrapped paragraph; returns the y just below the last line."""
    if leading is None:
        leading = 9 * scale
    for line in wrap_lines(text, max_width, scale):
        put_text(cv, x, y, line, scale, colour)
        y += leading
    return y


# -------------------------------------------------------- illustration ---
def draw_gulf(cv, x, y, w, h):
    """The Strait of Hormuz on a tense day: a tanker crossing a
    narrow sea, a mine blast throwing up flame and smoke, a refinery
    on the far shore, and a rising oil-price line. Drawn inside the
    box (x, y, w, h)."""
    cv.fill_rect(x, y, w, h, SKY)
    # hazy sun
    cv.circle(x + 52, y + 42, 26, GOLD)
    cv.circle(x + 52, y + 42, 17, (233, 198, 96))
    # clouds
    cv.fill_rect(x + 128, y + 20, 96, 12, (242, 246, 248))
    cv.fill_rect(x + 146, y + 10, 62, 12, (242, 246, 248))
    cv.fill_rect(x + 250, y + 44, 80, 10, (238, 242, 244))
    # far shore with refinery towers (shore band: rel y 150..178)
    shore_y = y + h - 90
    cv.fill_rect(x, shore_y, w, 28, DARK)
    cv.fill_rect(x, shore_y, w, 4, INK)
    cv.fill_rect(x + 236, shore_y - 56, 22, 56, INK)
    cv.fill_rect(x + 236, shore_y - 62, 22, 6, INK)
    cv.fill_rect(x + 266, shore_y - 40, 18, 40, INK)
    cv.fill_rect(x + 292, shore_y - 28, 14, 28, INK)
    cv.fill_rect(x + 314, shore_y - 68, 12, 68, SMOKE)
    cv.circle(x + 320, shore_y - 76, 9, SMOKE)
    cv.circle(x + 330, shore_y - 88, 11, (196, 190, 174))
    # sea (rel y 178..240)
    sea_y = shore_y + 28
    cv.fill_rect(x, sea_y, w, h - (sea_y - y), SEA)
    cv.fill_rect(x, sea_y, w, 3, DEEPSEA)
    for wx in range(x + 12, x + w - 20, 46):
        cv.fill_rect(wx, sea_y + 12, 30, 3, DEEPSEA)
    for wx in range(x + 30, x + w - 20, 52):
        cv.fill_rect(wx, sea_y + 26, 34, 3, DEEPSEA)
    # tanker crossing left to right
    hull_y = sea_y + 18
    cv.fill_rect(x + 18, hull_y, 168, 26, INK)
    cv.fill_rect(x + 18, hull_y, 168, 5, RED)
    cv.fill_rect(x + 150, hull_y - 22, 36, 22, PAPER)
    cv.fill_rect(x + 150, hull_y - 22, 36, 4, RED)
    cv.fill_rect(x + 30, hull_y - 16, 100, 16, (196, 60, 44))
    cv.fill_rect(x + 30, hull_y - 16, 100, 4, RED)
    # mine blast in the open sea, clear of the tanker and the shore
    bx, by = x + 300, sea_y + 34
    cv.circle(bx, by - 26, 10, FLAME)
    cv.circle(bx, by - 26, 5, (242, 184, 64))
    cv.tri(bx - 22, by + 2, bx + 22, by + 2, bx, by - 34, FLAME)
    cv.tri(bx - 12, by + 2, bx + 12, by + 2, bx, by - 22, (242, 184, 64))
    cv.circle(bx, by + 2, 5, INK)
    cv.segment(bx - 4, by + 2, bx - 12, by + 2, INK, 2)
    cv.segment(bx + 4, by + 2, bx + 12, by + 2, INK, 2)
    # spray
    cv.segment(bx - 26, by, bx - 40, by - 18, PAPER, 3)
    cv.segment(bx + 26, by, bx + 40, by - 16, PAPER, 3)
    # rising price line across the sky
    cv.segment(x + 16, y + h - 108, x + 120, y + h - 128, RED, 5)
    cv.segment(x + 120, y + h - 128, x + 210, y + h - 148, RED, 5)
    cv.segment(x + 210, y + h - 148, x + 296, y + h - 172, RED, 5)
    cv.tri(x + 296, y + h - 172, x + 274, y + h - 168,
           x + 288, y + h - 150, RED)


def story_block(cv, x, y, w, kicker, heads, body, kicker_colour=RED):
    """A kicker line, headline lines (scale 3) and a wrapped body
    paragraph (scale 2). Returns the y below the block."""
    put_text(cv, x, y, kicker, 2, kicker_colour)
    y += 22
    for head in heads:
        put_text(cv, x, y, head, 3, INK)
        y += 30
    y += 4
    y = put_para(cv, x, y, body, w, 2, INK)
    return y


# -------------------------------------------------------------- page -----
def build_page():
    cv = Canvas(W, H, PAPER)
    # outer frame
    cv.border(10, 10, W - 20, H - 20, INK, 3)
    cv.border(18, 18, W - 36, H - 36, INK, 1)
    mx = 30           # page margin
    right = W - mx    # right edge of the text area

    # ---- masthead ----
    put_centred(cv, W // 2, 36, "THE WORLD", 8, INK)
    put_centred(cv, W // 2, 100, "FRIDAY, 27 NOVEMBER 2026", 2, RED)
    put_text(cv, mx, 100, "No. 332", 2, GREY)
    tag = "ONE DAY, ONE PAGE"
    put_text(cv, right - glyph_width(tag, 2), 100, tag, 2, GREY)
    cv.rule_h(mx, 126, right - mx, INK, 4)
    cv.rule_h(mx, 134, right - mx, INK, 1)
    put_centred(cv, W // 2, 142,
                "ALL THE NEWS THAT IS THE DAY'S", 2, GREY)

    # ---- lead story: oil and the widening Gulf war ----
    put_text(cv, mx, 168, "THE GULF - OIL AT A MONTH'S HIGH", 2, RED)
    put_text(cv, mx, 194, "BRENT NEARS $96", 4, INK)
    put_text(cv, mx, 236, "AS GULF WAR WIDENS", 4, INK)
    put_text(cv, mx, 282,
             "Brent $96.19 on Friday after a $96.57 close.", 2, BLUE)
    # picture on the right of the lead
    pic_x, pic_w = 620, right - 620
    pic_y, pic_h = 168, 240
    draw_gulf(cv, pic_x, pic_y, pic_w, pic_h)
    cv.border(pic_x, pic_y, pic_w, pic_h, INK, 2)
    put_text(cv, pic_x + 10, 414, "THE STRAIT OF HORMUZ", 1, INK)
    put_text(cv, pic_x + 10, 428, "BRENT $96.19 - WTI $85.41", 1, INK)
    lead = ("Brent crude held near its November high on Friday at "
            "$96.19 a barrel, after settling at $96.57, its best "
            "close since 6 November. Houthi strikes on Saudi "
            "refineries and mines in the Strait of Hormuz kept "
            "supply fears alive. On Thursday a projectile hit "
            "Aramco's Jazan refinery, killing a Nepalese worker, "
            "and two tankers hit mines and caught fire. OPEC+ "
            "meets on Sunday to set 2027 output.")
    put_para(cv, mx, 312, lead, 560, 2, INK)
    cv.rule_h(mx, 490, right - mx, INK, 2)

    # ---- second row: two stories ----
    y = 510
    col_w = (right - mx - 24) // 2
    x2 = mx + col_w + 24
    story_block(
        cv, mx, y, col_w,
        "WASHINGTON - TARIFFS",
        ["TRUMP STANDS FIRM", "ON TARIFFS"],
        "The president reaffirms his tariffs despite voter "
        "backlash, as Brazil condemns the new proposals and "
        "leading economies call them unjust. A 17% levy on India "
        "is among the measures in view.")
    story_block(
        cv, x2, y, col_w,
        "PYONGYANG - ARMS",
        ["KIM HALTS ARMS", "TO RUSSIA"],
        "Ukrainian intelligence says Kim Jong Un has suspended "
        "military aid to Moscow, a new sign of strain in the "
        "wartime partnership.")
    cv.rule_v(mx + col_w + 12, 510, 180, GREY, 1)
    cv.rule_h(mx, 712, right - mx, INK, 2)

    # ---- third row: three stories ----
    y = 732
    col3 = (right - mx - 48) // 3
    x3b = mx + col3 + 24
    x3c = mx + 2 * (col3 + 24)
    story_block(
        cv, mx, y, col3,
        "BRUSSELS - EUROPE",
        ["EU LEADERS MEET", "ON BUDGET"],
        "Leaders meet for a second day over the $1.7 trillion "
        "budget and a 45bn euro loan.")
    story_block(
        cv, x3b, y, col3,
        "BELGRADE - VOTE",
        ["SERBIA SETS", "EARLY VOTE"],
        "Serbia sets 27 December for early presidential "
        "elections, called amid a long political crisis.")
    story_block(
        cv, x3c, y, col3,
        "KYIV - WAR",
        ["UKRAINE HITS", "RUSSIAN BASES"],
        "Kyiv says it hit a Russian Su-34 base in Volgograd "
        "and a power plant in Nevinnomyssk.")
    cv.rule_v(mx + col3 + 12, 732, 156, GREY, 1)
    cv.rule_v(mx + 2 * col3 + 36, 732, 156, GREY, 1)
    cv.rule_h(mx, 898, right - mx, INK, 2)

    # ---- also today ----
    y = 914
    put_text(cv, mx, y, "ALSO ON 27 NOVEMBER", 2, RED)
    y += 22
    ticker = (
        "Thai refinery blast injures seven - Estonia to shut its "
        "rail border with Russia - Hong Kong marks a year since "
        "the deadly tower fire - UN body backs Palestinian "
        "recovery - Two held over a burglary at the Waleses' "
        "country home.")
    put_para(cv, mx, y, ticker, right - mx, 2, INK)
    return cv


# --------------------------------------------------------------- png -----
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = build_page()
    data = encode_png(cv)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), W, H))


if __name__ == "__main__":
    main()
