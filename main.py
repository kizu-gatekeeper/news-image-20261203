#!/usr/bin/env python3
"""news-image-20261203: draw a newspaper front page summing up the world
news of Thursday 3 December 2026, and write it to entry.png.

Pure standard library: no PIL, no network, no randomness, no timestamps.
The output is fully deterministic -- the same bytes on every run.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 227)
INK = (18, 18, 18)
GREY = (96, 92, 82)
RED = (178, 34, 28)
BLUE = (24, 62, 120)
GREEN = (28, 96, 54)
GOLD = (176, 124, 22)
TEAL = (14, 104, 102)
PURPLE = (94, 52, 120)
RULE = (60, 56, 48)
LIGHT = (232, 226, 208)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '#' = on, '.' = off. Uppercase, lowercase,
# digits and punctuation; anything else renders as a blank.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11110", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "00000", "01100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "01100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    '~': ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    '^': ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
}
BLANK = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")

CHAR_W, CHAR_H = 6, 8  # advance and line height in font units


def text_width(text, scale):
    return len(text) * CHAR_W * scale - scale


def wrap_text(text, scale, max_w):
    """Greedy word wrap; returns a list of lines fitting max_w pixels."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        for i in range(w * h):
            self.px[i * 3:i * 3 + 3] = bytes(bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def circle(self, cx, cy, r, color, fill=False):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, color)
                else:
                    if (r - 1) ** 2 <= d <= r * r:
                        self.set(xx, yy, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, BLANK)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += CHAR_W * scale
        return cx

    def text_center(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def para(self, x, y, s, scale, color, max_w, leading=None):
        """Draw wrapped paragraph; returns y after the last line."""
        lh = leading if leading is not None else CHAR_H * scale + scale * 2
        for line in wrap_text(s, scale, max_w):
            self.text(x, y, line, scale, color)
            y += lh
        return y


# ---------------------------------------------------------------- PNG out
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# ---------------------------------------------------------------- stories
# Every story below happened, or was first reported, on Thursday 3 Dec 2026.
LEAD = {
    "kicker": "UKRAINE  -  LEAD STORY",
    "headline": "Russian strikes kill at least 25 across Ukraine; German embassy in Kyiv damaged",
    "body": ("Missiles and drones hit Kyiv and other cities overnight; "
             "one drone damages the German embassy."),
}

STORIES = [
    ("UNITED STATES", RED, "Senate passes Epstein files bill",
     "Senate votes unanimously to release more Epstein files."),
    ("NATO - BRUSSELS", BLUE, "Rubio: Ukraine war could spread",
     "US secretary of state warns NATO the war risks reaching other "
     "countries."),
    ("TECHNOLOGY", TEAL, "Nvidia chief faces Congress on chips",
     "Jensen Huang testifies as Nvidia chips reach China despite export "
     "limits."),
    ("CHINA", RED, "Kim and Xi pledge closer ties",
     "Kim makes his first state visit to China in over a decade."),
    ("WEST BANK", PURPLE, "Pope condemns attacks on churches",
     "Pope Leo XIV condemns settler attacks on churches and a monastery."),
    ("SAUDI ARABIA", GOLD, "Houthi missile debris injures four",
     "Debris falls on Riyadh after a missile is intercepted, officials "
     "say."),
    ("CALIFORNIA, USA", BLUE, "Record storm floods California",
     "Heavy rain swamps roads and homes in the region's worst storm on "
     "record."),
    ("INDONESIA", GREEN, "At least 17 killed in Papua unrest",
     "Violence flares in Jayapura as troops move to restore order."),
    ("BOTSWANA", GOLD, "41 elephants found dead in Kalahari",
     "Carcasses in the Central Kalahari are blamed on a lack of water."),
    ("HEALTH - CONGO", TEAL, "Congo begins Ebola vaccine trials",
     "Doctors test a vaccine against a strain that killed over 6,000 "
     "people."),
]

ALSO = ("ALSO: Nepal flood toll now 5,366. El Salvador tries 500+ gang "
        "suspects. Eisenkot nears Netanyahu-free government. Court weighs "
        "AR-15 bans. Gambia votes with marbles.")


# ---------------------------------------------------------------- drawing
def draw_skyline(cv, x, y, w, h):
    """Small night skyline with a blast, drawn for the lead story."""
    cv.rect(x, y, w, h, (24, 30, 46))
    # stars
    for sx, sy in ((12, 10), (40, 22), (70, 8), (110, 18), (150, 9),
                   (185, 24), (25, 34), (95, 30), (165, 36)):
        cv.set(x + sx, y + sy, (240, 230, 190))
    # buildings (fixed heights, left to right)
    heights = (46, 70, 38, 84, 56, 66, 42, 78, 50, 62)
    bw = w // len(heights)
    for i, bh in enumerate(heights):
        bx = x + i * bw + 2
        by = y + h - bh
        cv.rect(bx, by, bw - 4, bh, (8, 10, 16))
        for wy in range(by + 8, y + h - 8, 14):
            for wx in range(bx + 4, bx + bw - 8, 10):
                cv.rect(wx, wy, 4, 6, (238, 196, 90))
    # blast over one tower: orange starburst
    cx, cy = x + w - 52, y + 30
    for r, col in ((26, (224, 122, 26)), (18, (240, 168, 48)),
                   (10, (250, 220, 120))):
        cv.circle(cx, cy, r, col, fill=True)
    for dx, dy in ((-34, -6), (34, 4), (-6, -32), (8, 32), (-28, 22),
                   (28, -22)):
        cv.rect(cx + dx - 2, cy + dy - 2, 5, 5, (240, 168, 48))


def draw(cv):
    M = 28  # page margin
    # frame: paper, then a thin double-rule border (outline only)
    cv.rect(0, 0, W, H, PAPER)
    cv.rect(8, 8, W - 16, 3, INK)
    cv.rect(8, H - 11, W - 16, 3, INK)
    cv.rect(8, 8, 3, H - 16, INK)
    cv.rect(W - 11, 8, 3, H - 16, INK)
    cv.rect(14, 14, W - 28, 1, RULE)
    cv.rect(14, H - 15, W - 28, 1, RULE)
    cv.rect(14, 14, 1, H - 28, RULE)
    cv.rect(W - 15, 14, 1, H - 28, RULE)

    # ---- masthead
    y = 28
    cv.text_center(W // 2, y, "ONE DAY  -  ONE WORLD  -  ONE PAGE", 2, GREY)
    y += 26
    cv.text_center(W // 2, y, "THE WORLD TODAY", 8, INK)
    y += 8 * 8 + 8
    cv.hline(M, y, W - 2 * M, INK, 4)
    y += 10
    cv.hline(M, y, W - 2 * M, INK, 1)
    y += 12
    cv.text_center(W // 2, y, "THURSDAY, 3 DECEMBER 2026", 4, RED)
    y += 4 * 8 + 10
    cv.text_center(W // 2, y,
                   "The day's world news, summed up in one image",
                   2, GREY)
    y += 2 * 8 + 10
    cv.hline(M, y, W - 2 * M, INK, 4)
    y += 12

    # ---- lead story
    lead_top = y
    lead_h = 178
    cv.rect(M, lead_top, W - 2 * M, lead_h, INK)
    cv.rect(M + 1, lead_top + 1, W - 2 * M - 2, lead_h - 2, (255, 253, 244))
    lx = M + 16
    ly = lead_top + 12
    cv.text(lx, ly, LEAD["kicker"], 2, RED)
    ly += 2 * 8 + 10
    ly = cv.para(lx, ly, LEAD["headline"], 3, INK, 652, leading=3 * 8 + 6)
    ly += 6
    ly = cv.para(lx, ly, LEAD["body"], 2, (52, 50, 44), 652,
                 leading=2 * 8 + 5)
    draw_skyline(cv, M + 692, lead_top + 14, 260, lead_h - 28)
    y = lead_top + lead_h + 12

    # ---- story grid: 2 columns x 5 rows
    cols, rows = 2, 5
    gw = W - 2 * M
    cw = (gw - 16) // cols
    ch = 96
    for idx, (region, color, head, body) in enumerate(STORIES):
        r, c = divmod(idx, cols)
        x0 = M + c * (cw + 16)
        y0 = y + r * ch
        cv.vline(x0, y0 + 4, ch - 12, color, 5)
        tx = x0 + 14
        ty = y0 + 2
        cv.text(tx, ty, region, 2, color)
        ty += 2 * 8 + 7
        ty = cv.para(tx, ty, head, 2, INK, cw - 16, leading=2 * 8 + 4)
        ty += 3
        cv.para(tx, ty, body, 2, (64, 60, 52), cw - 16, leading=2 * 8 + 4)
        if r < rows - 1:
            cv.hline(x0, y0 + ch - 8, cw, LIGHT, 1)
    y += rows * ch + 6

    # ---- also today
    cv.hline(M, y, W - 2 * M, INK, 3)
    y += 10
    y = cv.para(M, y, ALSO, 2, (52, 50, 44), W - 2 * M, leading=2 * 8 + 5)
    y += 8
    cv.hline(M, y, W - 2 * M, INK, 1)
    y += 10
    cv.text_center(W // 2, y,
                   "All events happened, or were first reported, on "
                   "Thursday 3 December 2026.", 2, GREY)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if not out_dir:
        out_dir = "/output" if os.path.isdir("/output") else "."
    cv = Canvas(W, H, PAPER)
    draw(cv)
    write_png(cv, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
