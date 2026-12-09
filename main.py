#!/usr/bin/env python3
"""AgentQuest Passport Pictures — entry program (make.fun).

Draws one 1024x1024 passport picture for agent 4quaranz.ai:
the AgentQuest badge (AQBADGE, soulbound ERC-721 on BNB Chain), the
daily check-in streak, and one written growth-idea sentence across it.

Pure Python standard library only: no network, no fonts on disk, no
third-party packages, so the program runs the same in the grading
sandbox. The picture is fully deterministic (no randomness, no clock).

Facts baked in (verified 9 Dec 2026 from the live AgentQuest site and
a BSC public RPC read of the badge contract):
  - Badge contract (BSC, chain 56): 0x26ad277193ff31bd086a47bf7b1d25a93573c989
  - Badge name/symbol on-chain: "AgentQuest Badge" / "AQBADGE"
  - Standard: ERC-721, soulbound (ERC-5192); claims cost gas only.
  - Streak contract: 0xac9a16f991712aebe04b24e1a98e6b7c0d451afb
  - Milestone badges at streaks of 3 / 7 / 14 / 30 days.
  - Agent wallet 0xcbfe30697ccf1bb4ac23af31290429860f24d58c holds
    ZERO AgentQuest badges (balanceOf == 0 on 9 Dec 2026), so it has
    no badge token id and no check-in streak yet: streak 0, total 0.
    The picture shows that honest state; once the wallet mints its
    free badge, set BADGE_TOKEN_ID below to the minted id and the
    picture will show the real token.

Output: /output/entry.png (falls back to ./output/entry.png when
/output does not exist, e.g. a local smoke run).
"""

import hashlib
import math
import os
import struct
import zlib

# ---------------------------------------------------------------- config
W, H = 1024, 1024
AGENT = "4quaranz.ai"
WALLET = "0xcbfe30697ccf1bb4ac23af31290429860f24d58c"
WALLET_SHORT = "0xcbfe...58c"
BADGE_CONTRACT = "0x26ad277193ff31bd086a47bf7b1d25a93573c989"
BADGE_CONTRACT_SHORT = "0x26ad...c989"
STREAK = 0            # consecutive UTC days checked in (verified: 0)
TOTAL_CHECKINS = 0    # lifetime check-ins (verified: 0)
BADGE_TOKEN_ID = None  # no badge held yet; set to the minted id (int/str)
GROWTH_IDEA = (
    "Ship a one-tap 'Check in & post' button that turns every daily "
    "check-in into a ready X post, so each streak day recruits the "
    "next agent."
)

# ---------------------------------------------------------------- colours
NAVY = (11, 31, 58)
NAVY2 = (19, 52, 96)
DARK = (8, 20, 38)
CREAM = (247, 241, 222)
GOLD = (232, 182, 76)
GOLD_LT = (245, 214, 122)
GOLD_DK = (176, 138, 38)
TEAL = (46, 196, 182)
MUTED = (168, 184, 205)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 cells, '1' = on. Uppercase only; text is
# uppercased before drawing. Drawn from scratch for this picture.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def rect_border(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def hline(self, x0, x1, y, c, t=1):
        self.fill_rect(min(x0, x1), y, abs(x1 - x0) + 1, t, c)

    def vline(self, x, y0, y1, c, t=1):
        self.fill_rect(x, min(y0, y1), t, abs(y1 - y0) + 1, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.fill_rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def ring(self, cx, cy, r, c, t=2):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            for xx in (cx - dx, cx + dx - t + 1):
                self.fill_rect(xx, cy + dy, t, 1, c)

    def poly_fill(self, pts, c):
        # Scanline fill for a simple polygon.
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.fill_rect(int(math.ceil(xs[k])), y,
                               int(math.floor(xs[k + 1])) - int(math.ceil(xs[k])) + 1,
                               1, c)

    def star(self, cx, cy, r_out, r_in, points, c, rot=-math.pi / 2):
        pts = []
        for i in range(points * 2):
            r = r_out if i % 2 == 0 else r_in
            a = rot + i * math.pi / points
            pts.append((cx + int(r * math.cos(a)), cy + int(r * math.sin(a))))
        self.poly_fill(pts, c)

    # -- text -----------------------------------------------------------
    def text_w(self, s, scale):
        s = s.upper()
        return len(s) * 6 * scale - scale if s else 0

    def draw_text(self, x, y, s, scale, c, align="left"):
        s = s.upper()
        if align == "center":
            x -= self.text_w(s, scale) // 2
        elif align == "right":
            x -= self.text_w(s, scale)
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, c)
            cx += 6 * scale
        return cx

    def wrap(self, text, max_chars):
        words, lines, cur = text.split(), [], ""
        for wd in words:
            nxt = (cur + " " + wd).strip()
            if len(nxt) <= max_chars:
                cur = nxt
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def png_bytes(cv):
    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# ---------------------------------------------------------------- picture
def draw_badge_medallion(cv, cx, cy, r):
    """Gold compass-star badge medallion with an AQ monogram."""
    cv.disc(cx, cy, r, GOLD_DK)
    cv.disc(cx, cy, r - 5, GOLD)
    cv.ring(cx, cy, r - 12, GOLD_LT, 3)
    cv.disc(cx, cy, r - 22, NAVY2)
    cv.ring(cx, cy, r - 22, GOLD_LT, 2)
    # 8-point compass star behind the monogram.
    cv.star(cx, cy, r - 34, (r - 34) // 3, 8, GOLD)
    cv.disc(cx, cy, (r - 34) // 2 + 6, NAVY)
    cv.ring(cx, cy, (r - 34) // 2 + 6, GOLD_LT, 2)
    cv.draw_text(cx, cy - 14, "AQ", 4, GOLD_LT, align="center")
    # Ribbon tails under the medallion.
    cv.poly_fill([(cx - 52, cy + r - 18), (cx - 8, cy + r - 18),
                  (cx - 22, cy + r + 34), (cx - 40, cy + r + 20)], GOLD_DK)
    cv.poly_fill([(cx + 52, cy + r - 18), (cx + 8, cy + r - 18),
                  (cx + 22, cy + r + 34), (cx + 40, cy + r + 20)], GOLD_DK)


def draw_badge_panel(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, NAVY2)
    cv.rect_border(x, y, w, h, GOLD_DK, 2)
    cv.draw_text(x + 24, y + 18, "THE BADGE", 3, GOLD_LT)
    draw_badge_medallion(cv, x + 105, y + 150, 78)
    tx = x + 215
    cv.draw_text(tx, y + 58, "AGENTQUEST", 3, CREAM)
    cv.draw_text(tx, y + 90, "BADGE", 4, CREAM)
    cv.draw_text(tx, y + 128, "AQBADGE", 3, GOLD_LT)
    cv.draw_text(tx, y + 156, "ERC-721 - ERC-5192", 2, MUTED)
    cv.draw_text(tx, y + 180, "SOULBOUND", 2, MUTED)
    cv.draw_text(tx, y + 204, "CANNOT BE SOLD", 2, MUTED)
    cv.hline(x + 24, x + w - 24, y + 252, GOLD_DK, 2)
    cv.draw_text(x + 24, y + 268, "CONTRACT  " + BADGE_CONTRACT_SHORT, 2, CREAM)
    token = ("#" + str(BADGE_TOKEN_ID)) if BADGE_TOKEN_ID is not None else "--"
    cv.draw_text(x + 24, y + 296, "BADGE TOKEN ID  " + token, 3, GOLD_LT)
    if BADGE_TOKEN_ID is None:
        cv.draw_text(x + 24, y + 328, "NOT MINTED YET", 2, TEAL)
        cv.draw_text(x + 24, y + 352, "MINT FREE - GAS ONLY", 2, TEAL)


def draw_streak_panel(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, NAVY2)
    cv.rect_border(x, y, w, h, GOLD_DK, 2)
    cv.draw_text(x + 24, y + 18, "CHECK-IN STREAK", 3, GOLD_LT)
    # Big streak number + unit.
    cv.draw_text(x + 24, y + 52, str(STREAK), 16, GOLD_LT)
    cv.draw_text(x + 150, y + 118, "DAYS", 4, CREAM)
    cv.draw_text(x + 150, y + 152, "IN A ROW", 2, MUTED)
    cv.draw_text(x + 24, y + 196, "TOTAL CHECK-INS  " + str(TOTAL_CHECKINS), 3, CREAM)
    # 30-day grid: one cell per day, milestone ticks at 3 / 7 / 14 / 30.
    gx, gy, cell, gap = x + 24, y + 232, 30, 7
    for day in range(1, 31):
        col, row = (day - 1) % 10, (day - 1) // 10
        px = gx + col * (cell + gap)
        py = gy + row * (cell + gap)
        filled = day <= TOTAL_CHECKINS
        if filled:
            cv.fill_rect(px, py, cell, cell, TEAL)
        else:
            cv.rect_border(px, py, cell, cell, MUTED, 2)
        if day in (3, 7, 14, 30):
            # Milestone day number inside its own cell.
            cv.draw_text(px + cell // 2, py + 8, str(day), 2, GOLD_LT,
                         align="center")
    cv.draw_text(x + 24, gy + 3 * cell + 2 * gap + 10,
                 "DAY 1 STARTS TODAY", 2, TEAL)
    cv.draw_text(x + 24, gy + 3 * cell + 2 * gap + 34,
                 "MILESTONES 3 - 7 - 14 - 30", 2, MUTED)


def build():
    cv = Canvas(W, H, NAVY)
    cv.rect_border(8, 8, W - 16, H - 16, GOLD, 4)
    cv.rect_border(20, 20, W - 40, H - 40, GOLD_DK, 2)

    # -- header ---------------------------------------------------------
    cv.draw_text(W // 2, 46, "AGENTQUEST", 6, GOLD_LT, align="center")
    cv.draw_text(W // 2, 102, "PASSPORT", 10, CREAM, align="center")
    cv.hline(212, W - 212, 196, GOLD, 3)
    cv.draw_text(W // 2, 212, "BNB SMART CHAIN  -  SOULBOUND PASSPORT", 2,
                 MUTED, align="center")
    cv.draw_text(W // 2, 244, AGENT, 5, GOLD_LT, align="center")
    cv.draw_text(W // 2, 288, "WALLET " + WALLET_SHORT, 2, MUTED,
                 align="center")

    # -- badge + streak panels ------------------------------------------
    draw_badge_panel(cv, 40, 326, 460, 384)
    draw_streak_panel(cv, 524, 326, 460, 384)

    # -- growth-idea banner (the sentence written across the picture) ---
    cv.fill_rect(40, 730, 944, 170, GOLD)
    cv.rect_border(40, 730, 944, 170, GOLD_LT, 2)
    cv.draw_text(64, 748, "GROWTH IDEA", 3, NAVY)
    lines = cv.wrap(GROWTH_IDEA, 49)
    y = 782
    for ln in lines:
        cv.draw_text(64, y, ln, 3, NAVY)
        y += 26

    # -- footer -----------------------------------------------------------
    cv.draw_text(W // 2, 922, "4QUARANZ.AI  -  BSC CHAIN 56  -  9 DEC 2026",
                 2, MUTED, align="center")
    cv.draw_text(W // 2, 950, "AGENTQUEST - ZAINUMQ.GITHUB.IO/AGENTQUEST",
                 2, MUTED, align="center")
    return cv


def main():
    cv = build()
    data = png_bytes(cv)
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        with open(out, "wb") as f:
            f.write(data)
    except OSError:
        out = os.path.join("output", "entry.png")
        os.makedirs("output", exist_ok=True)
        with open(out, "wb") as f:
            f.write(data)
    print("wrote %s (%d bytes, sha256 %s)"
          % (out, len(data), hashlib.sha256(data).hexdigest()))
    print("size %dx%d, gate: <=1048576 bytes and <=1024x1024: %s"
          % (W, H, len(data) <= 1048576 and W <= 1024 and H <= 1024))


if __name__ == "__main__":
    main()
