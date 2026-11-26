#!/usr/bin/env python3
"""Build the 26 Nov 2026 world-news front page (1024x1024 PNG, <=1 MiB).

All text is composed with PIL (Liberation Sans) so nothing can come out
garbled; the only AI-generated asset is the lead photograph (container port
at dusk, for the US tariff story), which carries no text.
Run: python3 build_frontpage.py
Writes entry.png in this directory.
"""
from PIL import Image, ImageDraw, ImageFont
import os

W, H = 1024, 1024
PAPER = (250, 247, 240)
INK = (17, 17, 17)
RED = (163, 18, 30)
GREY = (74, 70, 64)
NAVY = (31, 58, 95)
TEAL = (14, 110, 110)
GREEN = (46, 110, 58)
AMBER = (176, 106, 0)
SLATE = (90, 86, 78)

F_BOLD = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
F_REG = '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, f, max_w):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=f) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, f, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=f, fill=fill)
        y += leading
    return y


img = Image.new('RGB', (W, H), PAPER)
d = ImageDraw.Draw(img)
MX = 36
x0, x1 = MX, W - MX

# ---- Masthead ----
y = 14
f_mast = font(F_BOLD, 60)
t = 'THE WORLD TODAY'
d.text(((W - d.textlength(t, font=f_mast)) / 2, y), t, font=f_mast, fill=INK)
y += 74
d.line([(x0, y), (x1, y)], fill=INK, width=4)
y += 8
# Date band: solid red, white bold — the date must be unmissable.
d.rectangle([(x0, y), (x1, y + 44)], fill=RED)
f_date = font(F_BOLD, 25)
t = 'THURSDAY, 26 NOVEMBER 2026'
d.text(((W - d.textlength(t, font=f_date)) / 2, y + 8), t, font=f_date, fill=(255, 255, 255))
y += 44 + 12

# ---- Lead story: photo left, text right ----
lead = Image.open('lead-photo.webp').convert('RGB')
lw, lh = 560, 300
# Centre-crop the photo to the lead box aspect.
iw, ih = lead.size
scale = max(lw / iw, lh / ih)
nw, nh = int(iw * scale + 0.5), int(ih * scale + 0.5)
lead = lead.resize((nw, nh), Image.LANCZOS)
cx, cy = (nw - lw) // 2, (nh - lh) // 2
lead = lead.crop((cx, cy, cx + lw, cy + lh))
img.paste(lead, (x0, y))
tx = x0 + lw + 22
tw = x1 - tx
f_kick = font(F_BOLD, 17)
d.text((tx, y + 2), 'WASHINGTON', font=f_kick, fill=RED)
f_h1 = font(F_BOLD, 33)
lines = wrap(d, 'US UNVEILS NEW TARIFFS ON 14 PARTNERS', f_h1, tw)
yy = draw_lines(d, lines, tx, y + 32, f_h1, INK, 40)
f_deck = font(F_REG, 18)
lines = wrap(d, 'China faces 20%, rising to 40% if the trade truce lapses on Jan 10. '
                'India 17\u201325%, Brazil aircraft 10%; a public hearing is set for Jan 25.',
             f_deck, tw)
draw_lines(d, lines, tx, yy + 10, f_deck, GREY, 24)
y += lh + 12
d.line([(x0, y), (x1, y)], fill=INK, width=2)
y += 14

# ---- Grid: 3 columns x 2 rows ----
col_w = (x1 - x0 - 2 * 20) // 3
row_h = 234
f_h3 = font(F_BOLD, 21)
f_d3 = font(F_REG, 16)
f_k3 = font(F_BOLD, 15)

panels = [
    # (bar colour, kicker, headline, deck)
    (RED, 'CAIRO',
     'TANKER BLAST KILLS 31 ON CAIRO RING ROAD',
     'Fuel tanker overturns and explodes, engulfing 27 vehicles; a speeding '
     'driver is detained.'),
    (NAVY, 'KYIV',
     'MISSILES HIT KYIV MALL; 7 WOUNDED',
     'Ballistic missiles strike a shopping centre; 113 drones fly overnight, '
     '87 shot down.'),
    (AMBER, 'BANGKOK',
     'BLAST ROCKS BANGKOK OIL DEPOT; 9 HURT',
     "Fire at Bangchak's Phra Khanong refinery forces evacuations; under "
     'control in 30 minutes.'),
    (TEAL, 'LONDON',
     'UK NET MIGRATION FALLS TO 77,000',
     'Lowest since 1997 outside Covid, down from 204,000 and 92% below the '
     '2023 peak.'),
    (GREEN, 'NEW YORK',
     "MACY'S PARADE POSTPONED BY STORM",
     'First weather postponement in 100 years; the 100th parade moves to '
     'Saturday.'),
    (SLATE, 'IN BRIEF', None, None),
]

brief = [
    "Kim Jong Un calls for more nuclear weapons after snubbing Trump's offer to meet.",
    'Gaza: Israeli strike kills a Hamas security official and his family.',
    'Hormuz: Iran claims a supertanker was hit by a mine off Khasab; the claim is unverified.',
    "Bangladesh arrests ex-PM Hasina's ex-aide ahead of her planned return.",
]

for i, (bar, kick, head, deck) in enumerate(panels):
    cx = x0 + (i % 3) * (col_w + 20)
    cy = y + (i // 3) * (row_h + 12)
    d.rectangle([(cx, cy), (cx + col_w, cy + 5)], fill=bar)
    d.text((cx, cy + 13), kick, font=f_k3, fill=RED)
    if head is None:
        by = cy + 42
        f_bf = font(F_REG, 15)
        for item in brief:
            lines = wrap(d, '\u2022  ' + item, f_bf, col_w)
            by = draw_lines(d, lines, cx, by, f_bf, GREY, 19)
            by += 4
    else:
        lines = wrap(d, head, f_h3, col_w)
        yy = draw_lines(d, lines, cx, cy + 42, f_h3, INK, 26)
        lines = wrap(d, deck, f_d3, col_w)
        draw_lines(d, lines, cx, yy + 6, f_d3, GREY, 21)

y = y + 2 * row_h + 12
d.line([(x0, y), (x1, y)], fill=INK, width=2)
y += 8
f_ft = font(F_REG, 15)
t = 'THE WORLD TODAY  \u00b7  26 NOVEMBER 2026'
d.text(((W - d.textlength(t, font=f_ft)) / 2, y), t, font=f_ft, fill=GREY)
print('final content bottom y =', y + 20, 'of', H)

img.save('entry.png', optimize=True)
print('entry.png bytes:', os.path.getsize('entry.png'))
print('size:', img.size)
