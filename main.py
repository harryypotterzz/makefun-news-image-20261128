#!/usr/bin/env python3
"""News-image entry for Saturday 28 November 2026.

Draws one newspaper-style front page summing up the day's world news,
using pure Python stdlib only (no network, no third-party code, no font
files): text is rendered with a small 5x7 bitmap font encoded below as
bit-packed rows, and the PNG is written with zlib/struct. The output is
byte-identical on every run and on every machine.

Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
"""

import hashlib
import math
import os
import shutil
import struct
import zlib

W, H = 1024, 1024

# ------------------------------------------------------------------ font
# 5x7 bitmap font. Each glyph is 7 integers; each integer holds 5 bits,
# most-significant bit = leftmost pixel of that row, top row first.
# Written from scratch for this entry.
FONT = {
    'A': (0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    'B': (0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110),
    'C': (0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110),
    'D': (0b11110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b11110),
    'E': (0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111),
    'F': (0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000),
    'G': (0b01110, 0b10001, 0b10000, 0b10111, 0b10001, 0b10001, 0b01111),
    'H': (0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    'I': (0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    'J': (0b00111, 0b00010, 0b00010, 0b00010, 0b00010, 0b10010, 0b01100),
    'K': (0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001),
    'L': (0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111),
    'M': (0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001),
    'N': (0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001),
    'O': (0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    'P': (0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000),
    'Q': (0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101),
    'R': (0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001),
    'S': (0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110),
    'T': (0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100),
    'U': (0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    'V': (0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100),
    'W': (0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b11011, 0b10001),
    'X': (0b10001, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001, 0b10001),
    'Y': (0b10001, 0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100),
    'Z': (0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b11111),
    'a': (0b00000, 0b00000, 0b01110, 0b00001, 0b01111, 0b10001, 0b01111),
    'b': (0b10000, 0b10000, 0b11110, 0b10001, 0b10001, 0b10001, 0b11110),
    'c': (0b00000, 0b00000, 0b01110, 0b10000, 0b10000, 0b10001, 0b01110),
    'd': (0b00001, 0b00001, 0b01111, 0b10001, 0b10001, 0b10001, 0b01111),
    'e': (0b00000, 0b00000, 0b01110, 0b10001, 0b11111, 0b10000, 0b01110),
    'f': (0b00110, 0b01001, 0b01000, 0b11110, 0b01000, 0b01000, 0b01000),
    'g': (0b00000, 0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b01110),
    'h': (0b10000, 0b10000, 0b11110, 0b10001, 0b10001, 0b10001, 0b10001),
    'i': (0b00100, 0b00000, 0b01100, 0b00100, 0b00100, 0b00100, 0b01110),
    'j': (0b00010, 0b00000, 0b00110, 0b00010, 0b00010, 0b10010, 0b01100),
    'k': (0b10000, 0b10000, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010),
    'l': (0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    'm': (0b00000, 0b00000, 0b11010, 0b10101, 0b10101, 0b10101, 0b10101),
    'n': (0b00000, 0b00000, 0b11110, 0b10001, 0b10001, 0b10001, 0b10001),
    'o': (0b00000, 0b00000, 0b01110, 0b10001, 0b10001, 0b10001, 0b01110),
    'p': (0b00000, 0b00000, 0b11110, 0b10001, 0b10001, 0b11110, 0b10000),
    'q': (0b00000, 0b00000, 0b01111, 0b10001, 0b10001, 0b01111, 0b00001),
    'r': (0b00000, 0b00000, 0b10110, 0b11001, 0b10000, 0b10000, 0b10000),
    's': (0b00000, 0b00000, 0b01111, 0b10000, 0b01110, 0b00001, 0b11110),
    't': (0b01000, 0b01000, 0b11110, 0b01000, 0b01000, 0b01000, 0b00110),
    'u': (0b00000, 0b00000, 0b10001, 0b10001, 0b10001, 0b10001, 0b01111),
    'v': (0b00000, 0b00000, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100),
    'w': (0b00000, 0b00000, 0b10001, 0b10101, 0b10101, 0b10101, 0b01010),
    'x': (0b00000, 0b00000, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001),
    'y': (0b00000, 0b00000, 0b10001, 0b10001, 0b01111, 0b00001, 0b01110),
    'z': (0b00000, 0b00000, 0b11111, 0b00010, 0b00100, 0b01000, 0b11111),
    '0': (0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110),
    '1': (0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    '2': (0b01110, 0b10001, 0b00001, 0b00110, 0b01000, 0b10000, 0b11111),
    '3': (0b11110, 0b00001, 0b00001, 0b01110, 0b00001, 0b00001, 0b11110),
    '4': (0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010),
    '5': (0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110),
    '6': (0b01110, 0b10000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110),
    '7': (0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000),
    '8': (0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110),
    '9': (0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00001, 0b01110),
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 0b01100, 0b01100),
    ',': (0, 0, 0, 0, 0b01100, 0b00100, 0b01000),
    ':': (0, 0b01100, 0b01100, 0, 0b01100, 0b01100, 0),
    ';': (0, 0b01100, 0b01100, 0, 0b01100, 0b00100, 0b01000),
    '!': (0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0, 0b00100),
    '?': (0b01110, 0b10001, 0b00001, 0b00110, 0b00100, 0, 0b00100),
    "'": (0b00100, 0b00100, 0b01000, 0, 0, 0, 0),
    '"': (0b01010, 0b01010, 0b01010, 0, 0, 0, 0),
    '-': (0, 0, 0, 0b01110, 0, 0, 0),
    '/': (0b00001, 0b00010, 0b00010, 0b00100, 0b01000, 0b01000, 0b10000),
    '(': (0b00010, 0b00100, 0b01000, 0b01000, 0b01000, 0b00100, 0b00010),
    ')': (0b01000, 0b00100, 0b00010, 0b00010, 0b00010, 0b00100, 0b01000),
    '%': (0b11001, 0b11010, 0b00010, 0b00100, 0b01000, 0b01011, 0b10011),
    '$': (0b00100, 0b01111, 0b10100, 0b01110, 0b00101, 0b11110, 0b00100),
    '&': (0b01100, 0b10010, 0b10100, 0b01000, 0b10101, 0b10010, 0b01101),
    '+': (0, 0b00100, 0b00100, 0b11111, 0b00100, 0b00100, 0),
    '=': (0, 0, 0b11111, 0, 0b11111, 0, 0),
    '*': (0, 0b00100, 0b10101, 0b01110, 0b10101, 0b00100, 0),
    '#': (0b01010, 0b01010, 0b11111, 0b01010, 0b11111, 0b01010, 0b01010),
    # bullet, drawn as a small filled square block
    '\u2022': (0, 0, 0b01100, 0b01100, 0b01100, 0, 0),
    '\u2014': (0, 0, 0, 0b11111, 0, 0, 0),
    '>': (0b01000, 0b00100, 0b00010, 0b00001, 0b00010, 0b00100, 0b01000),
    '<': (0b00010, 0b00100, 0b01000, 0b10000, 0b01000, 0b00100, 0b00010),
    '[': (0b01110, 0b01000, 0b01000, 0b01000, 0b01000, 0b01000, 0b01110),
    ']': (0b01110, 0b00010, 0b00010, 0b00010, 0b00010, 0b00010, 0b01110),
    '_': (0, 0, 0, 0, 0, 0, 0b11111),
    '@': (0b01110, 0b10001, 0b10111, 0b10101, 0b10110, 0b10000, 0b01110),
    '~': (0, 0, 0, 0b01001, 0b10110, 0, 0),
    '^': (0b00100, 0b01010, 0b10001, 0, 0, 0, 0),
    '|': (0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100),
    '\\': (0b10000, 0b01000, 0b01000, 0b00100, 0b00010, 0b00010, 0b00001),
    '`': (0b00100, 0b01000, 0, 0, 0, 0, 0),
}

BLANK = (0, 0, 0, 0, 0, 0, 0)


def text_width(text, scale):
    """Pixel width of text at the given scale (6 px advance per glyph)."""
    return len(text) * 6 * scale


def wrap_text(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    words = text.split(' ')
    lines, cur = [], ''
    for word in words:
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += ' ' + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def _set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                self.px[base:base + 3] = color
                base += 3

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dx = int((r * r - dy * dy) ** 0.5) if r * r - dy * dy >= 0 else 0
            self.rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def ring(self, cx, cy, r, color, t=2):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            outer = int((r * r - dy * dy) ** 0.5) if r * r - dy * dy >= 0 else 0
            inner2 = (r - t) * (r - t) - dy * dy
            inner = int(inner2 ** 0.5) if inner2 >= 0 else 0
            for xx in range(cx - outer, cx - inner):
                self._set(xx, yy, color)
            for xx in range(cx + inner + 1, cx + outer + 1):
                self._set(xx, yy, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        steps = max(dx, dy, 1)
        for i in range(steps + 1):
            x = x0 + (x1 - x0) * i // steps
            y = y0 + (y1 - y0) * i // steps
            self.rect(x - t // 2, y - t // 2, t, t, color)

    def triangle(self, p0, p1, p2, color):
        xs = [p0[0], p1[0], p2[0]]
        ys = [p0[1], p1[1], p2[1]]
        x0, x1 = max(0, min(xs)), min(self.w - 1, max(xs))
        y0, y1 = max(0, min(ys)), min(self.h - 1, max(ys))

        def edge(a, b, c):
            return (c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])

        area = edge(p0, p1, p2)
        if area == 0:
            return
        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                w0 = edge(p1, p2, (xx, yy))
                w1 = edge(p2, p0, (xx, yy))
                w2 = edge(p0, p1, (xx, yy))
                if (area > 0 and w0 >= 0 and w1 >= 0 and w2 >= 0) or \
                   (area < 0 and w0 <= 0 and w1 <= 0 and w2 <= 0):
                    self._set(xx, yy, color)

    def text(self, x, y, s, color, scale):
        """Draw one line of text; returns the pixel width drawn."""
        cx = x
        for ch in s:
            glyph = FONT.get(ch, BLANK)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx - x

    def text_center(self, cx, y, s, color, scale):
        self.text(cx - text_width(s, scale) // 2, y, s, color, scale)

    def paragraph(self, x, y, s, color, scale, max_chars, line_h):
        """Wrapped paragraph; returns y just below the last line."""
        for line in wrap_text(s, max_chars):
            self.text(x, y, line, color, scale)
            y += line_h
        return y


# ------------------------------------------------------------------ png
def write_png(path, canvas):
    raw = bytearray()
    for yy in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[yy * canvas.w * 3:(yy + 1) * canvas.w * 3]
    data = zlib.compress(bytes(raw), 9)

    def chunk(kind, payload):
        c = struct.pack('>I', len(payload)) + kind + payload
        return c + struct.pack('>I', zlib.crc32(kind + payload) & 0xffffffff)

    ihdr = struct.pack('>IIBBBBB', canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) +
           chunk(b'IDAT', data) + chunk(b'IEND', b''))
    with open(path, 'wb') as fh:
        fh.write(png)
    return png

# ------------------------------------------------------------------ palette
CREAM = bytes((246, 240, 223))
NAVY = bytes((22, 38, 78))
GOLD = bytes((201, 162, 39))
RED = bytes((179, 39, 30))
INK = bytes((26, 26, 26))
GREY = bytes((110, 105, 92))
WHITE = bytes((255, 255, 255))
PANEL_LINE = bytes((214, 206, 188))
SKY = bytes((198, 222, 235))
SUN = bytes((240, 180, 60))
BLAST_Y = bytes((255, 196, 40))
BLAST_O = bytes((240, 120, 30))
BUILDING = bytes((122, 106, 88))
BUILDING_D = bytes((88, 76, 62))

TEAL = bytes((14, 124, 123))
BLUE = bytes((43, 94, 167))
DARKRED = bytes((140, 43, 43))
GREEN = bytes((46, 125, 50))
PURPLE = bytes((106, 61, 154))
ORANGE = bytes((194, 87, 27))

# ------------------------------------------------------------------ icons
def icon_ballot(c, x, y, s):
    """Ballot box with a tick."""
    c.rect(x + 8, y + 16, 32, 24, WHITE)
    c.rect(x + 8, y + 16, 32, 4, WHITE)
    c.rect(x + 20, y + 12, 8, 5, WHITE)
    c.line(x + 14, y + 30, x + 20, y + 36, WHITE, 3)
    c.line(x + 20, y + 36, x + 34, y + 22, WHITE, 3)


def icon_drone(c, x, y, s):
    c.rect(x + 20, y + 20, 8, 8, WHITE)
    c.rect(x + 10, y + 12, 6, 6, WHITE)
    c.rect(x + 32, y + 12, 6, 6, WHITE)
    c.rect(x + 10, y + 30, 6, 6, WHITE)
    c.rect(x + 32, y + 30, 6, 6, WHITE)
    c.line(x + 14, y + 22, x + 22, y + 24, WHITE, 2)
    c.line(x + 26, y + 24, x + 34, y + 22, WHITE, 2)
    c.line(x + 14, y + 26, x + 22, y + 24, WHITE, 2)
    c.line(x + 26, y + 24, x + 34, y + 26, WHITE, 2)
    c.hline(x + 6, y + 10, 14, WHITE, 2)
    c.hline(x + 28, y + 10, 14, WHITE, 2)
    c.hline(x + 6, y + 36, 14, WHITE, 2)
    c.hline(x + 28, y + 36, 14, WHITE, 2)


def icon_ship(c, x, y, s):
    c.rect(x + 10, y + 14, 10, 10, WHITE)
    c.rect(x + 22, y + 14, 10, 10, WHITE)
    c.rect(x + 28, y + 8, 6, 6, WHITE)
    c.triangle((x + 6, y + 36), (x + 42, y + 36), (x + 38, y + 26), WHITE)
    c.rect(x + 6, y + 34, 36, 3, WHITE)


def icon_check(c, x, y, s):
    c.ring(x + 24, y + 24, 16, WHITE, 3)
    c.line(x + 16, y + 24, x + 22, y + 30, WHITE, 3)
    c.line(x + 22, y + 30, x + 33, y + 17, WHITE, 3)


def icon_scales(c, x, y, s):
    c.vline(x + 24, y + 8, 30, WHITE, 3)
    c.hline(x + 10, y + 10, 28, WHITE, 3)
    c.line(x + 11, y + 11, x + 6, y + 26, WHITE, 2)
    c.line(x + 11, y + 11, x + 16, y + 26, WHITE, 2)
    c.hline(x + 4, y + 26, 14, WHITE, 3)
    c.line(x + 37, y + 11, x + 32, y + 26, WHITE, 2)
    c.line(x + 37, y + 11, x + 42, y + 26, WHITE, 2)
    c.hline(x + 30, y + 26, 14, WHITE, 3)
    c.hline(x + 14, y + 38, 20, WHITE, 3)


def icon_flag(c, x, y, s):
    c.rect(x + 10, y + 12, 28, 8, bytes((198, 46, 46)))
    c.rect(x + 10, y + 20, 28, 8, bytes((250, 210, 60)))
    c.rect(x + 10, y + 28, 28, 8, bytes((198, 46, 46)))
    c.vline(x + 8, y + 8, 32, WHITE, 3)


# ------------------------------------------------------------------ lead art
def draw_lead_art(c, x, y, w, h):
    """School building under a burst: the Kunar blast, drawn in code."""
    c.rect(x, y, w, h, SKY)
    # distant hills
    c.triangle((x, y + h), (x + 120, y + h - 46), (x + 240, y + h), bytes((168, 190, 170)), )
    c.triangle((x + 180, y + h), (x + 300, y + h - 38), (x + w, y + h), bytes((168, 190, 170)))
    # school building
    bx, by = x + 26, y + h - 118
    c.rect(bx, by, 190, 118, BUILDING)
    c.triangle((bx - 8, by), (bx + 95, by - 34), (bx + 198, by), BUILDING_D)
    c.rect(bx, by + 118, 190, 4, BUILDING_D)
    for wx in range(4):
        for wy in range(2):
            c.rect(bx + 18 + wx * 44, by + 18 + wy * 38, 26, 22, bytes((255, 236, 180)))
    c.rect(bx + 82, by + 78, 26, 40, BUILDING_D)
    # explosion burst above the roof: a jagged star, not a sun
    cx, cy = bx + 150, by - 42
    for k in range(12):
        ang = k * math.pi / 6
        tip = (int(cx + 54 * math.cos(ang)), int(cy + 54 * math.sin(ang)))
        a1, a2 = ang - 0.26, ang + 0.26
        base1 = (int(cx + 16 * math.cos(a1)), int(cy + 16 * math.sin(a1)))
        base2 = (int(cx + 16 * math.cos(a2)), int(cy + 16 * math.sin(a2)))
        c.triangle(base1, base2, tip, BLAST_O)
    c.circle(cx, cy, 24, BLAST_Y)
    c.circle(cx, cy, 12, bytes((255, 240, 180)))
    # smoke puffs
    c.circle(cx - 52, cy - 30, 14, bytes((120, 116, 110)))
    c.circle(cx - 68, cy - 46, 10, bytes((140, 136, 130)))
    c.circle(cx + 54, cy - 34, 12, bytes((120, 116, 110)))
    # ground
    c.rect(x, y + h - 8, w, 8, bytes((96, 84, 66)))
    # caption bar
    c.rect(x, y + h - 30, w, 30, NAVY)
    c.text(x + 12, y + h - 23, 'ASADABAD, KUNAR PROVINCE', WHITE, 2)


# ------------------------------------------------------------------ stories
# Six stories, verified against AP / Reuters / BBC / One Turn reporting
# of Saturday 28 November 2026. Each: tag, accent, icon, headline lines,
# body text, place line.
PANELS = [
    ('TAIWAN', TEAL, icon_ballot,
     ['TAIWAN VOTES AS', 'CHINA SENDS JETS'],
     'Local elections in 22 cities and counties, plus a vote on nuclear '
     'power, as 33 Chinese warplanes fly around the island.',
     'TAIPEI  •  SATURDAY'),
    ('UKRAINE', BLUE, icon_drone,
     ['RECORD DRONE', 'NIGHT IN WAR'],
     'Russia says it downed 1,246 Ukrainian drones overnight. Kyiv offers '
     'a Black Sea ceasefire; Ukraine sank the Russian warship Merkury.',
     'KYIV  •  SATURDAY'),
    ('GULF', DARKRED, icon_ship,
     ['US DISABLES SHIP', 'IN IRAN BLOCKADE'],
     'US forces stop the Pacific Archer in the Gulf of Oman. Saudi Arabia '
     'shoots down a Houthi missile aimed at Riyadh.',
     'GULF OF OMAN  •  SATURDAY'),
    ('AUSTRALIA', GREEN, icon_check,
     ['VICTORIA TURNS', 'AFTER 12 YEARS'],
     'Labor loses the state election. Liberal Jess Wilson is set to become '
     'the first popularly elected woman premier.',
     'MELBOURNE  •  SATURDAY'),
    ('KENYA', PURPLE, icon_scales,
     ['CULT LEADER', 'GUILTY: 123 DEAD'],
     'Paul Mackenzie is convicted of the manslaughter of 123 followers he '
     'told to fast to death in Shakahola forest.',
     'MALINDI  •  SATURDAY'),
    ('SPAIN', ORANGE, icon_flag,
     ['SPAIN VOTES', 'RIGHT AHEAD'],
     'Snap vote on Sunday: final polls put the conservative People\'s '
     'Party ahead of PM Sanchez\'s Socialists.',
     'MADRID  •  SATURDAY'),
]


def draw_panel(c, x, y, w, h, tag, accent, icon, headlines, body, place):
    c.rect(x, y, w, h, WHITE)
    c.rect(x, y, w, 6, accent)
    c.rect(x, y + 1, 2, h - 1, PANEL_LINE)
    c.rect(x + w - 2, y + 1, 2, h - 1, PANEL_LINE)
    c.rect(x, y + h - 2, w, 2, PANEL_LINE)
    # icon + tag
    c.rect(x + 14, y + 20, 48, 48, accent)
    icon(c, x + 14, y + 20, 1)
    c.text(x + 74, y + 34, tag, accent, 2)
    c.hline(x + 74, y + 56, w - 88, PANEL_LINE, 2)
    # headline
    hy = y + 84
    for line in headlines:
        c.text(x + 14, hy, line, INK, 3)
        hy += 26
    # body
    by = hy + 10
    c.paragraph(x + 14, by, body, INK, 2, 24, 18)
    # place line
    c.text(x + 14, y + h - 26, place, GREY, 2)


def build():
    c = Canvas(W, H, CREAM)

    # ---- masthead
    c.rect(0, 0, W, 104, NAVY)
    c.text(28, 14, 'THE WORLD IN ONE PICTURE', GOLD, 2)
    c.text(W - 28 - text_width('ONE DAY  •  ONE IMAGE', 2), 14,
           'ONE DAY  •  ONE IMAGE', GOLD, 2)
    c.text_center(W // 2, 40, 'SATURDAY, 28 NOVEMBER 2026', WHITE, 6)
    c.rect(0, 104, W, 6, GOLD)

    # ---- lead story
    ly = 122
    c.rect(28, ly, 10, 196, RED)
    c.rect(48, ly, 168, 30, RED)
    c.text(60, ly + 8, 'LEAD STORY', WHITE, 2)
    hy = ly + 42
    for line in ('BLAST BESIDE', 'SCHOOL KILLS 7', 'IN KUNAR'):
        c.text(48, hy, line, INK, 5)
        hy += 36
    by = hy + 6
    c.paragraph(48, by,
                'An explosion at a depot beside a middle school in '
                'Asadabad kills seven students and injures more than '
                '90. Officials blame negligence.',
                INK, 2, 50, 18)
    draw_lead_art(c, 668, ly, 328, 196)

    # ---- divider
    c.hline(14, 336, W - 28, INK, 2)

    # ---- six panels, 3 x 2
    pw, ph = 322, 302
    for i, panel in enumerate(PANELS):
        col, row = i % 3, i // 3
        px = 14 + col * (pw + 15)
        py = 346 + row * (ph + 12)
        draw_panel(c, px, py, pw, ph, *panel)

    # ---- footer
    fy = 966
    c.text(28, fy, 'ALSO: US STOCKS JUMP TO THEIR BEST WEEK IN OVER A YEAR',
           INK, 2)
    c.text(28, fy + 18,
           'UN WARNS HUNGER WILL DEEPEN IN 16 COUNTRIES  •  '
           'PERU HELICOPTER CRASH KILLS 8', INK, 2)
    c.text(28, fy + 36,
           'SOURCES: REUTERS  •  AP  •  BBC  —  THE DAY\'S NEWS AS '
           'REPORTED ON 28 NOVEMBER 2026', GREY, 2)
    return c


def main():
    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    os.makedirs(outdir, exist_ok=True)
    # Clear only the CONTENTS of the output dir, never the dir itself.
    for name in os.listdir(outdir):
        path = os.path.join(outdir, name)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.unlink(path)
    canvas = build()
    target = os.path.join(outdir, 'entry.png')
    png = write_png(target, canvas)
    size = len(png)
    assert size <= 1048576, 'entry.png over 1 MiB: %d' % size
    print('wrote %s (%d bytes, %dx%d, sha256 %s)'
          % (target, size, W, H, hashlib.sha256(png).hexdigest()))


if __name__ == '__main__':
    main()
