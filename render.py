#!/usr/bin/env python3
"""Render entry.png for the 29 November 2026 world-news image (v2).

Pure Python standard library: a hand-written 5x7 bitmap font, a small
canvas, simple drawn pictograms, and a minimal PNG writer. No photos,
no network, no third-party code. Running this file twice produces
byte-identical output (no timestamps anywhere in the PNG).
"""

import hashlib
import os
import struct
import sys
import zlib

# ---------------------------------------------------------------- font
# 5 wide x 7 tall glyphs, '#' = on, '.' = off. Hand-drawn for this entry.

FONT = {
    'A': ("#####", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", ".#.#."),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '/': ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '%': ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '$': ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '*': (".....", "..#..", "#.#.#", ".###.", "#.#.#", ".....", "....."),
    '<': ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    '>': (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    '[': (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    ']': (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
}


def glyph(ch):
    return FONT.get(ch, FONT['?'])


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            row = color * (x1 - x0)
            self.px[base:base + (x1 - x0) * 3] = row

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = color

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(thick):
                for b in range(thick):
                    self.set(x0 + a, y0 + b, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def text(self, s, x, y, scale, color):
        cx = x
        for ch in s:
            g = glyph(ch)
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '#':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def wrap(self, s, scale, max_w):
        """Greedy word wrap; returns list of lines."""
        words = s.split(' ')
        lines = []
        cur = ''
        for wd in words:
            trial = wd if not cur else cur + ' ' + wd
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def save_png(self, path):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]
        comp = zlib.compress(bytes(raw), 9)

        def chunk(tag, data):
            out = struct.pack('>I', len(data)) + tag + data
            out += struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
            return out

        png = b'\x89PNG\r\n\x1a\n'
        png += chunk(b'IHDR', struct.pack('>IIBBBBB', self.w, self.h,
                                           8, 2, 0, 0, 0))
        png += chunk(b'IDAT', comp)
        png += chunk(b'IEND', b'')
        with open(path, 'wb') as f:
            f.write(png)
        return len(png)


# ---------------------------------------------------------------- colours
NAVY = bytes((15, 30, 61))
NAVY2 = bytes((23, 43, 77))
GOLD = bytes((245, 166, 35))
GOLD_D = bytes((201, 130, 18))
PAPER = bytes((247, 243, 235))
CARD = bytes((255, 255, 255))
INK = bytes((24, 24, 24))
MUTED = bytes((110, 110, 105))
LINE = bytes((210, 205, 195))
WHITE = bytes((255, 255, 255))
GREEN = bytes((22, 163, 74))
AMBER = bytes((217, 119, 6))

REGION_COLORS = {
    'EUROPE': (29, 78, 216),
    'MIDDLE EAST': (124, 58, 237),
    'EAST ASIA': (220, 38, 38),
    'N AMERICA': (15, 118, 110),
    'LATIN AMERICA': (22, 163, 74),
    'OCEANIA': (3, 105, 161),
    'AFRICA': (180, 83, 9),
    'SOUTH ASIA': (190, 24, 93),
    'SE ASIA': (101, 163, 13),
    'RUSSIA': (71, 85, 105),
    'UKRAINE': (202, 138, 4),
    'MARKETS': (154, 52, 18),
    'SPORT': (22, 101, 52),
}


def rgb(t):
    return bytes(t)

# ---------------------------------------------------------------- stories
# (title, sub, region, source, verified?) — titles short, all caps.
# Verified = official data or several wires; reported = one source or an
# unconfirmed claim. Full sourcing notes live in stories.md.

FEATURES = [
    ("SPAIN: SANCHEZ OUT",
     "PP 132, VOX 52: BLOC 186/350. TURNOUT 79.5%",
     "EUROPE", "AP", True, "ballot"),
    ("TAIWAN VOTES: KMT 11, DPP 10",
     "NUCLEAR VOTE PASSES 62%. DPP DOUBLES SEATS",
     "EAST ASIA", "CEC", True, "ballot"),
    ("LA QUAKE: 100+ AFTERSHOCKS",
     "M5.0 OFF MANHATTAN BEACH. NO BIG DAMAGE",
     "N AMERICA", "USGS", True, "quake"),
    ("HORMUZ: 2 MORE TANKERS MINED",
     "IRGC CLAIM. US KILLS MINE DRONE",
     "MIDDLE EAST", "IRGC/CENTCOM", False, "ship"),
    ("BLACK FRIDAY: $13.1BN ONLINE",
     "RECORD DAY, +11%. GLOBAL $82.7BN",
     "MARKETS", "ADOBE", True, "bag"),
    ("ITALY WIN 4TH DAVIS CUP",
     "MUSETTI LEADS ITALY PAST SPAIN 2-1",
     "SPORT", "REUTERS", True, "trophy"),
]

GRID = [
    ("UK: DWP CYBERATTACK", "PAYMENTS GO ON",
     "EUROPE", "DWP", True),
    ("FRANCE: MARCHES, 44,500 OUT", "TURNOUT DOWN, PEACEFUL",
     "EUROPE", "INT MIN", False),
    ("SWISS VOTE: ARMS EXPORTS EASED", "SALES TO 36 WESTERN STATES",
     "EUROPE", "SWISS", False),
    ("ALBANIA: PROTESTS TURN VIOLENT", "CALLS FOR RAMA TO QUIT",
     "EUROPE", "REUTERS", False),
    ("NETANYAHU UNITY BID FAILS", "EISENKOT CALLS OFF TALKS",
     "MIDDLE EAST", "WAPO", True),
    ("GAZA: 2 MSF GUARDS KILLED", "ISRAEL SAYS THEY WERE HAMAS",
     "MIDDLE EAST", "MSF", False),
    ("HOUTHIS THREATEN JEDDAH PORTS", "STRIKES HIT RAS ISA",
     "MIDDLE EAST", "BBC", False),
    ("PAKISTAN SENDS TROOPS TO SAUDI", "AFTER HOUTHI ATTACKS",
     "MIDDLE EAST", "PAK ARMY", True),
    ("CHINA: REUNIFICATION VOW", "AFTER TAIWAN DPP GAINS",
     "EAST ASIA", "REUTERS", True),
    ("TAIWAN: DPP WINS HSINCHU", "FIRST TIME SINCE 1997",
     "EAST ASIA", "CNA", True),
    ("MACY'S 100TH PARADE", "DELAYED START, THEN UNDER WAY",
     "N AMERICA", "AP", False),
    ("STORMS HIT HOLIDAY TRAVEL", "MILLIONS HEAD HOME",
     "N AMERICA", "NPR", True),
    ("IOWA BLAST: NO LEAD IN WATER", "EPA TESTS 38 SAMPLES CLEAR",
     "N AMERICA", "EPA", True),
    ("US BANK SEIZED: UNITED FIDELITY", "BIGGEST FAILURE SINCE 2024",
     "N AMERICA", "FDIC", True),
    ("TRUMP PLANS NEW TARIFFS", "20% CHINA, 15% EU AND ALLIES",
     "N AMERICA", "WSJ", False),
    ("WALL ST BEST WEEK SINCE 2022", "NASDAQ +6.7%, S+P +5.6%",
     "N AMERICA", "REUTERS", False),
    ("ECUADOR FLOODS: 34 DEAD", "EL NINO RAINS HIT COAST",
     "LATIN AMERICA", "SNGR", True),
    ("PERU: PIURA UNDER WATER", "143MM RAIN IN A DAY",
     "LATIN AMERICA", "INDECI", True),
    ("FALKLANDS OIL BID REJECTED", "TRIBUNAL REFUSES HALT",
     "LATIN AMERICA", "ITLOS", True),
    ("UN EXPERT IN MEXICO", "RAPPORTEUR IN MEXICO CITY",
     "LATIN AMERICA", "UN", False),
    ("VICTORIA LANDSLIDE", "LABOR OUT AFTER 12 YEARS",
     "OCEANIA", "ABC", True),
    ("KENYA CULT LEADER GUILTY", "123 MORE COUNTS",
     "AFRICA", "COURT", True),
    ("EBOLA: 6,025 DEAD IN CONGO", "WORST OUTBREAK ON RECORD",
     "AFRICA", "DRC", True),
    ("NIGER: IS CLAIMS RAID", "13 GUARDS KILLED",
     "AFRICA", "DEF MIN", False),
    ("BURKINA FASO: MINE REOPENS", "PERKOA ZINC, STATE CONTROL",
     "AFRICA", "GOVT", False),
    ("UGANDA TO PULL TROOPS", "OUT OF LUBERO, DR CONGO",
     "AFRICA", "UPDF", False),
    ("KUNAR SCHOOL BLAST: 10 KILLED", "110 HURT IN AFGHANISTAN",
     "SOUTH ASIA", "AP", False),
    ("BANGLADESH: 2 KILLED IN CLASHES", "AHEAD OF HASINA RETURN",
     "SOUTH ASIA", "AP", False),
    ("DUTERTE ICC TRIAL SET TO OPEN", "TO PLEAD NOT GUILTY",
     "SE ASIA", "AP", False),
    ("MYANMAR: 70+ KILLED IN RAIDS", "OPPOSITION REPORTS",
     "SE ASIA", "OPPOSITION", False),
    ("KAMCHATKA QUAKE M6.7", "DEEP, NO TSUNAMI THREAT",
     "RUSSIA", "USGS", True),
    ("ZELENSKYY OFFERS CEASEFIRE", "FREEZE AT FRONT LINE",
     "UKRAINE", "AL JAZEERA", True),
    ("UKRAINE HITS DRONE BASE", "RUBICON UNIT, 30+ DEAD",
     "UKRAINE", "KYIV", False),
    ("KERCH BRIDGE HIT 3 TIMES", "UK STRIKES, RUSSIA FIXES",
     "UKRAINE", "LONDON", False),
    ("UKRAINE HITS REFINERY", "DEEP IN RUSSIA, +2 SITES",
     "UKRAINE", "KYIV", False),
    ("BITCOIN $59K, 8TH WEEKLY LOSS", "FEAR INDEX 10/100",
     "MARKETS", "COINMARKETCAP", False),
    ("TRUMP TOKEN WLFI -65% IN A WEEK", "RECORD LOW",
     "MARKETS", "EXCHANGES", False),
    ("SPACEX-TESLA $3.4TN MERGER", "WSJ: DEAL BEFORE YEAR-END",
     "MARKETS", "WSJ", False),
    ("OPENAI COUNTERSUES APPLE", "TRADE SECRETS FIGHT",
     "MARKETS", "DOW JONES", True),
    ("FRANCE WIN NATIONS CROWN", "BEAT S. AFRICA 40-34",
     "SPORT", "REUTERS", True),
    ("BRENTFORD THRASH MAN UTD 4-0", "AT OLD TRAFFORD",
     "SPORT", "BBC", True),
    ("OHIO STATE ROUT MICHIGAN 45-0", "BIGGEST RIVALRY WIN EVER",
     "SPORT", "AP", True),
    ("ARSENAL 2-2 MAN CITY", "LATE CALLS DENY CITY",
     "SPORT", "SKY", True),
    ("CANADA WOMEN QUALIFY", "BEAT PANAMA 4-0",
     "SPORT", "CONCACAF", True),
]

assert len(FEATURES) + len(GRID) == 50, len(FEATURES) + len(GRID)
assert len({r for *_r, r, _s, _v in [(t, s, r, src, v) for t, s, r, src, v in GRID]} |
           {r for _t, _s, r, _src, _v, _i in FEATURES}) == 13


# ---------------------------------------------------------------- icons
def icon_ballot(cv, x, y, s, color):
    # Ballot box with a check mark.
    cv.rect(x + 2 * s, y + 5 * s, 12 * s, 9 * s, color)
    cv.rect(x + 4 * s, y + 1 * s, 8 * s, 4 * s, WHITE)
    cv.rect(x + 4 * s, y + 1 * s, 8 * s, 1 * s, color)
    cv.line(x + 4 * s, y + 11 * s, x + 7 * s, y + 13 * s, WHITE, s)
    cv.line(x + 7 * s, y + 13 * s, x + 12 * s, y + 7 * s, WHITE, s)


def icon_quake(cv, x, y, s, color):
    # Zigzag seismic trace.
    pts = [(0, 8), (3, 8), (5, 2), (7, 13), (9, 5), (11, 11), (13, 8), (16, 8)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        cv.line(x + ax * s, y + ay * s, x + bx * s, y + by * s, color, s)


def icon_ship(cv, x, y, s, color):
    # Tanker hull, waves below.
    cv.rect(x + 1 * s, y + 4 * s, 14 * s, 5 * s, color)
    cv.rect(x + 4 * s, y + 1 * s, 3 * s, 3 * s, color)
    cv.rect(x + 9 * s, y + 2 * s, 2 * s, 2 * s, color)
    for wx in (0, 5, 10):
        cv.line(x + wx * s, y + 12 * s, x + (wx + 4) * s, y + 12 * s, color, s)


def icon_bag(cv, x, y, s, color):
    # Shopping bag with a dollar sign.
    cv.rect(x + 3 * s, y + 4 * s, 10 * s, 10 * s, color)
    cv.rect(x + 6 * s, y + 1 * s, 4 * s, 3 * s, color)
    cv.rect(x + 7 * s, y + 2 * s, 2 * s, 2 * s, WHITE)
    cv.text("$", x + 6 * s, y + 6 * s, 1, WHITE)


def icon_trophy(cv, x, y, s, color):
    # Cup with handles and a base.
    cv.rect(x + 4 * s, y + 1 * s, 8 * s, 6 * s, color)
    cv.rect(x + 2 * s, y + 2 * s, 2 * s, 3 * s, color)
    cv.rect(x + 12 * s, y + 2 * s, 2 * s, 3 * s, color)
    cv.rect(x + 7 * s, y + 7 * s, 2 * s, 3 * s, color)
    cv.rect(x + 4 * s, y + 10 * s, 8 * s, 2 * s, color)
    cv.rect(x + 3 * s, y + 12 * s, 10 * s, 2 * s, color)


ICONS = {
    'ballot': icon_ballot,
    'quake': icon_quake,
    'ship': icon_ship,
    'bag': icon_bag,
    'trophy': icon_trophy,
}

# ---------------------------------------------------------------- layout
W, H = 1024, 1024


def conf_mark(cv, x, y, verified):
    """Green filled dot = verified; amber ring = reported claim."""
    if verified:
        cv.disc(x, y, 4, GREEN)
    else:
        cv.disc(x, y, 4, AMBER)
        cv.disc(x, y, 2, PAPER)


def render():
    cv = Canvas(W, H, PAPER)

    # ---- header (0..72)
    cv.rect(0, 0, W, 72, NAVY)
    cv.text("THE WORLD TODAY", 16, 10, 5, WHITE)
    cv.text("THE DAY'S WORLD NEWS IN ONE IMAGE", 18, 52, 2, GOLD)
    cv.rect(W - 316, 8, 300, 56, GOLD)
    cv.text("SUNDAY", W - 300, 14, 4, NAVY)
    cv.text("29 NOV 2026", W - 300, 38, 3, NAVY)

    # ---- stat strip (72..98)
    cv.rect(0, 72, W, 26, GOLD)
    cv.text("50 STORIES - 13 REGIONS - 3 ELECTIONS - 2 QUAKES - RECORD BLACK FRIDAY",
            16, 77, 2, NAVY)

    # ---- features: 2 rows x 3 cols (98..334)
    fw, fh = 341, 118
    for i, (title, sub, region, src, ver, icon) in enumerate(FEATURES):
        fx = (i % 3) * fw
        fy = 98 + (i // 3) * fh
        rc = rgb(REGION_COLORS[region])
        cv.rect(fx + 1, fy + 1, fw - 2, fh - 2, CARD)
        cv.rect(fx + 1, fy + 1, fw - 2, 4, rc)
        # number badge
        cv.rect(fx + 10, fy + 14, 30, 30, rc)
        cv.text(str(i + 1), fx + 10 + (30 - cv.text_w(str(i + 1), 3)) // 2,
                fy + 19, 3, WHITE)
        # icon
        ICONS[icon](cv, fx + 10, fy + 56, 2, rc)
        # region tag
        cv.text(region, fx + 48, fy + 16, 1, MUTED)
        # title (scale 3, up to 2 lines)
        tx = fx + 48
        tw = fw - 48 - 10
        lines = cv.wrap(title, 3, tw)
        assert len(lines) <= 2, f"feature title wraps to {len(lines)}: {title}"
        ly = fy + 28
        for ln in lines:
            cv.text(ln, tx, ly, 3, INK)
            ly += 22
        # sub (scale 2, up to 2 lines)
        sub_lines = cv.wrap(sub, 2, tw)
        assert len(sub_lines) <= 2, f"feature sub wraps to {len(sub_lines)}: {sub}"
        for ln in sub_lines:
            cv.text(ln, tx, ly, 2, MUTED)
            ly += 15
        # source + confidence
        cv.text(src, tx, fy + fh - 16, 1, MUTED)
        conf_mark(cv, tx + cv.text_w(src, 1) + 12, fy + fh - 12, ver)

    # ---- grid: 11 rows x 4 cols (334..994)
    gw, gh = 256, 60
    for j, (title, sub, region, src, ver) in enumerate(GRID):
        n = j + 7
        gx = (j % 4) * gw
        gy = 334 + (j // 4) * gh
        rc = rgb(REGION_COLORS[region])
        cv.rect(gx + 1, gy + 1, gw - 2, gh - 2, CARD)
        cv.rect(gx + 1, gy + 1, gw - 2, 3, rc)
        # number badge
        cv.rect(gx + 6, gy + 8, 26, 26, rc)
        num = str(n)
        cv.text(num, gx + 6 + (26 - cv.text_w(num, 2)) // 2, gy + 13, 2, WHITE)
        # region tag, top right (above the title lines)
        cv.text(region, gx + gw - 8 - cv.text_w(region, 1), gy + 4, 1, rc)
        # title (scale 2, up to 2 lines)
        tx = gx + 38
        tw = gw - 38 - 8
        lines = cv.wrap(title, 2, tw)
        assert len(lines) <= 2, f"grid title wraps to {len(lines)}: {title}"
        ly = gy + 14
        for ln in lines:
            cv.text(ln, tx, ly, 2, INK)
            ly += 15
        # sub + source on one bottom line; must fit inside the cell
        assert cv.text_w(sub, 1) + 8 + cv.text_w(src, 1) + 14 <= tw, \
            f"grid bottom line too wide: {sub} {src}"
        cv.text(sub, tx, gy + gh - 13, 1, MUTED)
        sw = cv.text_w(sub, 1)
        cv.text(src, tx + sw + 8, gy + gh - 13, 1, rc)
        conf_mark(cv, tx + sw + 8 + cv.text_w(src, 1) + 10, gy + gh - 10, ver)

    # ---- footer (994..1024)
    cv.rect(0, 994, W, 30, NAVY)
    cv.text("DATE CHECK: VOTES 28 NOV, RESULTS 29 NOV - LA AFTERSHOCKS 29 NOV",
            10, 998, 1, WHITE)
    cv.text("SOURCES: REUTERS AP BBC USGS CEC ABC NYT AL JAZEERA ANI - GREEN DOT VERIFIED, AMBER DOT REPORTED",
            10, 1012, 1, GOLD)
    return cv


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    cv = render()
    nbytes = cv.save_png(out)
    with open(out, 'rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    print(f"{out}: {nbytes} bytes, sha256 {digest}")
    assert nbytes <= 1048576, "entry.png over 1 MiB"
    return 0


if __name__ == '__main__':
    sys.exit(main())
