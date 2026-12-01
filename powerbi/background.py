"""Draw the page background (sidebar, KPI frames, tile titles) for the Power BI dashboard.
Visuals sit on top with transparent backgrounds. Run: python powerbi/background.py
Layout in 1280x720 canvas units, drawn at 2x. Use the @2x file in an Image visual (Fit).
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2
BG, SIDE, CARD, LINE = "#F6F4EF", "#10302F", "#FFFFFF", "#E7E2D6"
TEXT, MUTED, TEAL, ORANGE = "#14211F", "#6B7570", "#0F766E", "#EA580C"
FONT, BOLD, EMOJI = "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/seguiemj.ttf"
f = lambda path, size: ImageFont.truetype(path, size * S)

KPI_X = [216, 428, 640, 852, 1064]            # 5 cards, 200 wide, y 80-168; value at (x+60, 110, 132, 48)
KPIS = [("💵", "#0F766E", "Expected loss a year (index)"), ("🧪", "#0284C7", "Share that can be tested"),
        ("🎯", "#DC2626", "Hazards clearing the 0.5 bar"), ("🏆", "#CA8A04", "Best hazard score (tornado)"),
        ("📚", "#EA580C", "Flood records agree")]
TILES = {"A": (216, 180, 340, 524), "C": (568, 180, 360, 524),
         "B": (940, 180, 324, 256), "D": (940, 448, 324, 256)}
TITLES = {"A": "Ranking score by hazard · bar set in advance: 0.5",
          "C": "Index minus the past decade · above 0 = index wins",
          "B": "How much of the index can be tested",
          "D": "Flood, scored on two record-keepers"}


def box(d, x, y, w, h, fill=CARD, r=12, outline=LINE):
    d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], r * S, fill=fill, outline=outline, width=S)


def tint(color, k=0.15):
    c = Image.new("RGB", (1, 1), color).getpixel((0, 0))
    return "#%02x%02x%02x" % tuple(int(a * k + 255 * (1 - k)) for a in c)


im = Image.new("RGB", (1280 * S, 720 * S), BG)
glow = Image.new("RGB", im.size, BG)
ImageDraw.Draw(glow).ellipse([860 * S, -300 * S, 1460 * S, 220 * S], fill="#FBE3D3")
im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(120 * S)), 0.9)
d = ImageDraw.Draw(im)

# Sidebar: brand, nav, finding card, footer.
d.rectangle([0, 0, 196 * S, 720 * S], fill=SIDE)
box(d, 20, 22, 36, 36, fill=ORANGE, r=10, outline=None)
d.text((38 * S, 40 * S), "🌀", font=f(EMOJI, 17), embedded_color=True, anchor="mm")
d.text((66 * S, 24 * S), "Actuary", font=f(BOLD, 17), fill="#FFFFFF")
d.text((66 * S, 45 * S), "Disaster risk index check", font=f(FONT, 10), fill="#9FC2BE")
d.text((20 * S, 96 * S), "DASHBOARD", font=f(BOLD, 9), fill="#9FC2BE")
box(d, 12, 116, 172, 36, fill="#1C4746", r=10, outline=None)
d.rectangle([12 * S, 124 * S, 15 * S, 144 * S], fill=ORANGE)
d.text((36 * S, 134 * S), "📉", font=f(EMOJI, 13), embedded_color=True, anchor="mm")
d.text((54 * S, 134 * S), "Index vs Real Losses", font=f(BOLD, 12), fill="#FFFFFF", anchor="lm")
box(d, 12, 444, 172, 260, fill="#173E3D", r=12, outline="#2A5856")
d.text((24 * S, 458 * S), "THE FINDING", font=f(BOLD, 9), fill="#FDBA74")
d.text((24 * S, 476 * S), "FEMA's index tells every US\ncounty how much disaster\ndamage to expect. Checked\non 2020-26 losses: 29% of it\ncannot be tested at all, no\nhazard clears the 0.5 bar,\nand it sizes losses better\nthan it locates them.",
       font=f(FONT, 10), fill="#FFFFFF", spacing=4 * S)
d.text((24 * S, 628 * S), "Score = rank correlation\nIndex: NRI, March 2023\nLosses: NOAA + NFIP, 2020-26\nBuilt by Muhammad Haris",
       font=f(FONT, 9), fill="#9FC2BE", spacing=3 * S)

# Header.
d.text((216 * S, 16 * S), "Does FEMA's Risk Index Predict Disaster Losses?", font=f(BOLD, 20), fill=TEXT)
d.text((216 * S, 44 * S), "The March 2023 National Risk Index against 439,152 storm records and 972,470 flood claims, 2020-2026",
       font=f(FONT, 11), fill=MUTED)

for x, (icon, color, label) in zip(KPI_X, KPIS):
    box(d, x, 80, 200, 88)
    box(d, x + 12, 104, 38, 38, fill=tint(color), r=10, outline=color)
    d.rounded_rectangle([(x + 12) * S, 162 * S, (x + 188) * S, 164 * S], S, fill=color)
    d.text(((x + 31) * S, 123 * S), icon, font=f(EMOJI, 17), embedded_color=True, anchor="mm")
    d.text(((x + 60) * S, 92 * S), label, font=f(FONT, 10), fill=MUTED)

for key, (x, y, w, h) in TILES.items():
    box(d, x, y, w, h)
    d.text(((x + 16) * S, (y + 12) * S), TITLES[key], font=f(BOLD, 12), fill=TEXT)

im.save("powerbi/bg_actuary@2x.png", dpi=(192, 192))
im.resize((1280, 720), Image.LANCZOS).save("powerbi/bg_actuary.png", dpi=(96, 96))
print("ok")
