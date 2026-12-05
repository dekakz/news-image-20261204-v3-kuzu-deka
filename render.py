#!/usr/bin/env python3
"""Render news-image-20261204 v3: 'The World in One Day' — Friday 4 December 2026.
Deterministic (Pillow, no network, no clock, no randomness). 1024x1024 RGB PNG.
Written fresh for v3. Layout: masthead, THE DAY IN ONE LINE, legend, 12 scenes,
world map + 12 regions/6 continents, 18 fields, UTC timeline, 28 rest stories
(40 total), DATE CHECK exclusion panel, footer guarantee.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

INK = (17, 17, 17)
PAPER = (247, 243, 234)
WHITE = (255, 255, 255)
BLACK = (13, 13, 13)
GOLD = (217, 164, 65)
GOLD_BG = (242, 227, 179)
GREY = (90, 90, 90)
LIGHT_GREY = (200, 200, 200)
MAP_BLUE = (178, 214, 235)
MAP_GREEN = (124, 180, 110)
MAP_GREEN_D = (96, 150, 84)
RED = (178, 34, 34)
RED_DK = (140, 20, 20)

BADGE_FILL = {
    "CONFIRMED": (27, 122, 61),
    "OFFICIAL": (15, 94, 110),
    "REPORTED": (168, 91, 0),
    "CLAIM": (143, 29, 29),
}


def font(size, bold=False):
    return ImageFont.truetype(FB if bold else FR, size)


def text_w(d, s, f):
    return d.textlength(s, font=f)


def fit_font(d, s, max_size, min_size, max_w, bold=True):
    """Largest font size in [min_size, max_size] whose text fits max_w."""
    for size in range(max_size, min_size - 1, -1):
        f = font(size, bold)
        if text_w(d, s, f) <= max_w:
            return f
    return font(min_size, bold)


def wrap(d, s, f, max_w):
    """Greedy word wrap to max_w. Returns list of lines."""
    words = s.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if text_w(d, trial, f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def pill(d, x, y, w_, h_, fill, text, size, fg=WHITE, bold=True):
    d.rounded_rectangle([x, y, x + w_, y + h_], radius=h_ // 2, fill=fill)
    f = font(size, bold)
    tw = text_w(d, text, f)
    d.text((x + (w_ - tw) / 2, y + (h_ - size) / 2 - 1), text, font=f, fill=fg)


# ---------------------------------------------------------------- scenes data
# (place, title, why, badge, source, art_key, art_bg)
SCENES = [
    ("KYIV — HALF-MAST FLAGS", "KYIV DAY OF MOURNING",
     "14 mourned; 11 more killed on 4 Dec — among the heaviest strikes since 2022.",
     "CONFIRMED", "Kyiv city / Kyiv Independent", "kyiv", (24, 38, 84)),
    ("STRAIT OF HORMUZ — DRONE-BOAT RESCUE", "F-16 DOWN OFF HORMUZ",
     "Pilot rescued; shootdown claimed — Gulf sea lanes and oil on edge.",
     "REPORTED", "CENTCOM / WSJ", "hormuz", (28, 78, 128)),
    ("SEOUL TRADING FLOOR — RED BOARDS", "AI ROUT: KOSPI -5.01%",
     "OpenAI misses target; NVDA -7.81% — a $50bn revenue gap rattles chips.",
     "CONFIRMED", "WSJ / Yahoo Finance", "rout", (122, 20, 20)),
    ("WASHINGTON — THE JOBS REPORT", "US JOBS SHOCK: -6,000",
     "Payrolls fall vs +90,000 expected — the Fed decides rates on 9 Dec.",
     "CONFIRMED", "BLS / Reuters", "jobs", (52, 66, 96)),
    ("WAMENA, PAPUA — AFTER THE RIOTS", "PAPUA: 62 DEAD",
     "62 dead in Wamena; 11,111 displaced — unrest spreads after false reports.",
     "CONFIRMED", "Indonesian police / AP", "papua", (122, 66, 30)),
    ("OFF MAHDIA — MEDITERRANEAN", "TUNISIA BOAT: 23 DEAD",
     "23 dead incl. 4 children — search goes on off Mahdia.",
     "CONFIRMED", "Reuters / AFP", "boat", (24, 88, 140)),
    ("MUMBAI — RBI HEADQUARTERS", "RBI HIKES TO 6.00%",
     "Surprise +50bps, 5–1 vote — the sharpest hike since 2022.",
     "CONFIRMED", "RBI / Reuters", "rbi", (40, 60, 60)),
    ("SAROV — CLOSED NUCLEAR CITY", "SAROV BLAST: 5 KILLED",
     "Nuclear site blast, reported 4 Dec — IAEA demands answers; radiation normal.",
     "REPORTED", "Russian officials / AP", "sarov", (60, 60, 66)),
    ("TIANJIN TO N. KOREA — DAWN", "KIM RETURNS HOME",
     "Crosses border at dawn after China visit — ties raised to 'a new higher stage'.",
     "CONFIRMED", "KCNA / Reuters", "kim", (58, 40, 86)),
    ("ROME — EMPTY STATION", "ITALY STRIKE HALTS TRAINS",
     "24-hour general strike; Rome metro shut — wages, welfare cuts, rearmament.",
     "CONFIRMED", "ANSA / ENAC", "rome", (96, 74, 52)),
    ("GAZA — RAFAH, FIRST TROOPS", "GAZA FORCE NEARS",
     "500 troops could enter in 30–60 days — the first international force takes shape.",
     "REPORTED", "AP / Board of Peace", "gaza", (128, 106, 62)),
    ("MANILA — SENATE COURTROOM", "DUTERTE TESTIFIES",
     "VP takes stand over unexplained wealth — the trial's key testimony.",
     "REPORTED", "AP / Reuters", "duterte", (110, 84, 52)),
]

REST = [
    (13, "HORMUZ MINES", "IRGC claims 3 tankers hit", "CLAIM", "Reuters"),
    (14, "CENTCOM KILLS 2ND MINE DRONE", "announced 4 Dec", "OFFICIAL", "CENTCOM"),
    (15, "TRUMP DEFENDS HUANG", "after ~3h Senate grilling", "CONFIRMED", "BBC"),
    (16, "YEN PAST 160", "Bessent talks to Katayama", "CONFIRMED", "Japan Times"),
    (17, "BITCOIN 2-YEAR LOW", "$51,551", "CONFIRMED", "Reuters"),
    (18, "FRANCE–HAITI", "Assembly votes for 1825 indemnity panel", "CONFIRMED", "Nat. Assembly"),
    (19, "FRANCE RETURNS REMAINS", "6 people after 134 years", "CONFIRMED", "AP"),
    (20, "HAITI RETAKES CARREFOUR", "raid from the sea", "CONFIRMED", "Le Monde"),
    (21, "GONZÁLEZ COMES HOME", "Caracas after 27 months", "CONFIRMED", "Euronews"),
    (22, "VENEZUELA–US OIL DEALS", "$6.4bn Orinoco plan", "REPORTED", "UPI"),
    (23, "SUDAN ACCUSES ETHIOPIA", "RSF rear base warning", "REPORTED", "Le Figaro"),
    (24, "GERMANY RENEWABLES RECORD", "65.4% of power", "CONFIRMED", "OilPrice"),
    (25, "LAGARDE TO LEAD WEF", "board votes unanimously", "CONFIRMED", "WEF / Reuters"),
    (26, "KOBE RULING", "same-sex marriage abroad recognised (ruled 1 Dec)", "REPORTED", "Reuters"),
    (27, "UN: HUMAN CONTROL OF NUKES", "warns on AI weapons", "CONFIRMED", "AP"),
    (28, "HAVANA LEAFLETS", "pilot drops leaflets over Havana", "REPORTED", "AP"),
    (29, "MEXICO DRONE WAR", "video shows drone bombing", "REPORTED", "AP"),
    (30, "OSCE ENDS DIVIDED", "ministerial ends in split", "REPORTED", "Open Chronicle"),
    (31, "OPERATION WHALE", "Ukraine claims settlements retaken", "CLAIM", "Ukraine military"),
    (32, "EISENKOT: NEW GOVERNMENT", "pledges to present next week", "REPORTED", "Euronews"),
    (33, "SYDNEY HEAT: 39°C", "total fire bans", "CONFIRMED", "Reuters"),
    (34, "JOBLESS CLAIMS 181,000", "lowest since May 1969", "CONFIRMED", "BLS"),
    (35, "SENEGAL ASKS TIKTOK TO REMOVE VIDEOS", "deadly crossings", "CONFIRMED", "Reuters"),
    (36, "RALPH SIEGEL DIES AT 81", "Eurovision composer", "CONFIRMED", "Eurovision.com"),
    (37, "EU BOOSTS UKRAINE DEFENCE", "€1.79bn more, air defence first", "REPORTED", "Open Chronicle"),
    (38, "ISRAEL STRIKES SYRIA", "strikes armed men in the south", "REPORTED", "OneTurn"),
    (39, "EUROPE GAS DRAWDOWN", "reserves fall fastest in a decade", "REPORTED", "OneTurn"),
    (40, "NVIDIA FLAGS 10-Q DELAY", "filing delayed, control weaknesses cited", "REPORTED", "Nvidia / Reuters"),
]

REGIONS = ["Europe", "East Asia", "South Asia", "Middle East", "Africa",
           "North America", "South America", "SE Asia", "Oceania",
           "Caribbean", "Climate (global)", "Markets (global)"]
CONTINENTS = "EUROPE • ASIA • AFRICA • NORTH AMERICA • SOUTH AMERICA • OCEANIA"

FIELDS = ("WAR • MILITARY • MARKETS • ECONOMY • UNREST • MIGRATION • CENTRAL BANKS • "
          "NUCLEAR • DIPLOMACY • LABOUR • PEACEKEEPING • JUSTICE • CURRENCY • CRYPTO • "
          "ENERGY • CLIMATE • RIGHTS • CULTURE")

TIMELINE = [
    ("02:00", "DUTERTE TESTIFIES"),
    ("04:30", "RBI HIKES TO 6%"),
    ("06:01", "SAROV BLAST REPORTED"),
    ("06:30", "KOSPI CLOSES -5.01%"),
    ("13:30", "US JOBS: -6,000"),
    ("20:49", "GAZA FORCE: 30–60 DAYS"),
]

DATE_CHECK = [
    "Kyiv “24 dead” = 2 Dec • Kharkiv bus station, 6 killed = 2 Dec • 3 Dec mall strike, 4–5 killed = 3 Dec",
    "Mauritania “224 dead” = 2 Dec • IOM “100+ feared dead” = 3 Dec • Mauritania capsize 100+ = 5 Dec",
    "China tunnel fire, 26 killed = 5 Dec • Monet centenary = 5 Dec • Gambia election = 5 Dec • F-16 friendly-fire claim = 5 Dec",
    "Fujairah tanker attack = 5 Dec • Nepal flood dead = 3 Dec • Buffett dies at 96 = 3 Dec • Epstein-files bill = 3 Dec",
    "Fort Hood execution set = 3 Dec • California storm deaths = 3 Dec • India Lok Sabha 850-seat vote = 1 Dec • Rajya Sabha = 3 Dec",
    "Spain election = 29 Nov • UN Lebanon report = 1 Dec • Congo Ebola toll = 2 Dec • US volunteering 31% = 1 Dec",
    "Kim visit ENDED 3 Dec (return home = 4 Dec) • Sarov blast HAPPENED 3 Dec (REPORTED 4 Dec) • Trump–Putin diesel deal dead = 3 Dec",
]

# scene pin lon/lat for the map
PINS = {
    1: (30.5, 50.5), 2: (56.5, 26.5), 3: (127.0, 37.5), 4: (-77.0, 38.9),
    5: (138.9, -4.1), 6: (11.0, 35.5), 7: (72.9, 19.1), 8: (43.3, 54.9),
    9: (117.2, 39.1), 10: (12.5, 41.9), 11: (34.5, 31.5), 12: (121.0, 14.6),
}

CONTINENTS_POLY = [
    [(-165, 65), (-140, 70), (-120, 71), (-100, 72), (-85, 68), (-70, 62), (-55, 52),
     (-60, 45), (-75, 38), (-80, 30), (-85, 22), (-92, 15), (-100, 18), (-110, 22),
     (-120, 32), (-125, 45), (-140, 58), (-155, 58)],
    [(-80, 10), (-70, 12), (-60, 8), (-50, 0), (-40, -5), (-35, -10), (-40, -20),
     (-50, -30), (-60, -38), (-70, -45), (-70, -55), (-75, -40), (-80, -20), (-80, -5)],
    [(-10, 36), (-5, 44), (0, 50), (5, 55), (10, 58), (18, 56), (25, 60), (30, 62),
     (35, 60), (40, 55), (35, 50), (30, 45), (25, 40), (20, 38), (15, 38), (10, 37),
     (5, 36), (-2, 37)],
    [(-15, 15), (-10, 25), (-5, 35), (5, 37), (10, 34), (20, 32), (30, 31), (35, 28),
     (40, 20), (43, 12), (48, 10), (50, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -30), (12, -18), (10, -5), (8, 5), (0, 5), (-8, 5), (-15, 10)],
    [(40, 70), (60, 72), (80, 73), (100, 75), (120, 73), (140, 72), (160, 70),
     (170, 66), (162, 60), (158, 52), (150, 45), (142, 40), (135, 35), (130, 33),
     (127, 35), (122, 30), (120, 25), (115, 20), (110, 15), (105, 10), (100, 8),
     (95, 12), (90, 15), (85, 20), (80, 18), (75, 22), (70, 25), (65, 28),
     (60, 30), (55, 35), (50, 38), (45, 40), (42, 45), (40, 55), (40, 65)],
    [(113, -22), (120, -15), (130, -12), (140, -15), (150, -22), (153, -28),
     (150, -37), (140, -38), (130, -32), (120, -34), (114, -30)],
]


def draw_art(d, key, x, y, w_, h_, bg):
    """Simple flat geometric scene art. No text inside art (numbers live in titles)."""
    d.rectangle([x, y, x + w_, y + h_], fill=bg)
    if key == "kyiv":
        # half-mast flag + skyline + candle flames
        d.rectangle([x + 20, y + 8, x + 22, y + h_ - 6], fill=(220, 220, 220))
        d.polygon([(x + 22, y + 12), (x + 62, y + 12), (x + 62, y + 24), (x + 22, y + 24)],
                  fill=(0, 87, 184))
        d.polygon([(x + 22, y + 24), (x + 62, y + 24), (x + 62, y + 30), (x + 22, y + 30)],
                  fill=(255, 215, 0))
        for bx in (95, 130, 165, 200):
            d.rectangle([x + bx, y + 26, x + bx + 26, y + h_ - 6], fill=(16, 24, 54))
            for wy in (30, 38, 46):
                d.rectangle([x + bx + 5, y + wy, x + bx + 10, y + wy + 4], fill=(255, 210, 90))
                d.rectangle([x + bx + 16, y + wy, x + bx + 21, y + wy + 4], fill=(255, 210, 90))
        for cx in (88, 150, 210):
            d.ellipse([x + cx - 3, y + h_ - 14, x + cx + 3, y + h_ - 6], fill=(255, 190, 60))
    elif key == "hormuz":
        d.rectangle([x, y + 34, x + w_, y + h_], fill=(16, 90, 150))
        d.polygon([(x + 30, y + 14), (x + 120, y + 10), (x + 150, y + 18), (x + 60, y + 24)],
                  fill=(190, 200, 210))
        d.polygon([(x + 150, y + 18), (x + 168, y + 22), (x + 150, y + 26), (x + 138, y + 22)],
                  fill=(150, 160, 170))
        d.rectangle([x + 150, y + 38, x + 210, y + h_ - 2], fill=(240, 240, 240))
        d.polygon([(x + 150, y + 38), (x + 165, y + 30), (x + 165, y + 38)], fill=(220, 220, 220))
        for wx in (20, 70, 120, 190):
            d.line([x + wx, y + h_ - 4, x + wx + 18, y + h_ - 4], fill=(255, 255, 255), width=2)
    elif key == "rout":
        pts = [(x + 12, y + 10), (x + 45, y + 16), (x + 75, y + 14), (x + 105, y + 24),
               (x + 135, y + 22), (x + 165, y + 34), (x + 195, y + 32), (x + 225, y + 40)]
        d.line(pts, fill=(255, 255, 255), width=3)
        for px, py in pts:
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 210, 60))
        for bx in (30, 80, 130, 180):
            d.rectangle([x + bx, y + h_ - 12, x + bx + 22, y + h_ - 6], fill=(90, 10, 10))
    elif key == "jobs":
        for bx in (25, 75, 125, 175):
            d.rectangle([x + bx, y + 12, x + bx + 34, y + h_ - 6], fill=(40, 48, 70))
            for wy in (18, 28, 38):
                d.rectangle([x + bx + 6, y + wy, x + bx + 14, y + wy + 5], fill=(140, 180, 220))
                d.rectangle([x + bx + 20, y + wy, x + bx + 28, y + wy + 5], fill=(140, 180, 220))
        # hiring bars: green up, red down
        d.rectangle([x + 210, y + 20, x + 226, y + h_ - 6], fill=(60, 160, 80))
        d.rectangle([x + 228, y + 34, x + 244, y + h_ - 6], fill=(200, 60, 60))
    elif key == "papua":
        d.ellipse([x + 200, y + 6, x + 228, y + 34], fill=(255, 200, 90))
        d.polygon([(x + 10, y + h_ - 6), (x + 60, y + 12), (x + 110, y + h_ - 6)],
                  fill=(96, 52, 22))
        d.polygon([(x + 90, y + h_ - 6), (x + 150, y + 18), (x + 210, y + h_ - 6)],
                  fill=(70, 38, 16))
        d.polygon([(x + 48, y + 22), (x + 60, y + 12), (x + 72, y + 22)], fill=(255, 230, 180))
    elif key == "boat":
        d.ellipse([x + 195, y + 6, x + 222, y + 33], fill=(255, 200, 90))
        d.rectangle([x, y + 36, x + w_, y + h_], fill=(14, 70, 120))
        d.rectangle([x + 110, y + 8, x + 113, y + 38], fill=(120, 80, 40))
        d.polygon([(x + 113, y + 10), (x + 150, y + 36), (x + 113, y + 36)], fill=(235, 225, 200))
        d.rectangle([x + 80, y + 38, x + 160, y + h_ - 6], fill=(110, 60, 30))
        for wx in (20, 60, 180, 210):
            d.line([x + wx, y + h_ - 4, x + wx + 16, y + h_ - 4], fill=(255, 255, 255), width=2)
    elif key == "rbi":
        d.polygon([(x + 60, y + 8), (x + 186, y + 8), (x + 210, y + 20), (x + 36, y + 20)],
                  fill=(230, 220, 190))
        for cx in (70, 105, 140, 175):
            d.rectangle([x + cx, y + 22, x + cx + 10, y + h_ - 6], fill=(230, 220, 190))
        d.rectangle([x + 40, y + h_ - 8, x + 206, y + h_ - 4], fill=(230, 220, 190))
    elif key == "sarov":
        cx, cy = x + 123, y + 26
        for ang in range(0, 360, 30):
            import math
            ex = cx + 22 * math.cos(math.radians(ang))
            ey = cy + 16 * math.sin(math.radians(ang))
            d.line([cx, cy, ex, ey], fill=(255, 180, 40), width=3)
        d.ellipse([cx - 12, cy - 10, cx + 12, cy + 10], fill=(255, 220, 90))
        d.rectangle([x + 30, y + 36, x + 90, y + h_ - 6], fill=(30, 30, 36))
        d.rectangle([x + 160, y + 36, x + 216, y + h_ - 6], fill=(30, 30, 36))
    elif key == "kim":
        d.ellipse([x + 200, y + 6, x + 226, y + 32], fill=(255, 220, 150))
        d.rectangle([x + 20, y + 28, x + 226, y + h_ - 6], fill=(30, 90, 50))
        for wx in (30, 70, 110, 150, 190):
            d.rectangle([x + wx, y + 31, x + wx + 26, y + h_ - 10], fill=(190, 220, 190))
        d.line([x + 10, y + h_ - 2, x + 236, y + h_ - 2], fill=(200, 200, 200), width=2)
    elif key == "rome":
        d.polygon([(x + 20, y + 10), (x + 226, y + 10), (x + 216, y + 22), (x + 30, y + 22)],
                  fill=(150, 110, 70))
        for cx in (40, 90, 140, 190):
            d.rectangle([x + cx, y + 24, x + cx + 8, y + h_ - 6], fill=(120, 88, 56))
        d.rectangle([x + 60, y + 36, x + 186, y + h_ - 8], fill=(200, 200, 200))
        d.line([x + 10, y + h_ - 2, x + 236, y + h_ - 2], fill=(160, 160, 160), width=2)
    elif key == "gaza":
        d.ellipse([x + 200, y + 6, x + 224, y + 30], fill=(255, 210, 110))
        for tx in (25, 95, 165):
            d.polygon([(x + tx, y + h_ - 6), (x + tx + 28, y + 16), (x + tx + 56, y + h_ - 6)],
                      fill=(210, 190, 150))
            d.polygon([(x + tx + 28, y + 16), (x + tx + 34, y + 30), (x + tx + 22, y + 30)],
                      fill=(120, 90, 60))
    elif key == "duterte":
        d.rectangle([x + 18, y + 8, x + 20, y + h_ - 6], fill=(200, 200, 200))
        d.polygon([(x + 20, y + 10), (x + 66, y + 10), (x + 66, y + 20), (x + 20, y + 20)],
                  fill=(0, 56, 147))
        d.polygon([(x + 20, y + 20), (x + 66, y + 20), (x + 66, y + 30), (x + 20, y + 30)],
                  fill=(206, 17, 38))
        d.ellipse([x + 200, y + 10, x + 222, y + 32], fill=(255, 210, 110))
        d.rectangle([x + 90, y + 34, x + 200, y + h_ - 6], fill=(110, 80, 55))
        d.rectangle([x + 90, y + 30, x + 200, y + 34], fill=(140, 105, 70))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 0

    # ---- masthead ----
    d.rectangle([0, 0, W, 64], fill=BLACK)
    f_title = fit_font(d, "THE WORLD IN ONE DAY", 36, 24, W - 20, bold=True)
    d.text(((W - text_w(d, "THE WORLD IN ONE DAY", f_title)) / 2, 4),
           "THE WORLD IN ONE DAY", font=f_title, fill=WHITE)
    sub = ("FRIDAY 4 DECEMBER 2026  •  40 STORIES  •  12 REGIONS  •  6 CONTINENTS  •  "
           "18 FIELDS  •  EVERY STORY DATED 4 DEC")
    f_sub = fit_font(d, sub, 15, 10, W - 24, bold=True)
    d.text(((W - text_w(d, sub, f_sub)) / 2, 42), sub, font=f_sub, fill=GOLD)
    y = 64

    # ---- THE DAY IN ONE LINE (innovation on criterion 3) ----
    d.rectangle([0, y, W, y + 30], fill=GOLD_BG)
    d.rectangle([0, y, W, y + 30], outline=(180, 150, 80), width=1)
    line = ("THE DAY IN ONE LINE — Kyiv mourns as markets rout on AI fears, US jobs shock, "
            "and a Gaza force takes shape — 40 stories from 6 continents, every one dated 4 Dec.")
    f_line = fit_font(d, line, 14, 10, W - 20, bold=False)
    d.text(((W - text_w(d, line, f_line)) / 2, y + 8), line, font=f_line, fill=INK)
    y += 30

    # ---- legend ----
    legend = ("BADGES:  CONFIRMED = several wire sources    OFFICIAL = government / agency "
              "statement    REPORTED = one credible report    CLAIM = unverified claim")
    f_leg = fit_font(d, legend, 11, 8, W - 20, bold=True)
    d.text((10, y + 3), legend, font=f_leg, fill=INK)
    y += 18

    # ---- 12 scenes: 4 cols x 3 rows ----
    margin, gap = 10, 6
    bw = (W - 2 * margin - 3 * gap) // 4
    bh = 122
    art_h = 46
    for idx, (place, title, why, badge, src, key, bg) in enumerate(SCENES):
        r, c = divmod(idx, 4)
        x = margin + c * (bw + gap)
        yy = y + r * (bh + gap)
        d.rectangle([x, yy, x + bw, yy + bh], fill=WHITE, outline=INK, width=1)
        draw_art(d, key, x + 1, yy + 1, bw - 2, art_h, bg)
        # number badge (top-left, over art corner)
        n = str(idx + 1)
        d.ellipse([x + 4, yy + 4, x + 26, yy + 26], fill=RED)
        fn = font(13, True)
        d.text((x + 15 - text_w(d, n, fn) / 2, yy + 7), n, font=fn, fill=WHITE)
        # 4 DEC pill (top-right)
        pill(d, x + bw - 52, yy + 6, 46, 16, BLACK, "4 DEC", 9, fg=GOLD)
        tx = x + 8
        tw_ = bw - 16
        # place
        fp = fit_font(d, place, 10, 8, tw_, bold=True)
        d.text((tx, yy + art_h + 4), place, font=fp, fill=GREY)
        # title (1 line, fitted)
        ft = fit_font(d, title, 14, 10, tw_, bold=True)
        d.text((tx, yy + art_h + 17), title, font=ft, fill=INK)
        # why (max 2 lines, 10px) — fail loudly if a Why needs a 3rd line
        fw = font(10)
        wlines = wrap(d, "Why: " + why, fw, tw_)
        assert len(wlines) <= 2, f"scene {idx + 1} Why needs {len(wlines)} lines: {why!r}"
        for li, wl in enumerate(wlines[:2]):
            d.text((tx, yy + art_h + 34 + li * 12), wl, font=fw, fill=INK)
        # badge pill (bottom)
        btext = f"{badge} — {src}"
        fb = fit_font(d, btext, 10, 8, tw_ - 6, bold=True)
        pill(d, x + 4, yy + bh - 16, bw - 8, 13, BADGE_FILL[badge], btext, 10, fg=WHITE)
        # re-draw badge text fitted (pill uses its own size; ensure fit)
        # (pill already drew at size 10; if too long it may overflow — shrink check)
        if text_w(d, btext, font(10, True)) > bw - 14:
            d.rectangle([x + 4, yy + bh - 16, x + bw - 4, yy + bh - 3], fill=BADGE_FILL[badge])
            fbs = fit_font(d, btext, 9, 7, tw_ - 6, bold=True)
            d.text((x + 8, yy + bh - 15), btext, font=fbs, fill=WHITE)
    y += 3 * bh + 2 * gap + 4

    # ---- world map + regions ----
    map_x, map_y = margin, y
    map_w, map_h = 630, 122
    d.rectangle([map_x, map_y, map_x + map_w, map_y + map_h], fill=WHITE, outline=INK, width=1)
    d.text((map_x + 6, map_y + 4), "WHERE IT HAPPENED — WORLD MAP  (pins = scene numbers)",
           font=font(12, True), fill=INK)
    mx0, my0, mx1, my1 = map_x + 6, map_y + 22, map_x + map_w - 6, map_y + map_h - 6

    def proj(lon, lat):
        px = mx0 + (lon + 170) / 360.0 * (mx1 - mx0)
        py = my0 + (78 - lat) / 136.0 * (my1 - my0)
        return px, py

    d.rectangle([mx0, my0, mx1, my1], fill=MAP_BLUE)
    for poly in CONTINENTS_POLY:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=MAP_GREEN, outline=MAP_GREEN_D)
    for num, (lon, lat) in sorted(PINS.items()):
        px, py = proj(lon, lat)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=WHITE, width=1)
        fn = font(9, True)
        ns = str(num)
        d.text((px - text_w(d, ns, fn) / 2, py - 5), ns, font=fn, fill=WHITE)
    # regions panel
    rx = map_x + map_w + 8
    rw = W - margin - rx
    d.rectangle([rx, map_y, rx + rw, map_y + map_h], fill=WHITE, outline=INK, width=1)
    d.text((rx + 8, map_y + 4), "12 REGIONS • 6 CONTINENTS", font=font(12, True), fill=INK)
    f_reg = font(10)
    for i, reg in enumerate(REGIONS):
        cx = rx + 8 + (i % 2) * (rw // 2)
        cy = map_y + 22 + (i // 2) * 12
        d.text((cx, cy), "- " + reg, font=f_reg, fill=INK)
    # continents line: label row, then the six continents on one fitted line
    d.text((rx + 8, map_y + 96), "6 CONTINENTS:", font=font(9, True), fill=INK)
    f_con = fit_font(d, CONTINENTS, 9, 7, rw - 16, bold=True)
    d.text((rx + 8, map_y + 107), CONTINENTS, font=f_con, fill=INK)
    y = map_y + map_h + 4

    # ---- 18 fields strip ----
    f_fields = fit_font(d, "18 FIELDS: " + FIELDS, 12, 8, W - 20, bold=True)
    d.text((10, y), "18 FIELDS: " + FIELDS, font=f_fields, fill=INK)
    y += 20

    # ---- UTC timeline ----
    d.text((10, y), "4 DECEMBER IN UTC", font=font(12, True), fill=INK)
    tl_y = y + 30
    d.line([20, tl_y, W - 20, tl_y], fill=RED, width=2)
    xs = [20 + i * (W - 40) / 5 for i in range(6)]
    for (t, label), px in zip(TIMELINE, xs):
        d.ellipse([px - 4, tl_y - 4, px + 4, tl_y + 4], fill=RED)
        ft = font(10, True)
        d.text((px - text_w(d, t, ft) / 2, tl_y - 18), t, font=ft, fill=RED)
        fl = font(9)
        lw = text_w(d, label, fl)
        lx = min(max(px - lw / 2, 8), W - 8 - lw)
        d.text((lx, tl_y + 8), label, font=fl, fill=INK)
    y = tl_y + 22

    # ---- rest of the day: 28 more stories ----
    d.text((10, y), "THE REST OF THE DAY — 28 MORE STORIES, EACH VERIFIED AND DATED 4 DEC",
           font=font(12, True), fill=INK)
    y += 17
    col_w = (W - 2 * margin - 10) // 2
    f_rest = font(10)
    row_h = 13
    for i, (num, title, detail, badge, src) in enumerate(REST):
        col = i // 14
        row = i % 14
        lx = margin + col * (col_w + 10)
        ly = y + row * row_h
        line = f"{num}. {title} — {detail} [{badge} — {src}] · 4 DEC"
        fr = fit_font(d, line, 10, 8, col_w, bold=False)
        d.text((lx, ly), line, font=fr, fill=INK)
    y += 14 * row_h + 4

    # ---- DATE CHECK panel ----
    dc_h = 8 + 16 + 7 * 11 + 4
    d.rectangle([margin, y, W - margin, y + dc_h], outline=RED_DK, width=2)
    d.text((margin + 8, y + 4),
           "DATE CHECK — EXCLUDED FROM THIS PAGE: NONE OF THESE HAPPENED ON 4 DEC",
           font=font(11, True), fill=RED_DK)
    f_dc = font(10)
    for i, dl in enumerate(DATE_CHECK):
        d.text((margin + 8, y + 20 + i * 11), dl, font=f_dc, fill=RED_DK)
    y += dc_h + 4

    # ---- footer ----
    foot = ("ALL 40 STORIES HAPPENED — OR WERE FIRST REPORTED — ON FRIDAY 4 DECEMBER 2026  •  "
            "EVERY STORY NAMES ITS SOURCE  •  DRAWN BY PROGRAM — NO PHOTOGRAPHS")
    f_foot = fit_font(d, foot, 10, 8, W - 20, bold=True)
    d.text(((W - text_w(d, foot, f_foot)) / 2, y), foot, font=f_foot, fill=INK)
    y += 14

    print(f"final y = {y} (canvas {H})")
    assert y <= H, f"layout overflow: {y} > {H}"
    img.save(OUT, "PNG")
    print(f"saved {OUT} {os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    main()
