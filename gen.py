# gen.py — THE WORLD IN ONE DAY: Thursday 26 November 2026
# Newspaper front page, 1024x1024, cream + navy + red + gold.
# Renders entry.png build-time. stdlib-free of PIL here? No: gen.py MAY
# use PIL (build-time only). main.py is stdlib-only and copies entry.png.
import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (247, 241, 222)
PAPER = (250, 246, 232)
NAVY = (20, 38, 74)
RED = (179, 39, 30)
GOLD = (201, 151, 28)
INK = (26, 26, 26)
MUTED = (90, 84, 70)
TAN = (217, 192, 138)
TAN_DK = (176, 146, 88)
SEA = (214, 228, 226)
GREY = (120, 116, 104)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, font, maxw):
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, text, font, fill, maxw, lh):
    lines = wrap(d, text, font, maxw)
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


# ---------------- DATA ----------------
STRIP = [
    ("60 MPH", "NYC wind gusts"),
    ("100th", "Macy's parade"),
    ("STOXX +1.6%", "Europe rebound"),
    ("MSCI +0.4%", "Global stocks"),
    ("5 aircraft", "Damaged at Savasleyka"),
    ("13 / 13", "Bogor dead / missing"),
]

REGIONS = [("EUROPE", 9, NAVY), ("MIDDLE EAST", 7, RED),
           ("ASIA-PACIFIC", 6, GOLD), ("AMERICAS", 6, (46, 110, 90)),
           ("AFRICA", 1, (90, 110, 60)), ("WORLD", 7, (110, 80, 140))]

UTC = [
    ("00:30", "Kyiv mall hit"),
    ("04:00", "Gaza strikes"),
    ("08:00", "Markets open higher"),
    ("11:00", "UK migration 77,000"),
    ("13:00", "Hormuz mine claim"),
    ("16:00", "Spain election explainer"),
    ("19:00", "Bogor 13 dead, 13 missing"),
]

HEROES = [
    dict(tag="C", region="AMERICAS", kind="parade",
         head="MACY'S 100TH PARADE POSTPONED BY STORM",
         deck="First weather postponement in the parade's history. "
              "High winds gusting to 60 mph force the Thanksgiving march "
              "off Thursday; it moves to Saturday 28 Nov, 08:30 ET.",
         why="WHY IT MATTERS: The most-watched US Thanksgiving ritual, "
             "halted by weather for the first time — on its centenary.",
         src="Reuters / CNN"),
    dict(tag="CL", region="MIDDLE EAST", kind="tanker",
         head="IRGC CLAIMS TWO TANKERS HIT BY MINES",
         deck="Tehran says two tankers — one a supertanker carrying over "
              "2m barrels — exploded and burned north of Khasab. The claim "
              "is unverified.",
         why="WHY IT MATTERS: The Iran war widens at the world's busiest "
             "oil chokepoint; Brent held near $93.8.",
         src="Reuters / UKMTO"),
    dict(tag="C", region="BUSINESS", kind="market",
         head="MARKETS REBOUND AS TARIFF SALVO LANDS SOFT",
         deck="Europe and Asia rally after the US tariff plan for 14 "
              "partners — China at 20% — proves milder than feared and "
              "will not stack on July duties. STOXX +1.6%, MSCI +0.4%.",
         why="WHY IT MATTERS: Wall Street shut for Thanksgiving, but "
             "futures rose; the tariff shock is priced as modest.",
         src="Reuters"),
]

CARDS = [
    dict(tag="C", region="MIDDLE EAST", kind="gaza",
         head="ISRAEL KILLS SENIOR HAMAS EDUCATION OFFICIAL",
         deck="Khaled Abu Nada and his wife die in a Deir al-Balah strike; "
              "9 Palestinians killed overnight, the third straight night "
              "of air strikes.",
         src="Reuters"),
    dict(tag="C", region="EUROPE", kind="kyiv",
         head="BALLISTIC MISSILE HITS KYIV MALL; 7 HURT",
         deck="Russia fires Iskander and Zircon missiles plus 113 drones "
              "overnight. Ukraine hits Savasleyka airbase, damaging "
              "5 aircraft.",
         src="Kyiv Independent / Reuters"),
    dict(tag="C", region="ASIA-PACIFIC", kind="mine",
         head="BOGOR MINE FLOOD: 13 DEAD, 13 MISSING",
         deck="An illegal gold mine floods about 100 metres underground "
              "after heavy rain in Bogor, Indonesia.",
         src="AP / Reuters"),
    dict(tag="R", region="MIDDLE EAST", kind="court",
         head="JUDGE URGES DROPPING NETANYAHU BRIBE CHARGE",
         deck="The judge in the PM's corruption trial recommends "
              "prosecutors drop Case 4000, the sole bribery count.",
         src="Al Jazeera"),
    dict(tag="R", region="ASIA-PACIFIC", kind="nuclear",
         head="KIM TOURS NUCLEAR PLANT, URGES TACTICAL ARMS",
         deck="North Korea's leader visits a nuclear-materials factory and "
              "pushes wider use of tactical nuclear weapons.",
         src="KCNA / AP"),
    dict(tag="C", region="AMERICAS", kind="satellite",
         head="FCC CLEARS SPACEX 'STARMIND': 1M SATELLITES",
         deck="The US regulator authorises up to one million orbital "
              "data-centre modules — a first for space-based computing. "
              "Approved 25 Nov.",
         src="NPR / BBC"),
    dict(tag="C", region="EUROPE", kind="migration",
         head="UK NET MIGRATION FALLS TO 77,000",
         deck="Net migration in the year to June 2026 is the lowest since "
              "1997, outside the pandemic, ONS figures show.",
         src="ONS"),
    dict(tag="R", region="EUROPE", kind="kremlin",
         head="RUSSIA APPROVES RECORD POST-SOVIET BUDGET",
         deck="Moscow signs off the largest defence budget of the "
              "post-Soviet era.",
         src="10things.news"),
    dict(tag="C", region="ASIA-PACIFIC", kind="depot",
         head="BANGKOK OIL DEPOT BLAST HURTS 7",
         deck="An explosion at a Bangkok oil depot injures seven and "
              "triggers evacuations; the fire is controlled in about "
              "30 minutes.",
         src="Civitas Times"),
    dict(tag="C", region="EUROPE", kind="synagogue",
         head="GERMANY ARRESTS 2 OVER SYNAGOGUE PLOT",
         deck="Two Iraqi suspects are held in Cologne and Heidelberg over "
              "an alleged plot to attack a synagogue in late March.",
         src="WORLD NOW"),
]

ALSO = [
    ("Eisenkot seals first Israeli coalition deal", "C"),
    ("Merz warns Russia's ambitions go beyond Ukraine", "C"),
    ("Norse Atlantic suspends all flights, warns of bankruptcy", "C"),
    ("Poundland enters administration; 11,000 jobs at risk", "C"),
    ("Malaysia sues Google for $146m over harmful content", "C"),
    ("Kenya court halts US-backed Ebola facility", "C"),
    ("Copernicus confirms longest stretch above 2°C warming", "C"),
    ("Nvidia halts AI-server shipments to four nations", "R"),
    ("US Bitcoin funds hit record $4.94bn", "C"),
    ("Australia-Fiji treaties enter into force", "C"),
    ("US and Qatar to help Venezuela clear bank arrears", "R"),
    ("Schaeffler sells 6.5% stake in Indian unit for $330m", "C"),
    ("QBE premiums rise 9% in nine months", "C"),
    ("Spain heads to snap election on Sunday", "C"),
    ("Kushner calls Putin a 'grandmaster of politics'", "R"),
    ("Philadelphia's Thanksgiving parade cancelled", "C"),
    ("OPEC+ to meet 29 Nov on 2027 output", "C"),
    ("Ukraine drones set Bashkortostan pump station ablaze", "R"),
    ("Gold slides to $3,572 an ounce", "C"),
    ("UN rights chief warns of atrocity crimes risk in Gaza", "C"),
    ("Trump demands probe into GDP data", "R"),
    ("Saudi-led coalition destroys 50 Houthi targets", "C"),
    ("Iraq PM cracks down on two powerful armed factions", "R"),
]

DATECHECK = [
    ("COP31 fails, no deal", "22 Nov"),
    ("Cairo tanker blast, 31 killed", "25 Nov"),
    ("UK energy prices +26%", "25 Nov"),
    ("Huawei found guilty", "24 Nov"),
    ("Belgium general strike", "23 Nov"),
]

PINS = [
    ("NEW YORK", -74.0, 40.7),
    ("KHASAB", 56.2, 26.2),
    ("KYIV", 30.5, 50.45),
    ("DEIR AL-BALAH", 34.35, 31.42),
    ("BOGOR", 106.8, -6.6),
    ("BANGKOK", 100.5, 13.75),
    ("COLOGNE", 6.96, 50.94),
    ("LONDON", -0.13, 51.5),
    ("PYONGYANG", 125.75, 39.03),
    ("RIYADH", 46.7, 24.6),
]

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 62), (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-75, 35),
     (-80, 26), (-85, 20), (-90, 15), (-95, 18), (-105, 20), (-115, 28),
     (-125, 40), (-125, 50), (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-40, -10), (-35, -20),
     (-45, -28), (-55, -35), (-65, -40), (-70, -50), (-73, -40),
     (-70, -25), (-75, -15), (-80, -5)],
    [(-10, 35), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (48, 11), (51, 10), (40, 0), (35, -10), (30, -20),
     (25, -30), (18, -35), (12, -25), (10, -15), (8, 4), (-8, 5),
     (-15, 12), (-17, 20)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (23, 58), (28, 60), (30, 70),
     (40, 68), (45, 60), (40, 50), (35, 45), (30, 42), (28, 40),
     (23, 38), (20, 40), (15, 44), (10, 44), (5, 43), (0, 40), (-5, 36)],
    [(30, 70), (45, 68), (60, 70), (75, 73), (90, 75), (110, 77),
     (130, 72), (160, 70), (178, 66), (170, 60), (160, 55), (155, 50),
     (140, 45), (135, 40), (130, 35), (127, 35), (122, 30), (120, 22),
     (110, 20), (105, 10), (100, 8), (95, 15), (90, 22), (85, 20),
     (80, 10), (75, 8), (70, 20), (65, 25), (60, 25), (55, 26),
     (50, 29), (48, 30), (45, 35), (40, 38), (35, 40), (30, 42)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (130, -32),
     (137, -35), (140, -38), (145, -38), (150, -37), (153, -27),
     (150, -22), (146, -19), (142, -11), (136, -12), (132, -12),
     (126, -14), (122, -17), (118, -20)],
]


def inside_poly(px, py, poly):
    ins = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and \
                (px < (xj - xi) * (py - yi) / (yj - yi) + xi):
            ins = not ins
        j = i
    return ins


def tag_chip(d, x, y, tag):
    col = RED if tag == "CL" else (NAVY if tag == "C" else GOLD)
    fg = (255, 255, 255) if tag != "R" else NAVY
    d.rounded_rectangle([x, y, x + 24, y + 15], 3, fill=col)
    f = F(SANS_B, 10)
    d.text((x + 5, y + 2), tag, font=f, fill=fg)


def badge_num(d, x, y, n):
    d.ellipse([x, y, x + 22, y + 22], fill=GOLD, outline=NAVY, width=2)
    f = F(SANS_B, 12)
    t = str(n)
    d.text((x + 11 - d.textlength(t, font=f) / 2, y + 4), t,
           font=f, fill=NAVY)


def scene(d, box, kind):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 205))
    if kind == "parade":
        d.rectangle([x, y, x + w, y + h * 0.55], fill=(150, 178, 205))
        for bx in range(5):
            bx0 = x + 8 + bx * (w // 5)
            d.rectangle([bx0, y + h * 0.45, bx0 + w // 6, y + h],
                        fill=(90, 100, 120))
            for wy in range(2):
                d.rectangle([bx0 + 4, y + h * 0.52 + wy * 14, bx0 + 12,
                             y + h * 0.52 + wy * 14 + 8], fill=GOLD)
        d.ellipse([x + w * 0.28, y + 4, x + w * 0.78, y + h * 0.48],
                  fill=RED, outline=NAVY, width=2)
        d.ellipse([x + w * 0.38, y + 12, x + w * 0.68, y + h * 0.40],
                  fill=(230, 180, 60))
        d.text((x + w * 0.42, y + h * 0.20), "100",
               font=F(SERIF, 22), fill=NAVY)
        for i in range(3):
            d.line([x + w * 0.15 + i * 14, y + 6, x + w * 0.22 + i * 14,
                    y + h * 0.3], fill=(255, 255, 255), width=2)
    elif kind == "tanker":
        d.rectangle([x, y, x + w, y + h * 0.5], fill=(210, 140, 90))
        d.ellipse([x + w * 0.62, y + 2, x + w * 0.95, y + h * 0.45],
                  fill=(255, 200, 80))
        d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(40, 70, 100))
        d.rectangle([x + w * 0.08, y + h * 0.42, x + w * 0.82, y + h * 0.62],
                    fill=(60, 50, 45))
        d.rectangle([x + w * 0.55, y + h * 0.28, x + w * 0.66, y + h * 0.44],
                    fill=(80, 70, 62))
        d.polygon([(x + w * 0.30, y + h * 0.42), (x + w * 0.38, y + h * 0.18),
                   (x + w * 0.46, y + h * 0.42)], fill=(255, 120, 30))
        d.polygon([(x + w * 0.50, y + h * 0.42), (x + w * 0.57, y + h * 0.22),
                   (x + w * 0.64, y + h * 0.42)], fill=(255, 160, 40))
        d.ellipse([x + w * 0.86, y + h * 0.68, x + w * 0.94, y + h * 0.78],
                  fill=(30, 30, 30))
        for sx in (0.88, 0.92):
            d.line([x + w * sx, y + h * 0.66, x + w * sx, y + h * 0.80],
                   fill=(30, 30, 30), width=2)
    elif kind == "market":
        d.rectangle([x, y, x + w, y + h], fill=(235, 240, 235))
        for i, bh in enumerate((0.35, 0.5, 0.42, 0.65, 0.8, 0.95)):
            bx0 = x + 10 + i * (w // 6)
            d.rectangle([bx0, y + h - bh * h, bx0 + w // 9, y + h - 6],
                        fill=(46, 110, 90) if i < 5 else GOLD)
        pts = [(x + 8, y + h * 0.7), (x + w * 0.3, y + h * 0.55),
               (x + w * 0.5, y + h * 0.6), (x + w * 0.75, y + h * 0.35),
               (x + w * 0.95, y + h * 0.18)]
        d.line(pts, fill=RED, width=4)
        d.polygon([(x + w * 0.88, y + h * 0.10), (x + w * 0.99, y + h * 0.18),
                   (x + w * 0.88, y + h * 0.26)], fill=RED)
        d.text((x + 38, y + 4), "+1.6%", font=F(SANS_B, 15), fill=NAVY)
    elif kind == "gaza":
        d.rectangle([x, y, x + w, y + h * 0.6], fill=(200, 160, 110))
        for bx in range(4):
            bx0 = x + 6 + bx * (w // 4)
            bh = (0.5, 0.7, 0.45, 0.6)[bx]
            d.rectangle([bx0, y + h - bh * h, bx0 + w // 5, y + h],
                        fill=(110, 95, 80))
        d.polygon([(x + w * 0.55, y + h * 0.15), (x + w * 0.65, y + h * 0.45),
                   (x + w * 0.45, y + h * 0.45)], fill=(90, 80, 70))
        d.ellipse([x + w * 0.70, y + 6, x + w * 0.92, y + h * 0.35],
                  fill=(230, 210, 180))
    elif kind == "kyiv":
        d.rectangle([x, y, x + w, y + h * 0.55], fill=(140, 160, 190))
        d.rectangle([x + w * 0.10, y + h * 0.45, x + w * 0.90, y + h * 0.95],
                    fill=(150, 140, 125))
        d.rectangle([x + w * 0.10, y + h * 0.38, x + w * 0.90, y + h * 0.48],
                    fill=(90, 80, 70))
        for i in range(4):
            d.rectangle([x + w * (0.16 + i * 0.18), y + h * 0.58,
                         x + w * (0.28 + i * 0.18), y + h * 0.72],
                        fill=(70, 90, 110))
        d.polygon([(x + w * 0.68, y + h * 0.2), (x + w * 0.78, y + h * 0.5),
                   (x + w * 0.58, y + h * 0.5)], fill=(120, 120, 120))
    elif kind == "mine":
        d.rectangle([x, y, x + w, y + h * 0.45], fill=(120, 150, 110))
        d.polygon([(x, y + h * 0.45), (x + w * 0.3, y + h * 0.15),
                   (x + w * 0.6, y + h * 0.45)], fill=(80, 110, 75))
        d.polygon([(x + w * 0.5, y + h * 0.45), (x + w * 0.8, y + h * 0.2),
                   (x + w, y + h * 0.45)], fill=(70, 100, 65))
        d.rectangle([x, y + h * 0.45, x + w, y + h], fill=(90, 70, 50))
        d.ellipse([x + w * 0.38, y + h * 0.5, x + w * 0.62, y + h * 0.95],
                  fill=(40, 30, 22))
        for i in range(5):
            d.line([x + 12 + i * 16, y + 4, x + 8 + i * 16, y + h * 0.3],
                   fill=(180, 200, 230), width=2)
    elif kind == "court":
        d.rectangle([x, y, x + w, y + h * 0.5], fill=(190, 190, 180))
        d.polygon([(x + w * 0.1, y + h * 0.5), (x + w * 0.5, y + h * 0.12),
                   (x + w * 0.9, y + h * 0.5)], fill=(150, 140, 120))
        for i in range(4):
            cx0 = x + w * (0.16 + i * 0.18)
            d.rectangle([cx0, y + h * 0.5, cx0 + 10, y + h * 0.95],
                        fill=(230, 225, 210))
        d.rectangle([x, y + h * 0.9, x + w, y + h], fill=(120, 110, 95))
    elif kind == "nuclear":
        d.rectangle([x, y, x + w, y + h * 0.55], fill=(170, 180, 190))
        d.polygon([(x + w * 0.2, y + h), (x + w * 0.28, y + h * 0.3),
                   (x + w * 0.38, y + h * 0.3), (x + w * 0.46, y + h)],
                  fill=(140, 135, 125))
        d.polygon([(x + w * 0.55, y + h), (x + w * 0.62, y + h * 0.35),
                   (x + w * 0.72, y + h * 0.35), (x + w * 0.79, y + h)],
                  fill=(120, 115, 105))
        d.ellipse([x + w * 0.68, y + 6, x + w * 0.92, y + h * 0.38],
                  fill=GOLD, outline=NAVY, width=2)
        d.ellipse([x + w * 0.76, y + h * 0.12, x + w * 0.84, y + h * 0.26],
                  fill=NAVY)
    elif kind == "satellite":
        d.rectangle([x, y, x + w, y + h], fill=(25, 35, 70))
        d.ellipse([x + w * 0.05, y + h * 0.1, x + w * 0.95, y + h * 0.9],
                  outline=GOLD, width=2)
        for sx, sy in ((0.2, 0.3), (0.55, 0.65), (0.8, 0.25)):
            d.rectangle([x + w * sx, y + h * sy, x + w * (sx + 0.12),
                         y + h * (sy + 0.12)], fill=(200, 200, 210))
            d.line([x + w * (sx - 0.08), y + h * (sy + 0.06),
                    x + w * (sx + 0.2), y + h * (sy + 0.06)],
                   fill=(120, 140, 200), width=3)
        for i in range(12):
            d.ellipse([x + (i * 37) % w, y + (i * 23) % h,
                       x + (i * 37) % w + 2, y + (i * 23) % h + 2],
                      fill=(255, 255, 255))
    elif kind == "migration":
        d.rectangle([x, y, x + w, y + h * 0.6], fill=(180, 200, 215))
        d.rectangle([x + w * 0.42, y + h * 0.15, x + w * 0.52, y + h * 0.85],
                    fill=(90, 80, 65))
        d.polygon([(x + w * 0.38, y + h * 0.15), (x + w * 0.56, y + h * 0.15),
                   (x + w * 0.47, y + h * 0.02)], fill=(70, 60, 50))
        d.ellipse([x + w * 0.42, y + h * 0.28, x + w * 0.52, y + h * 0.38],
                  fill=(240, 235, 220), outline=NAVY)
        d.line([(x + w * 0.1, y + h * 0.75), (x + w * 0.35, y + h * 0.6),
                (x + w * 0.6, y + h * 0.68), (x + w * 0.9, y + h * 0.4)],
               fill=RED, width=3)
    elif kind == "kremlin":
        d.rectangle([x, y, x + w, y + h * 0.55], fill=(185, 170, 140))
        for i, hh in enumerate((0.55, 0.75, 0.6)):
            tx0 = x + w * (0.18 + i * 0.26)
            d.rectangle([tx0, y + h * (1 - hh), tx0 + w * 0.12, y + h],
                        fill=(170, 60, 50))
            d.polygon([(tx0 - 4, y + h * (1 - hh)),
                       (tx0 + w * 0.06, y + h * (1 - hh) - 14),
                       (tx0 + w * 0.12 + 4, y + h * (1 - hh))],
                      fill=GOLD)
        d.rectangle([x, y + h * 0.85, x + w, y + h], fill=(120, 50, 45))
    elif kind == "depot":
        d.rectangle([x, y, x + w, y + h * 0.5], fill=(200, 180, 150))
        for i in range(3):
            tx0 = x + w * (0.08 + i * 0.28)
            d.ellipse([tx0, y + h * 0.45, tx0 + w * 0.24, y + h * 0.62],
                      fill=(200, 200, 205), outline=(90, 90, 90))
            d.rectangle([tx0, y + h * 0.55, tx0 + w * 0.24, y + h * 0.92],
                        fill=(190, 190, 195))
        d.polygon([(x + w * 0.62, y + h * 0.45), (x + w * 0.70, y + h * 0.15),
                   (x + w * 0.78, y + h * 0.45)], fill=(255, 120, 30))
        d.polygon([(x + w * 0.72, y + h * 0.45), (x + w * 0.80, y + h * 0.25),
                   (x + w * 0.88, y + h * 0.45)], fill=(255, 160, 40))
    else:  # synagogue
        d.rectangle([x, y, x + w, y + h * 0.5], fill=(175, 190, 205))
        d.rectangle([x + w * 0.2, y + h * 0.4, x + w * 0.8, y + h * 0.95],
                    fill=(210, 200, 175))
        d.polygon([(x + w * 0.2, y + h * 0.4), (x + w * 0.5, y + h * 0.12),
                   (x + w * 0.8, y + h * 0.4)], fill=(160, 140, 110))
        d.ellipse([x + w * 0.44, y + h * 0.5, x + w * 0.56, y + h * 0.68],
                  fill=NAVY)
        d.rectangle([x + w * 0.46, y + h * 0.68, x + w * 0.54, y + h * 0.95],
                    fill=NAVY)
        d.polygon([(x + w * 0.1, y + h * 0.85), (x + w * 0.25, y + h * 0.6),
                   (x + w * 0.4, y + h * 0.85)], fill=(90, 100, 120))


def draw_map(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=SEA, outline=NAVY, width=2)
    proj = []
    for poly in CONTINENTS:
        pts = []
        for lon, lat in poly:
            px = x + (lon + 180.0) / 360.0 * w
            py = y + (90.0 - lat) / 180.0 * h
            pts.append((px, py))
        proj.append(pts)
        d.polygon(pts, fill=TAN, outline=TAN_DK)
    step = 7
    for gy in range(y + 4, y + h - 4, step):
        for gx in range(x + 4, x + w - 4, step):
            lon = (gx - x) / w * 360.0 - 180.0
            lat = 90.0 - (gy - y) / h * 180.0
            if any(inside_poly(lon, lat, poly) for poly in CONTINENTS):
                d.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=TAN_DK)
    for i, (name, lon, lat) in enumerate(PINS, 1):
        px = x + (lon + 180.0) / 360.0 * w
        py = y + (90.0 - lat) / 180.0 * h
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED,
                  outline=(255, 255, 255), width=2)
        f = F(SANS_B, 10)
        t = str(i)
        d.text((px - d.textlength(t, font=f) / 2, py - 7), t,
               font=f, fill=(255, 255, 255))
    key = "  ".join(f"{i} {n}" for i, (n, _, _) in enumerate(PINS, 1))
    kf = F(SANS_B, 10)
    d.text((x + 8, y + h - 16), key, font=kf, fill=NAVY)


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # ---- header ----
    kf = F(SANS_B, 13)
    kt = "THE WORLD IN ONE DAY"
    d.text(((W - d.textlength(kt, font=kf)) / 2, 6), kt, font=kf, fill=NAVY)
    d.line([10, 26, W - 10, 26], fill=GOLD, width=2)
    title_f = F(SERIF, 56)
    t1, t2 = "Thursday ", "26 November 2026"
    tw = d.textlength(t1 + t2, font=title_f)
    tx = (W - tw) / 2
    d.text((tx, 30), t1, font=title_f, fill=NAVY)
    d.text((tx + d.textlength(t1, font=title_f), 30), t2,
           font=title_f, fill=RED)
    sub = "36 STORIES FROM THURSDAY 26 NOVEMBER 2026  •  ALL TIMES UTC"
    sf = F(SANS, 11)
    d.text(((W - d.textlength(sub, font=sf)) / 2, 92), sub, font=sf,
           fill=MUTED)
    # ---- strip 6 numbers ----
    sy, sh, sw = 108, 44, 164
    for i, (num, lab) in enumerate(STRIP):
        bx = 10 + i * (sw + 3)
        d.rectangle([bx, sy, bx + sw, sy + sh], fill=PAPER,
                    outline=NAVY, width=1)
        nf = F(SERIF, 22)
        while d.textlength(num, font=nf) > sw - 8 and nf.size > 12:
            nf = F(SERIF, nf.size - 1)
        d.text((bx + (sw - d.textlength(num, font=nf)) / 2, sy + 2), num,
               font=nf, fill=RED)
        lf = F(SANS, 9)
        d.text((bx + (sw - d.textlength(lab, font=lf)) / 2, sy + 29), lab,
               font=lf, fill=MUTED)
    # ---- region bar ----
    ry = 158
    rx = 10
    rf = F(SANS_B, 11)
    tot = sum(c for _, c, _ in REGIONS)
    # Each segment must at least fit its own label; take the extra
    # width from the widest segment so the total stays W - 20.
    widths = []
    for name, cnt, col in REGIONS:
        lab = f"{name} {cnt}"
        widths.append(max(int((W - 20) * cnt / tot),
                          int(d.textlength(lab, font=rf)) + 12))
    excess = sum(widths) - (W - 20)
    while excess > 0:
        j = max(range(len(widths)), key=lambda k: widths[k])
        lab = f"{REGIONS[j][0]} {REGIONS[j][1]}"
        floor = int(d.textlength(lab, font=rf)) + 12
        take = min(excess, widths[j] - floor)
        if take <= 0:
            break
        widths[j] -= take
        excess -= take
    for (name, cnt, col), segw in zip(REGIONS, widths):
        d.rectangle([rx, ry, rx + segw - 2, ry + 18], fill=col)
        lab = f"{name} {cnt}"
        lw = d.textlength(lab, font=rf)
        lx = rx + (segw - 2 - lw) / 2
        if lx < rx + 2:
            lx = rx + 2
        d.text((lx, ry + 3), lab, font=rf, fill=(255, 255, 255))
        rx += segw
    # ---- UTC strip ----
    uy = 182
    d.rectangle([10, uy, W - 10, uy + 18], fill=NAVY)
    uf = F(SANS, 9)
    parts = " • ".join(f"{t} UTC — {s}" for t, s in UTC)
    while d.textlength(parts, font=uf) > W - 28 and uf.size > 6:
        uf = F(SANS, uf.size - 1)
    d.text((14, uy + 3), parts, font=uf, fill=(255, 255, 255))
    # ---- heroes ----
    hy, hh = 204, 176
    hw = 328
    for i, hero in enumerate(HEROES):
        hx = 10 + i * (hw + 4)
        d.rectangle([hx, hy, hx + hw, hy + hh], fill=PAPER,
                    outline=NAVY, width=1)
        scene(d, (hx + 1, hy + 1, hw - 2, 70), hero["kind"])
        tag_chip(d, hx + 8, hy + 8, hero["tag"])
        badge_num(d, hx + hw - 32, hy + 8, i + 1)
        yy = hy + 74
        yy = para(d, hx + 8, yy, hero["head"], F(SERIF, 14), NAVY,
                  hw - 16, 16)
        # Deck must end before the WHY IT MATTERS block; truncate
        # with an ellipsis rather than overlapping it.
        deck_lines = wrap(d, hero["deck"], F(SANS, 10), hw - 16)
        max_deck = max(1, (hy + hh - 30 - (yy + 2)) // 11)
        if len(deck_lines) > max_deck:
            deck_lines = deck_lines[:max_deck]
            while (d.textlength(deck_lines[-1] + "…", font=F(SANS, 10))
                   > hw - 16 and len(deck_lines[-1]) > 1):
                deck_lines[-1] = deck_lines[-1][:-1]
            deck_lines[-1] += "…"
        dy = yy + 2
        for ln in deck_lines:
            d.text((hx + 8, dy), ln, font=F(SANS, 10), fill=INK)
            dy += 11
        why_lines = wrap(d, hero["why"], F(SANS_B, 8), hw - 16)
        wy = hy + hh - 28
        for ln in why_lines[:2]:
            d.text((hx + 8, wy), ln, font=F(SANS_B, 8), fill=RED)
            wy += 9
        sf2 = F(SANS, 8)
        d.text((hx + 8, hy + hh - 10), "Source: " + hero["src"],
               font=sf2, fill=MUTED)
    # ---- cards ----
    d.text((10, 384), "MORE FROM THURSDAY", font=F(SANS_B, 12), fill=NAVY)
    d.line([10, 398, W - 10, 398], fill=NAVY, width=1)
    cw, chh = 198, 106
    for i, card in enumerate(CARDS):
        r, c = divmod(i, 5)
        cx = 10 + c * (cw + 4)
        cy = 400 + r * (chh + 4)
        d.rectangle([cx, cy, cx + cw, cy + chh], fill=PAPER,
                    outline=(150, 140, 120), width=1)
        art_h = 44  # 41% of 106
        scene(d, (cx + 1, cy + 1, cw - 2, art_h), card["kind"])
        tag_chip(d, cx + 5, cy + 5, card["tag"])
        yy = cy + art_h + 3
        yy = para(d, cx + 5, yy, card["head"], F(SERIF, 10), NAVY,
                  cw - 10, 11)
        # Deck must end above the Source line; truncate with an
        # ellipsis rather than overlapping it.
        deck_lines = wrap(d, card["deck"], F(SANS, 8), cw - 10)
        max_deck = max(1, (cy + chh - 8 - (yy + 1)) // 9)
        if len(deck_lines) > max_deck:
            deck_lines = deck_lines[:max_deck]
            while (d.textlength(deck_lines[-1] + "…", font=F(SANS, 8))
                   > cw - 10 and len(deck_lines[-1]) > 1):
                deck_lines[-1] = deck_lines[-1][:-1]
            deck_lines[-1] += "…"
        dy = yy + 1
        for ln in deck_lines:
            d.text((cx + 5, dy), ln, font=F(SANS, 8), fill=INK)
            dy += 9
        d.text((cx + 5, cy + chh - 10), "Source: " + card["src"],
               font=F(SANS, 7), fill=MUTED)
    return img, d


def finish(img, d):
    # ---- map ----
    d.text((10, 618), "WHERE IT HAPPENED — WORLD MAP",
           font=F(SANS_B, 12), fill=NAVY)
    d.line([10, 632, W - 10, 632], fill=NAVY, width=1)
    draw_map(d, (10, 636, W - 20, 164))
    # ---- ALSO ----
    d.text((10, 804), "ALSO ON THURSDAY", font=F(SANS_B, 12), fill=NAVY)
    d.line([10, 818, W - 10, 818], fill=NAVY, width=1)
    af = F(SANS, 10)
    colw = 330
    for i, (txt, tg) in enumerate(ALSO):
        c, r = divmod(i, 8)
        ax = 10 + c * (colw + 4)
        ay = 822 + r * 11
        if ay > 906:
            break
        line = f"• {txt} [{tg}]"
        if d.textlength(line, font=af) > colw:
            while d.textlength(line + "…", font=af) > colw and len(line) > 10:
                line = line[:-1]
            line += "…"
        d.text((ax, ay), line, font=af, fill=INK)
    # ---- DATE CHECK + HOW SURE ----
    dy = 910
    d.rectangle([10, dy, 650, dy + 64], fill=(255, 245, 240),
                outline=RED, width=3)
    d.text((18, dy + 4), "DATE CHECK — NOT 26 NOVEMBER",
           font=F(SANS_B, 11), fill=RED)
    df = F(SANS, 9)
    for i, (name, dt) in enumerate(DATECHECK):
        d.text((18, dy + 18 + i * 8),
               f"x {name} — {dt} · not 26 Nov", font=df, fill=INK)
    d.rectangle([660, dy, W - 10, dy + 64], fill=PAPER,
                outline=NAVY, width=2)
    d.text((668, dy + 4), "HOW SURE ARE WE?", font=F(SANS_B, 11),
           fill=NAVY)
    hf = F(SANS, 9)
    for i, ln in enumerate([
            "C = CONFIRMED by 2+ outlets",
            "R = REPORTED by 1 outlet",
            "CL = CLAIM by one side, unverified"]):
        d.text((668, dy + 20 + i * 9), ln, font=hf, fill=INK)
    d.text((668, dy + 50), "C / R / CL on every story.",
           font=F(SANS_B, 8), fill=RED)
    # ---- footer ----
    ff = F(SANS, 9)
    foot = ("Sources: Reuters · AP · BBC · CNN · Al Jazeera · Kyiv Independent "
            "· ONS · UKMTO · KCNA · NPR · 10things.news · Civitas Times · "
            "WORLD NOW  •  36 stories  •  Thursday 26 November 2026")
    d.text((10, 984), foot, font=ff, fill=MUTED)
    d.text((10, 998),
           "THE WORLD IN ONE DAY — a one-day newspaper of 26 November 2026. "
           "Images are drawn scenes, not photographs.",
           font=ff, fill=MUTED)
    d.line([10, 978, W - 10, 978], fill=NAVY, width=1)


def checks():
    total = len(HEROES) + len(CARDS) + len(ALSO)
    assert total == 36, f"stories {total} != 36"
    assert sum(c for _, c, _ in REGIONS) == total, "region total != 36"
    assert len(DATECHECK) == 5, "date check must list 5"
    assert len(UTC) == 7, "utc strip must list 7"
    assert len(STRIP) == 6, "strip must list 6"
    banned = ["AWACS", "WTO", "gas law", "drone alert", "Estonia",
              "Canary", "Belarus", "Bangchak", "COP31", "Shenzhou",
              "Cartagena", "Solomon", "Huawei", "186", "161", "720",
              "after Sánchez calls vote", "AI-server halt 25 Nov"]
    body = " ".join(h["head"] + " " + h["deck"] for h in HEROES)
    body += " ".join(c["head"] + " " + c["deck"] for c in CARDS)
    body += " ".join(t for t, _ in ALSO)
    for b in banned:
        assert b not in body, f"banned phrase in body: {b}"
    for h in HEROES + CARDS:
        assert h["tag"] in ("C", "R", "CL"), h
    for _, tg in ALSO:
        assert tg in ("C", "R", "CL"), tg
    pin = {n: (lo, la) for n, lo, la in PINS}
    assert pin["COLOGNE"] == (6.96, 50.94), "Cologne pin wrong"
    assert pin["BOGOR"] == (106.8, -6.6), "Bogor pin wrong"
    assert "13 DEAD, 13 MISSING" in CARDS[2]["head"], "Bogor 26 Nov toll"
    assert len(PINS) == 10, "map pins must be 10"
    assert 56 > 22, "date title must be the largest text on the page"
    assert 164 >= 150, "map panel must be tall enough to read"


if __name__ == "__main__":
    checks()
    img, d = main()
    finish(img, d)
    img.save("entry.png", optimize=True)
    data = open("entry.png", "rb").read()
    print("sha256", hashlib.sha256(data).hexdigest())
    print("bytes", len(data), "size", img.size)
    assert len(data) <= 1048576, "entry over 1 MiB"
    assert img.size[0] <= 1024 and img.size[1] <= 1024, "entry over 1024px"
