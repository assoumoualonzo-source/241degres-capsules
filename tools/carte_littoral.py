"""Carte du Gabon (calques 4K map0..map3 pour une scène `map`) : python3 tools/carte_littoral.py <dossier>/shots
Adapter les marqueurs (marker), les titres et la légende au sujet."""
import json, sys, math
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1] / 'pipeline'))
import make as M
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import shape, Point
from shapely.ops import unary_union
OUT = sys.argv[1]
S = 2  # 4K
W, H = 1080 * S, 1920 * S
from pathlib import Path
gj = json.load(open(Path(__file__).resolve().parents[1] / 'assets/geo/gabon-provinces.geojson'))  # geoBoundaries, CC BY 4.0
provs = [(f['properties']['shapeName'].strip(), shape(f['geometry'])) for f in gj['features']]
country = unary_union([p for _, p in provs]).buffer(0)
minx, miny, maxx, maxy = country.bounds
# zone carte (coordonnées 1080) : y 590 -> 1340
top, bot = 610, 1320
sc = (bot - top) / (maxy - miny)
mapw = (maxx - minx) * sc
x0 = 1080 - 70 - mapw   # carte calée à droite, l'océan à gauche pour les étiquettes
def P(lon, lat):
    return ((x0 + (lon - minx) * sc) * S, (top + (maxy - lat) * sc) * S)
SEA1, SEA2 = (196, 226, 243), (222, 239, 248)
LAND, EST, BORDER = (250, 246, 234), (255, 236, 196), (150, 140, 120)
RED, ORANGE, DARK = (226, 35, 26), (245, 140, 0), (20, 30, 45)

def base():
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(SEA1[i] * (1 - t) + SEA2[i] * t) for i in range(3)))
    # ombre portée
    sh = Image.new('L', (W, H), 0); sd = ImageDraw.Draw(sh)
    for _, g in provs:
        for poly in getattr(g, 'geoms', [g]):
            sd.polygon([(x + 10 * S, y + 14 * S) for x, y in (P(*c) for c in poly.exterior.coords)], fill=90)
    sh = sh.filter(ImageFilter.GaussianBlur(14 * S))
    im.paste(Image.new('RGB', (W, H), (90, 120, 140)), (0, 0), sh)
    d = ImageDraw.Draw(im)
    for name, g in provs:
        for poly in getattr(g, 'geoms', [g]):
            d.polygon([P(*c) for c in poly.exterior.coords], fill=EST if name == 'Estuaire' else LAND, outline=BORDER)
    for poly in getattr(country, 'geoms', [country]):
        d.line([P(*c) for c in poly.exterior.coords], fill=(90, 80, 60), width=3 * S, joint='curve')
    return im

def text(im, s, x, y, fnt, fill=DARK, anchor='la', stroke=0, sfill=(255, 255, 255)):
    d = ImageDraw.Draw(im)
    d.text((x * S, y * S), s, font=fnt, fill=fill, anchor=anchor, stroke_width=stroke * S, stroke_fill=sfill)

F = lambda size, w='Bold': M.MONT(size * S, w)
A = lambda size: M.ANTON(size * S)

def coast_points():
    pts = []
    ext = max(getattr(country, 'geoms', [country]), key=lambda p: p.area).exterior.coords
    for lon, lat in ext:
        if not country.buffer(0.02).contains(Point(lon - 0.12, lat)) and lon < 11.0 and lat < 1.05 and lat > -3.95:
            pts.append((lon, lat))
        else:
            pts.append(None)
    return pts

def dashed(im, pts):
    d = ImageDraw.Draw(im)
    seg = []
    runs = []
    for p in pts:
        if p is None:
            if len(seg) > 1: runs.append(seg)
            seg = []
        else:
            seg.append(P(p[0] - 0.07, p[1]))
    if len(seg) > 1: runs.append(seg)
    on, acc = True, 0
    for r in runs:
        for a, b in zip(r, r[1:]):
            L = math.dist(a, b); n = max(1, int(L / (6 * S)))
            for k in range(n):
                p1 = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
                p2 = (a[0] + (b[0] - a[0]) * (k + 1) / n, a[1] + (b[1] - a[1]) * (k + 1) / n)
                acc += 1
                if (acc // 3) % 2 == 0:
                    d.line([p1, p2], fill=ORANGE, width=9 * S)

def marker(im, lon, lat, label, sub, bx, by):
    d = ImageDraw.Draw(im)
    x, y = P(lon, lat)
    f1, f2 = F(32, 'Black'), F(24, 'SemiBold')
    w = max(d.textlength(label, font=f1), d.textlength(sub, font=f2)) / S + 36
    hgt = 84
    ax, ay = (bx + w) * S, (by + hgt / 2) * S
    d.line([(ax, ay), (x, y)], fill=RED, width=4 * S)
    d.rounded_rectangle((bx * S, by * S, (bx + w) * S, (by + hgt) * S), radius=16 * S, fill=(255, 255, 255), outline=RED, width=4 * S)
    text(im, label, bx + 18, by + 9, f1, RED)
    text(im, sub, bx + 18, by + 50, f2, DARK)
    for r, c in ((26, (255, 255, 255)), (19, RED)):
        d.ellipse((x - r * S, y - r * S, x + r * S, y + r * S), fill=c)

def legend(im, n):
    d = ImageDraw.Draw(im)
    y = 1530
    d.rounded_rectangle((50 * S, y * S, 1030 * S, (y + 310) * S), radius=26 * S, fill=(255, 255, 255))
    d.ellipse((90 * S, (y + 40) * S, 126 * S, (y + 76) * S), fill=RED)
    text(im, 'Déjà démantelé', 150, y + 34, F(36, 'Black'))
    text(im, 'Opérations du 15 au 27 novembre 2026', 150, y + 78, F(27, 'SemiBold'), (70, 80, 95))
    if n >= 3:
        for k in range(3):
            d.line(((84 + k * 16) * S, (y + 178) * S, (94 + k * 16) * S, (y + 178) * S), fill=ORANGE, width=10 * S)
        text(im, 'Reste du littoral : extension annoncée', 150, y + 150, F(36, 'Black'))
        text(im, 'Lieux pas encore précisés par les autorités', 150, y + 194, F(27, 'SemiBold'), (70, 80, 95))
    text(im, 'Sources : Gabonreview, Gabonactu, Gabon Media Time', 540, y + 262, F(22, 'SemiBold'), (110, 120, 130), anchor='ma')

def build(n):
    im = base()
    text(im, 'CAMPS DE PÊCHE', 70, 425, A(78), DARK)
    text(im, 'démantelés depuis le 15 novembre', 70, 515, F(34, 'Bold'), (60, 70, 85))
    lon_c, lat_c = country.centroid.x, country.centroid.y
    gx, gy = P(lon_c + 0.4, lat_c - 0.2)
    text(im, 'GABON', gx / S, gy / S, A(64), (200, 185, 150), anchor='mm')
    text(im, 'OCÉAN', 150, 1150, F(30, 'Bold'), (110, 150, 175), anchor='mm')
    text(im, 'ATLANTIQUE', 150, 1188, F(30, 'Bold'), (110, 150, 175), anchor='mm')
    if n >= 3:
        dashed(im, coast_points())
    if n >= 1:
        marker(im, 9.454, 0.392, 'LIBREVILLE', 'Kinguélé, Soduco · 15-19 nov.', 30, 905)
    if n >= 2:
        marker(im, 9.583, 1.000, 'COCOBEACH', 'Camp Lémé · 27 nov.', 30, 640)
    legend(im, n)
    return im

for n in range(4):
    build(n).save(f'{OUT}/map{n}.jpg', quality=93)
