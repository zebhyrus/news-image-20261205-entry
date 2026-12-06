#!/usr/bin/env python3
"""Render THE WORLD TODAY, Saturday 5 December 2026, as a 1024x1024 PNG.
Fresh implementation from the prose brief; no network; deterministic output.
Usage: python3 render.py [out.png]  (default: entry.png next to this file)
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

PAPER = (243, 234, 210)
INK = (20, 20, 20)
RED = (158, 27, 27)
NAVY = (22, 41, 77)
GRAY = (85, 85, 85)
LGRAY = (120, 112, 95)
BADGE = {
    "OFFICIAL": (23, 114, 69),
    "CONFIRMED": (15, 111, 122),
    "REPORTED": (138, 109, 27),
    "CLAIM": (176, 30, 30),
}

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, font, color, max_w, leading):
    lines = wrap(draw, text, font, max_w)
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=color)
        y += leading
    return y


def center(draw, y, text, font, color, cx=512):
    w = draw.textlength(text, font=font)
    draw.text((cx - w / 2, y), text, font=font, fill=color)


def badge(draw, x, y, level):
    font = F(SANS_B, 9)
    tw = draw.textlength(level, font=font)
    bw, bh = int(tw) + 8, 13
    draw.rounded_rectangle([x, y, x + bw, y + bh], radius=3, fill=BADGE[level])
    draw.text((x + 4, y + 2), level, font=font, fill=(255, 255, 255))
    return bw


def kicker(draw, x, y, text, size=10):
    font = F(SANS_B, size)
    draw.text((x + 1, y + 1), text, font=font, fill=(0, 0, 0))
    draw.text((x, y), text, font=font, fill=(255, 255, 255))


def source_line(draw, x, y, level, source):
    bw = badge(draw, x, y, level)
    draw.text((x + bw + 5, y + 1), source, font=F(SANS, 10), fill=GRAY)

LEADS = [
    {
        "kicker": "STRAIT OF HORMUZ",
        "headline": "F-16 DOWN NEAR HORMUZ; PILOT RESCUED BY DRONE BOAT",
        "body": ("A US F-16 went down near the Strait of Hormuz on Friday and the pilot "
                 "was rescued by a Saronic Corsair drone boat, CENTCOM said. Iran claims "
                 "another US jet shot it down by mistake; the US is probing friendly fire."),
        "level": "CONFIRMED",
        "source": "WSJ; CENTCOM; CNN — 5 Dec",
        "art": "f16",
    },
    {
        "kicker": "FUJIAN, CHINA",
        "headline": "TUNNEL FIRE IN CHINA KILLS 26, MOST ON A BUS",
        "body": ("A truck caught fire in the Jikeng Tunnel late Friday, trapping a bus "
                 "behind it. 26 dead, 10 hurt, 5 detained. The deadliest tunnel fire "
                 "in years."),
        "level": "OFFICIAL",
        "source": "CCTV via AFP — 5 Dec",
        "art": "tunnel",
    },
    {
        "kicker": "BALOCHISTAN, PAKISTAN",
        "headline": "GUNMEN STORM PAKISTAN MINE; 16 DEAD, HOSTAGES FREED",
        "body": ("Militants raided the Reko Diq copper-gold camp before dawn Saturday, "
                 "taking about 30 hostage. By night all 7 gunmen were dead; 8 hostages "
                 "had been executed; more than 1,000 workers were evacuated."),
        "level": "CONFIRMED",
        "source": "AP; Pakistan govt — 5 Dec",
        "art": "mine",
    },
]

GRID = [
    {"kicker": "FORT HOOD", "tag": "1ST SINCE 1961",
     "headline": "Hasan executed by firing squad at Fort Hood",
     "body": "First US military execution since 1961.",
     "level": "OFFICIAL", "source": "AP — 5 Dec", "art": "court"},
    {"kicker": "RED SEA", "tag": "INTERCEPTED",
     "headline": "Saudi defenses down Houthi missile",
     "body": "Houthis hit Red Sea port as coalition bombs Sanaa.",
     "level": "REPORTED", "source": "AP — 5 Dec", "art": "missile"},
    {"kicker": "LONDON", "tag": "600,000+",
     "headline": "MI6 chief: 600,000+ Russian troops killed",
     "body": "Warns of AI catastrophe ahead.",
     "level": "REPORTED", "source": "AP — 5 Dec", "art": "eye"},
    {"kicker": "WASHINGTON", "tag": "JAN 1",
     "headline": "Trump names Waltz press secretary",
     "body": "Starts Jan 1; post empty since October.",
     "level": "CONFIRMED", "source": "AP — 5 Dec", "art": "podium"},
    {"kicker": "DOHA", "tag": "FORUM",
     "headline": "Qatar PM: diplomacy takes courage",
     "body": "Gaza talks under way; UN condemns Israel.",
     "level": "REPORTED", "source": "5 Dec", "art": "forum"},
    {"kicker": "JERUSALEM", "tag": "UNITY OFFER",
     "headline": "Eisenkot rejects Netanyahu unity offer",
     "body": "Ex-general turns down a wartime pact.",
     "level": "REPORTED", "source": "5 Dec", "art": "dome"},
    {"kicker": "UKRAINE TALKS", "tag": "NO BREAKTHROUGH",
     "headline": "Putin meets US envoy Witkoff",
     "body": "No breakthrough on Ukraine.",
     "level": "REPORTED", "source": "5 Dec", "art": "table"},
    {"kicker": "MOSCOW", "tag": "SUMMONED",
     "headline": "Russia summons UK and French envoys",
     "body": "Over an alleged leaked transcript.",
     "level": "REPORTED", "source": "5 Dec", "art": "embassy"},
    {"kicker": "MIAMI", "tag": "NO PUTIN",
     "headline": "Trump: no Putin at G20",
     "body": "Says he does not expect him at the summit.",
     "level": "REPORTED", "source": "5 Dec", "art": "g20"},
    {"kicker": "WASHINGTON", "tag": "AI TOOL",
     "headline": "Agency hacks tied to China-linked hackers",
     "body": "CIA, FBI and USDA breaches used an AI tool.",
     "level": "REPORTED", "source": "NYT — 5 Dec", "art": "laptop"},
]

BRIEFS = [
    ("Gaza floods swamp Khan Younis shelters; a child killed", "Al Jazeera, 5 Dec", "REPORTED"),
    ("Russian attacks hit Kyiv and other areas", "5 Dec", "REPORTED"),
    ("IRGC claims US unmanned vessel captured overnight", "Iranian state media, 5 Dec", "CLAIM"),
    ("Trump Reagan Library speech defends foreign policy", "AP, 5 Dec", "REPORTED"),
    ("Democrats see leverage to restrict Trump's Iran war as shutdown looms", "AP, 5 Dec", "REPORTED"),
    ("Australia Woolworths data breach", "5 Dec", "REPORTED"),
    ("Tunisia migrant boat deaths", "5 Dec", "REPORTED"),
    ("Nigeria refinery deal", "5 Dec", "REPORTED"),
    ("Iran currency collapse", "5 Dec", "REPORTED"),
    ("French deportation of activist Andreas Malm", "5 Dec", "REPORTED"),
    ("German hospital ransomware", "5 Dec", "REPORTED"),
    ("New Zealand cocaine bust", "5 Dec", "REPORTED"),
    ("Mexico cartel drone attack", "5 Dec", "REPORTED"),
    ("ICE shooting in San Antonio", "5 Dec", "REPORTED"),
    ("Trump renames California forest after John Wayne", "5 Dec", "REPORTED"),
    ("21 infant remains found at Irish single mothers' home", "5 Dec", "REPORTED"),
    ("Chess: Sindarov keeps lead after draw vs Gukesh, Geneva", "5 Dec", "REPORTED"),
    ("Slovenia votes Sunday on tax-relief referendum (preview)", "5 Dec", "REPORTED"),
    ("Luigi Mangione: 'not a hero'", "AP, 5 Dec", "REPORTED"),
    ("Man United bus blocked; kickoff delayed 95 min vs Coventry", "AP, 5 Dec", "REPORTED"),
    ("Ukraine warns Russian attacks threaten 5% of GDP", "5 Dec", "REPORTED"),
]

TIMELINE = [
    ("01:30", "Gunmen storm Reko Diq camp before dawn (AP)"),
    ("02:30", "Iran claims F-16 downed by friendly fire (IRIB)"),
    ("05:33", "Trump names Waltz press secretary (AP)"),
    ("10:43", "Reko Diq attack first reported; 5 killed (AP)"),
    ("13:46", "Fujian tunnel fire toll reaches 26 (CCTV)"),
    ("17:00", "Reko Diq operation ends; 7 gunmen dead (Pakistan govt)"),
    ("19:17", "Hasan executed at Fort Hood (AP)"),
]

PINS = [
    (1, "Hormuz", 26.5, 56.0),
    (2, "Fujian", 27.3, 120.2),
    (3, "Balochistan", 29.0, 62.0),
    (4, "Washington", 38.9, -77.0),
    (5, "Texas", 31.1, -97.8),
    (6, "Paris", 48.9, 2.35),
    (7, "Gaza", 31.5, 34.5),
    (8, "Kyiv", 50.45, 30.52),
    (9, "Geneva", 46.2, 6.14),
    (10, "Doha", 25.29, 51.53),
    (11, "London", 51.5, -0.12),
    (12, "Canberra", -35.28, 149.13),
]

def art_f16(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(14, 30, 58))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(18, 58, 92))
    for i in range(3):
        d.line([x + 20 + i * 90, y + h - 14, x + 70 + i * 90, y + h - 14],
               fill=(120, 170, 210), width=2)
    d.polygon([(x + 150, y + 18), (x + 235, y + 52), (x + 205, y + 58),
               (x + 150, y + 42)], fill=(150, 155, 165))
    d.polygon([(x + 175, y + 30), (x + 215, y + 22), (x + 210, y + 34),
               (x + 180, y + 40)], fill=(120, 125, 135))
    d.polygon([(x + 150, y + 18), (x + 132, y + 8), (x + 142, y + 30)],
              fill=(120, 125, 135))
    d.ellipse([x + 250, y + 58, x + 282, y + 82], fill=(255, 150, 40))
    d.ellipse([x + 258, y + 64, x + 274, y + 76], fill=(255, 210, 90))
    d.polygon([(x + 60, y + h - 22), (x + 110, y + h - 22), (x + 100, y + h - 10),
               (x + 70, y + h - 10)], fill=(220, 225, 230))
    d.rectangle([x + 80, y + h - 30, x + 84, y + h - 22], fill=(200, 205, 210))


def art_tunnel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(26, 26, 26))
    d.pieslice([x + 84, y - 6, x + w - 84, y + h - 6], 180, 360, fill=(8, 8, 8))
    d.arc([x + 84, y - 6, x + w - 84, y + h - 6], 180, 360, fill=(120, 120, 120),
          width=3)
    d.polygon([(x + 130, y + 34), (x + 158, y + 66), (x + 146, y + 86),
               (x + 118, y + 66)], fill=(255, 120, 20))
    d.polygon([(x + 162, y + 44), (x + 184, y + 70), (x + 170, y + 88),
               (x + 148, y + 68)], fill=(255, 190, 40))
    d.ellipse([x + 118, y + 22, x + 158, y + 44], fill=(90, 90, 90))
    d.ellipse([x + 166, y + 16, x + 200, y + 38], fill=(70, 70, 70))
    d.rectangle([x + 210, y + 58, x + 300, y + 84], fill=(90, 30, 25))
    for i in range(4):
        d.rectangle([x + 218 + i * 20, y + 64, x + 232 + i * 20, y + 74],
                    fill=(255, 220, 120))


def art_mine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 217, 176))
    d.ellipse([x + w - 52, y + 8, x + w - 22, y + 38], fill=(255, 210, 110))
    d.polygon([(x, y + h), (x + 90, y + 22), (x + 190, y + h)], fill=(150, 110, 70))
    d.polygon([(x + 130, y + h), (x + 230, y + 34), (x + w, y + h)],
              fill=(120, 88, 55))
    d.polygon([(x + 60, y + h - 46), (x + 78, y + h - 46), (x + 92, y + h - 8),
               (x + 46, y + h - 8)], fill=(70, 70, 70))
    d.line([x + 69, y + h - 46, x + 69, y + h - 66], fill=(70, 70, 70), width=3)
    d.line([x + 69, y + h - 66, x + 96, y + h - 46], fill=(70, 70, 70), width=2)
    d.ellipse([x + 200, y + 20, x + 232, y + 34], fill=(90, 90, 90))
    d.line([x + 196, y + 26, x + 236, y + 26], fill=(60, 60, 60), width=2)
    d.line([x + 216, y + 34, x + 216, y + 44], fill=(60, 60, 60), width=2)


def art_court(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(38, 52, 74))
    for i in range(3):
        d.rectangle([x + 30 + i * 55, y + 10, x + 44 + i * 55, y + h - 8],
                    fill=(210, 205, 190))
    d.rectangle([x + 14, y + 6, x + w - 14, y + 12], fill=(210, 205, 190))
    d.polygon([(x + 150, y + 12), (x + 156, y + 26), (x + 170, y + 26),
               (x + 159, y + 34), (x + 163, y + 48), (x + 150, y + 40),
               (x + 137, y + 48), (x + 141, y + 34), (x + 130, y + 26),
               (x + 144, y + 26)], fill=(255, 205, 60))


def art_missile(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(10, 16, 34))
    d.arc([x + 20, y + 4, x + 150, y + h + 30], 200, 330, fill=(200, 210, 220),
          width=2)
    d.polygon([(x + 130, y + 10), (x + 138, y + 22), (x + 146, y + 10),
               (x + 138, y + 30), (x + 122, y + 30), (x + 130, y + 22),
               (x + 122, y + 10)], fill=(255, 170, 40))
    d.ellipse([x + 128, y + 14, x + 142, y + 28], fill=(255, 230, 120))


def art_eye(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 20, 24))
    d.line([x + 8, y + 8, x + 60, y + 8], fill=(40, 160, 170), width=1)
    d.line([x + 130, y + 40, x + 185, y + 40], fill=(40, 160, 170), width=1)
    d.ellipse([x + 62, y + 10, x + 132, y + 42], outline=(80, 220, 230), width=2)
    d.ellipse([x + 88, y + 18, x + 106, y + 34], fill=(80, 220, 230))


def art_podium(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(28, 44, 84))
    d.rectangle([x + 14, y + 8, x + 34, y + 34], fill=(178, 34, 52))
    d.rectangle([x + 14, y + 8, x + 34, y + 15], fill=(255, 255, 255))
    d.rectangle([x + 14, y + 22, x + 34, y + 28], fill=(255, 255, 255))
    d.rectangle([x + 158, y + 8, x + 178, y + 34], fill=(60, 90, 160))
    d.rectangle([x + 158, y + 8, x + 178, y + 15], fill=(255, 255, 255))
    d.rectangle([x + 158, y + 22, x + 178, y + 28], fill=(255, 255, 255))
    d.polygon([(x + 76, y + 20), (x + 116, y + 20), (x + 110, y + h - 4),
               (x + 82, y + h - 4)], fill=(120, 84, 50))
    d.line([x + 96, y + 20, x + 96, y + 8], fill=(220, 220, 220), width=2)
    d.ellipse([x + 92, y + 4, x + 100, y + 12], fill=(220, 220, 220))


def art_forum(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 96, 96))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(120, 84, 50))
    for i, c in enumerate([(128, 0, 32), (255, 255, 255), (0, 120, 60),
                           (20, 40, 120)]):
        fx = x + 30 + i * 40
        d.line([fx, y + 10, fx, y + h - 12], fill=(230, 230, 230), width=2)
        d.rectangle([fx, y + 10, fx + 22, y + 24], fill=c)


def art_dome(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 214, 160))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(180, 150, 110))
    d.pieslice([x + 76, y + 2, x + 116, y + 42], 180, 360, fill=(212, 160, 40))
    d.rectangle([x + 82, y + 22, x + 110, y + h - 16], fill=(230, 220, 200))
    d.rectangle([x + 20, y + 30, x + 60, y + h - 16], fill=(210, 195, 165))
    d.rectangle([x + 132, y + 30, x + 172, y + h - 16], fill=(210, 195, 165))


def art_table(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 214, 190))
    d.rectangle([x + 16, y + 6, x + 44, y + 26], fill=(178, 34, 52))
    d.rectangle([x + 16, y + 6, x + 44, y + 12], fill=(255, 255, 255))
    d.rectangle([x + 16, y + 19, x + 44, y + 24], fill=(255, 255, 255))
    d.rectangle([x + 148, y + 6, x + 176, y + 26], fill=(255, 255, 255))
    d.rectangle([x + 148, y + 12, x + 176, y + 19], fill=(0, 90, 180))
    d.rectangle([x + 148, y + 19, x + 176, y + 26], fill=(200, 30, 30))
    d.rectangle([x + 30, y + 34, x + w - 30, y + h - 8], fill=(120, 84, 50))
    d.rectangle([x + 30, y + 34, x + w - 30, y + 40], fill=(150, 110, 70))


def art_embassy(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(150, 155, 160))
    d.rectangle([x + 56, y + 12, x + w - 56, y + h - 6], fill=(235, 230, 220))
    for i in range(4):
        d.rectangle([x + 66 + i * 18, y + 20, x + 76 + i * 18, y + h - 6],
                    fill=(190, 185, 175))
    d.polygon([(x + 50, y + 12), (x + 96, y - 2), (x + 142, y + 12)],
              fill=(200, 40, 40))
    d.rectangle([x + 16, y + 8, x + 38, y + 24], fill=(20, 40, 120))
    d.rectangle([x + 154, y + 8, x + 176, y + 24], fill=(0, 60, 160))
    d.rectangle([x + 161, y + 8, x + 168, y + 24], fill=(255, 255, 255))
    d.rectangle([x + 168, y + 8, x + 176, y + 24], fill=(200, 30, 30))


def art_g20(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 90, 160))
    d.ellipse([x + 66, y + 2, x + 126, y + h - 2], fill=(90, 160, 220))
    d.ellipse([x + 78, y + 10, x + 96, y + 22], fill=(80, 180, 90))
    d.ellipse([x + 100, y + 28, x + 118, y + 42], fill=(80, 180, 90))
    d.text((x + 132, y + 14), "G20", font=F(SANS_B, 22), fill=(255, 255, 255))


def art_laptop(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 22, 28))
    d.rectangle([x + 56, y + 8, x + 124, y + 36], fill=(40, 70, 110))
    d.rectangle([x + 60, y + 12, x + 120, y + 32], fill=(120, 200, 120))
    d.polygon([(x + 48, y + 36), (x + 132, y + 36), (x + 142, y + 44),
               (x + 38, y + 44)], fill=(90, 90, 95))
    d.polygon([(x + 146, y + 6), (x + 158, y + 28), (x + 134, y + 28)],
              fill=(255, 200, 30))
    d.text((x + 143, y + 12), "!", font=F(SANS_B, 12), fill=(0, 0, 0))


ARTS = {"f16": art_f16, "tunnel": art_tunnel, "mine": art_mine,
        "court": art_court, "missile": art_missile, "eye": art_eye,
        "podium": art_podium, "forum": art_forum, "dome": art_dome,
        "table": art_table, "embassy": art_embassy, "g20": art_g20,
        "laptop": art_laptop}

def draw_lead(d, col, lead):
    x = 16 + col * 334
    w = 324
    ARTS[lead["art"]](d, x, 160, w, 94)
    kicker(d, x + 6, 165, lead["kicker"])
    y = 260
    y = text_block(d, x, y, lead["headline"], F(SERIF_B, 20), INK, w, 21)
    y = text_block(d, x, y + 4, lead["body"], F(SANS, 11), INK, w, 13)
    source_line(d, x, y + 4, lead["level"], lead["source"])


def draw_grid(d, idx, g):
    col, row = idx % 5, idx // 5
    x = 16 + col * 199
    y0 = 418 + row * 124
    w = 193
    ARTS[g["art"]](d, x, y0, w, 52)
    kicker(d, x + 5, y0 + 4, g["kicker"], size=9)
    tag = g["tag"]
    tf = F(SANS_B, 10)
    kw = d.textlength(g["kicker"], font=F(SANS_B, 9))
    tw = d.textlength(tag, font=tf)
    if kw + tw + 18 < w:
        d.text((x + w - 5 - tw, y0 + 4), tag, font=tf, fill=(255, 255, 255))
    y = text_block(d, x, y0 + 56, g["headline"], F(SERIF_B, 13), INK, w, 14)
    y = text_block(d, x, y + 2, g["body"], F(SANS, 9), INK, w, 11)
    source_line(d, x, y + 2, g["level"], g["source"])


def draw_map(d, img):
    marble = Image.open(os.path.join(HERE, "assets", "blue-marble.jpg"))
    marble = marble.resize((484, 140), Image.LANCZOS)
    marble = marble.crop((0, 22, 484, 118))
    img.paste(marble, (16, 690))
    for n, _name, lat, lon in PINS:
        px = 16 + int((lon + 180) / 360 * 484)
        py = 690 + int((90 - lat) / 180 * 140 - 22)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=(176, 30, 30),
                  outline=(255, 255, 255), width=1)
        t = str(n)
        tw = d.textlength(t, font=F(SANS_B, 9))
        d.text((px - tw / 2, py - 5), t, font=F(SANS_B, 9), fill=(255, 255, 255))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "entry.png")
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    center(d, 10, "THE WORLD TODAY", F(SERIF_B, 60), INK)
    d.rectangle([16, 76, 1008, 79], fill=INK)
    center(d, 84, "Saturday 5 December 2026", F(SERIF_B, 26), RED)
    center(d, 114, "The day's world news, first reported Saturday 5 December 2026 "
                    "·  34 dated stories  ·  12 regions", F(SANS, 11), GRAY)
    d.rectangle([16, 130, 1008, 152], fill=NAVY)
    center(d, 137, "THE DAY IN NUMBERS:   26 dead in Fujian   ·   16 dead at Reko Diq"
                    "   ·   600,000 Russian dead   ·   1 F-16 down"
                    "   ·   950 rescued", F(SANS_B, 11), (255, 255, 255))

    for i, lead in enumerate(LEADS):
        draw_lead(d, i, lead)

    d.text((16, 398), "AROUND THE WORLD — 10 MORE STORIES", font=F(SANS_B, 13),
           fill=INK)
    d.line([16, 412, 1008, 412], fill=INK, width=1)
    for i, g in enumerate(GRID):
        draw_grid(d, i, g)

    d.text((16, 672), "WHERE IT HAPPENED", font=F(SANS_B, 13), fill=INK)
    d.text((512, 672), "MORE IN BRIEF — 21 STORIES", font=F(SANS_B, 13), fill=INK)
    d.line([16, 686, 500, 686], fill=INK, width=1)
    d.line([512, 686, 1008, 686], fill=INK, width=1)

    draw_map(d, img)
    d.text((16, 790), "34 DATED STORIES · 12 REGIONS — Map: NASA Blue Marble "
                       "(public domain)", font=F(SANS_B, 10), fill=INK)
    text_block(d, 16, 806, "1 Hormuz · 2 Fujian · 3 Balochistan · 4 Washington · "
               "5 Texas · 6 Paris", F(SANS, 9), INK, 484, 11)
    text_block(d, 16, 817, "7 Gaza · 8 Kyiv · 9 Geneva · 10 Doha · 11 London · "
               "12 Canberra", F(SANS, 9), INK, 484, 11)

    y = 690
    for i, (text, source, level) in enumerate(BRIEFS, 1):
        line = "%d. %s — %s · %s" % (i, text, source, level)
        font = F(SANS, 10)
        if d.textlength(line, font=font) > 496:
            font = F(SANS, 9)
        num_w = d.textlength("%d. " % i, font=F(SANS_B, 10))
        d.text((512, y), "%d. " % i, font=F(SANS_B, 10), fill=RED)
        d.text((512 + num_w, y), line[len("%d. " % i):], font=font, fill=INK)
        y += 11

    d.line([512, 916, 1008, 916], fill=INK, width=1)
    d.text((512, 922), "THE DAY IN UTC — SATURDAY 5 DECEMBER 2026",
           font=F(SANS_B, 12), fill=INK)
    y = 938
    for t, text in TIMELINE:
        d.text((512, y), t, font=F(SANS_B, 10), fill=RED)
        d.text((556, y), text, font=F(SANS, 10), fill=INK)
        y += 11

    d.rectangle([16, 836, 500, 914], outline=RED, width=2)
    d.text((24, 842), "DATE CHECK — SATURDAY 5 DECEMBER 2026",
           font=F(SANS_B, 11), fill=RED)
    text_block(d, 24, 858,
               "Every story on this page was first reported on 5 Dec 2026. The F-16 "
               "went down Friday; first US reports came Friday night (5 Dec UTC); the "
               "friendly-fire claim and US probe are Saturday. The tunnel fire started "
               "Friday 11:50pm local and was reported Saturday. The Reko Diq raid began "
               "before dawn Saturday. First reported 4 Dec (Papua toll 64, Nvidia "
               "filing, Bitcoin under $50,000, OECD forecast): NOT in this paper.",
               F(SANS, 10), INK, 460, 12)

    d.rectangle([16, 920, 500, 1008], outline=INK, width=1)
    d.text((24, 926), "HOW SURE ARE WE?", font=F(SANS_B, 11), fill=INK)
    legend = [("OFFICIAL", "Official statement or data."),
              ("CONFIRMED", "Confirmed by 2+ major outlets."),
              ("REPORTED", "Reported by a major outlet, not yet confirmed."),
              ("CLAIM", "One side's claim, not verified.")]
    y = 942
    for level, desc in legend:
        badge(d, 24, y, level)
        d.text((120, y + 1), desc, font=F(SANS, 10), fill=INK)
        y += 17

    img.save(out, "PNG")
    import hashlib
    data = open(out, "rb").read()
    print(out, len(data), "bytes, sha256", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
