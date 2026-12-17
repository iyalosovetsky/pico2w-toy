"""ЗОРЯНИЙ ТОРГОВЕЦЬ: the commander's insignia (one for each combat rank), the medals with their ribbons and
the small pictograms of the status screen and the target panel - all drawn with lines and polygons, in the
modern look (metal, enamel, ribbon colours) or the classic one (green lines)."""
import math

import stargfx as gfx

GOLD, SILVER, BRONZE = (236, 196, 92), (200, 208, 222), (206, 132, 72)
NAVY, RED, VIOLET = (22, 32, 66), (96, 22, 24), (44, 18, 64)

# key, name, what it is given for, the metal, the ribbon's stripes, how far (have, goal) - see Game.medals
MEDALS = [
    ("blood", "Перша кров", "перше знищення в бою", BRONZE, [(150, 20, 24), (230, 230, 230), (150, 20, 24)]),
    ("hunter", "Мисливець", "1000 Кр нагород за голови", SILVER, [(40, 40, 40), (230, 180, 40), (40, 40, 40)]),
    ("travel", "Мандрівник", "20 відвіданих систем", BRONZE, [(40, 90, 170), (240, 220, 120), (40, 90, 170)]),
    ("trade", "Купець", "продано товару на 5000 Кр", SILVER, [(30, 120, 60), (240, 200, 60), (30, 120, 60)]),
    ("rescue", "Рятівник", "5 підібраних капсул", SILVER, [(230, 120, 30), (240, 240, 240), (230, 120, 30)]),
    ("xeno", "Ксенобій", "знищена матка чужинців", GOLD, [(30, 110, 60), (140, 255, 160), (30, 110, 60)]),
    ("groza", "Гроза", "місію «Гроза» виконано", GOLD, [(40, 30, 60), (255, 120, 220), (40, 30, 60)]),
    ("docs", "Кур'єр", "місію «Документи» виконано", GOLD, [(30, 50, 110), (220, 220, 230), (30, 50, 110)]),
    ("galaxy", "Галактика", "стрибок в іншу галактику", GOLD, [(20, 20, 50), (120, 90, 220), (200, 200, 255)]),
    ("elite", "Еліта", "ранг ЕЛІТА", GOLD, [(240, 200, 60), (20, 20, 20), (240, 200, 60)]),
]
EMBLEM = {"blood": "drop", "hunter": "crosshair", "travel": "planet", "trade": "scales", "rescue": "buoy",
          "xeno": "hex", "groza": "bolt", "docs": "envelope", "galaxy": "spiral", "elite": "star"}


def shade(c, k):
    return gfx.shade(c, k)


def star_pts(cx, cy, r, n=5, inner=0.42, a0=-math.pi / 2):
    pts = []
    for i in range(n * 2):
        rr = r if i % 2 == 0 else r * inner
        a = a0 + i * math.pi / n
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def thick(surf, col, pts, w):
    gfx.lines(surf, col, False, pts, max(1, int(w)))


# ---------------------------------------------------------------- the pictograms

def icon(surf, kind, cx, cy, s, col, bg=(0, 0, 0)):
    """A pictogram s pixels across (about), centred: planet coin fuel flag medal galaxy shield crosshair laser
    rocket box hull scan drop scales buoy hex bolt envelope spiral star skull pilot."""
    r = s / 2.0
    w = max(1, int(round(s / 9)))
    if kind == "planet":
        gfx.circle(surf, col, (cx, cy), r * 0.62, w)
        gfx.ellipse(surf, col, (cx - r, cy - r * 0.3, 2 * r, r * 0.6), w)
        gfx.circle(surf, bg, (cx, cy), max(1, r * 0.62 - w))
        gfx.arc(surf, col, (cx - r, cy - r * 0.3, 2 * r, r * 0.6), math.pi, 2 * math.pi, w)
    elif kind == "coin":
        gfx.circle(surf, col, (cx, cy), r * 0.9, w)
        gfx.circle(surf, col, (cx, cy), r * 0.55, w)
        gfx.line(surf, col, (cx, cy - r * 0.35), (cx, cy + r * 0.35), w)
    elif kind in ("fuel", "drop"):
        k = r * 0.95
        gfx.circle(surf, col, (cx, cy + k * 0.3), k * 0.6, 0 if kind == "drop" else w)
        pts = [(cx - k * 0.55, cy + k * 0.15), (cx, cy - k), (cx + k * 0.55, cy + k * 0.15)]
        if kind == "drop":
            gfx.poly(surf, col, pts)
        else:
            thick(surf, col, pts, w)
    elif kind == "flag":
        gfx.line(surf, col, (cx - r * 0.6, cy - r), (cx - r * 0.6, cy + r), w)
        gfx.poly(surf, col, [(cx - r * 0.6, cy - r), (cx + r * 0.8, cy - r * 0.55), (cx - r * 0.6, cy - r * 0.1)])
    elif kind == "medal":
        gfx.poly(surf, col, [(cx - r * 0.6, cy - r), (cx - r * 0.1, cy - r), (cx + r * 0.1, cy),
                             (cx - r * 0.25, cy)])
        gfx.poly(surf, col, [(cx + r * 0.6, cy - r), (cx + r * 0.1, cy - r), (cx - r * 0.1, cy), (cx + r * 0.25, cy)])
        gfx.circle(surf, col, (cx, cy + r * 0.4), r * 0.55)
        gfx.circle(surf, bg, (cx, cy + r * 0.4), r * 0.28)
    elif kind in ("galaxy", "spiral"):
        for a0 in (0.0, math.pi):
            pts = []
            for i in range(14):
                t = i / 13.0
                a = a0 + t * 3.6
                pts.append((cx + math.cos(a) * r * t, cy + math.sin(a) * r * t * 0.8))
            thick(surf, col, pts, w)
    elif kind == "shield":
        pts = [(cx - r * 0.8, cy - r * 0.9), (cx + r * 0.8, cy - r * 0.9), (cx + r * 0.8, cy + r * 0.1),
               (cx, cy + r), (cx - r * 0.8, cy + r * 0.1)]
        gfx.poly(surf, col, pts, w)
        gfx.line(surf, col, (cx, cy - r * 0.5), (cx, cy + r * 0.5), w)
    elif kind == "crosshair":
        gfx.circle(surf, col, (cx, cy), r * 0.65, w)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            gfx.line(surf, col, (cx + dx * r * 0.3, cy + dy * r * 0.3), (cx + dx * r, cy + dy * r), w)
    elif kind == "laser":
        gfx.line(surf, col, (cx - r, cy + r * 0.6), (cx + r * 0.6, cy - r * 0.6), w + 1)
        gfx.circle(surf, col, (cx + r * 0.6, cy - r * 0.6), r * 0.3)
    elif kind == "rocket":
        gfx.poly(surf, col, [(cx, cy - r), (cx + r * 0.3, cy - r * 0.4), (cx + r * 0.3, cy + r * 0.5),
                             (cx + r * 0.6, cy + r), (cx - r * 0.6, cy + r), (cx - r * 0.3, cy + r * 0.5),
                             (cx - r * 0.3, cy - r * 0.4)])
    elif kind == "box":
        gfx.rect(surf, col, (cx - r * 0.8, cy - r * 0.6, r * 1.6, r * 1.4), w)
        gfx.line(surf, col, (cx - r * 0.8, cy - r * 0.15), (cx + r * 0.8, cy - r * 0.15), w)
        gfx.line(surf, col, (cx, cy - r * 0.6), (cx, cy + r * 0.8), w)
    elif kind == "scan":
        for k in (0.35, 0.7, 1.0):
            gfx.arc(surf, col, (cx - r * k, cy - r * k, 2 * r * k, 2 * r * k), math.pi * 0.25, math.pi * 0.75, w)
        gfx.circle(surf, col, (cx, cy), max(1, r * 0.15))
    elif kind == "scales":
        gfx.line(surf, col, (cx, cy - r), (cx, cy + r * 0.8), w)
        gfx.line(surf, col, (cx - r * 0.8, cy - r * 0.6), (cx + r * 0.8, cy - r * 0.6), w)
        gfx.line(surf, col, (cx - r * 0.5, cy + r * 0.8), (cx + r * 0.5, cy + r * 0.8), w)
        for sx in (-1, 1):
            x = cx + sx * r * 0.7
            thick(surf, col, [(x - r * 0.3, cy), (x, cy - r * 0.6), (x + r * 0.3, cy)], w)
            gfx.line(surf, col, (x - r * 0.3, cy), (x + r * 0.3, cy), w)
    elif kind == "buoy":
        gfx.circle(surf, col, (cx, cy), r * 0.9, max(2, int(r * 0.35)))
        for a in (0.25, 0.75, 1.25, 1.75):
            x, y = math.cos(a * math.pi), math.sin(a * math.pi)
            gfx.line(surf, bg, (cx + x * r * 0.55, cy + y * r * 0.55), (cx + x * r * 0.95, cy + y * r * 0.95), w + 1)
    elif kind == "hex":
        pts = [(cx + r * 0.9 * math.cos(a * math.pi / 3), cy + r * 0.9 * math.sin(a * math.pi / 3)) for a in range(6)]
        gfx.poly(surf, col, pts, w)
        pts = [(cx + r * 0.4 * math.cos(a * math.pi / 3), cy + r * 0.4 * math.sin(a * math.pi / 3)) for a in range(6)]
        gfx.poly(surf, col, pts)
    elif kind == "bolt":
        gfx.poly(surf, col, [(cx + r * 0.3, cy - r), (cx - r * 0.55, cy + r * 0.1), (cx - r * 0.05, cy + r * 0.1),
                             (cx - r * 0.3, cy + r), (cx + r * 0.55, cy - r * 0.15), (cx + r * 0.05, cy - r * 0.15)])
    elif kind == "envelope":
        gfx.rect(surf, col, (cx - r * 0.9, cy - r * 0.6, r * 1.8, r * 1.2), w)
        thick(surf, col, [(cx - r * 0.9, cy - r * 0.6), (cx, cy + r * 0.1), (cx + r * 0.9, cy - r * 0.6)], w)
    elif kind == "star":
        gfx.poly(surf, col, star_pts(cx, cy, r))
    elif kind == "skull":
        gfx.circle(surf, col, (cx, cy - r * 0.2), r * 0.7)
        gfx.rect(surf, col, (cx - r * 0.4, cy + r * 0.2, r * 0.8, r * 0.6))
        for sx in (-1, 1):
            gfx.circle(surf, bg, (cx + sx * r * 0.3, cy - r * 0.2), max(1, r * 0.2))
    elif kind == "pilot":
        gfx.circle(surf, col, (cx, cy - r * 0.45), r * 0.45, w)
        gfx.arc(surf, col, (cx - r * 0.85, cy + r * 0.05, r * 1.7, r * 1.6), 0, math.pi, w)
    elif kind == "hull":
        gfx.poly(surf, col, [(cx, cy - r), (cx + r * 0.9, cy + r * 0.6), (cx, cy + r * 0.25),
                             (cx - r * 0.9, cy + r * 0.6)], w)


# ---------------------------------------------------------------- the insignia

def insignia(surf, rank, cx, cy, s, wire=False):
    """The badge of a combat rank (0 harmless .. 8 elite), about 2 s across: a shield with chevrons, stars
    over them from the fourth rank, a laurel wreath from the seventh, wings for the elite."""
    ink = gfx.WIRE if wire else None
    field = NAVY if rank < 6 else RED if rank < 8 else VIOLET
    rim = SILVER if rank < 3 else GOLD
    metal = SILVER if rank < 3 else GOLD
    if rank >= 6:                                    # the wreath: leaves along two arcs
        lc = ink or (110, 170, 90)
        for sx in (-1, 1):
            for i in range(7):
                a = math.pi * (0.62 + 0.11 * i)
                x, y = cx + sx * math.cos(a) * -s * 1.08, cy + math.sin(a) * s * 0.95
                gfx.ellipse(surf, lc, (x - s * 0.1, y - s * 0.055, s * 0.2, s * 0.11), 0 if not wire else 1)
    if rank >= 8:                                    # the wings
        wc = ink or (235, 235, 245)
        for sx in (-1, 1):
            for i in range(5):
                y = cy - s * 0.55 + i * s * 0.16
                L = s * (1.0 - i * 0.14)
                thick(surf, wc, [(cx + sx * s * 0.6, y + s * 0.1), (cx + sx * (s * 0.6 + L), y - s * 0.12)],
                      max(1, s / 14))
    pts = [(cx - s * 0.72, cy - s * 0.85), (cx + s * 0.72, cy - s * 0.85), (cx + s * 0.72, cy + s * 0.12),
           (cx, cy + s * 0.92), (cx - s * 0.72, cy + s * 0.12)]
    if wire:
        gfx.poly(surf, gfx.WIRE, pts, 2)
    else:
        gfx.poly(surf, field, pts)
        gfx.poly(surf, rim, pts, max(2, int(s / 12)))
        inner = [(cx + (x - cx) * 0.84, cy + (y - cy) * 0.84) for x, y in pts]
        gfx.poly(surf, shade(rim, 0.6), inner, 1)
    chev = rank + 1 if rank < 3 else 2 if rank < 6 else 0
    stars = 0 if rank < 3 else rank - 2 if rank < 6 else rank - 4 if rank < 8 else 1
    col = ink or metal
    bottom = cy + s * 0.5
    for i in range(chev):                            # chevrons, the lowest first
        y = bottom - i * s * 0.26
        thick(surf, col, [(cx - s * 0.45, y - s * 0.22), (cx, y), (cx + s * 0.45, y - s * 0.22)], max(2, s / 9))
    if stars:
        top = cy - s * 0.42 if chev else cy - s * 0.08
        r = s * (0.2 if stars > 1 else 0.3) * (1.6 if rank >= 8 else 1.0)
        for i in range(stars):
            x = cx + (i - (stars - 1) / 2.0) * r * 2.2
            gfx.poly(surf, col, star_pts(x, top + (r * 0.3 if stars == 3 and i == 1 else 0), r))


# ---------------------------------------------------------------- the medals

def ribbon(surf, stripes, x, y, w, h, wire=False, earned=True):
    """A ribbon (or a bar of the ribbon on the chest): its colours side by side."""
    if wire:
        gfx.rect(surf, gfx.WIRE if earned else gfx.WIRE_DIM, (x, y, w, h), 1)
        if earned:
            gfx.line(surf, gfx.WIRE, (x + w / 2, y), (x + w / 2, y + h - 1), 1)
        return
    if not earned:
        gfx.rect(surf, (48, 52, 62), (x, y, w, h))
        return
    n = len(stripes)
    widths = [w * (0.3 if i != n // 2 else 0.4) for i in range(n)] if n == 3 else [w / n] * n
    xx = x
    for c, ww in zip(stripes, widths):
        gfx.rect(surf, c, (int(xx), y, int(math.ceil(ww)), h))
        xx += ww
    gfx.rect(surf, shade(stripes[0], 0.5), (x, y, w, h), 1)


def medal(surf, key, cx, cy, r, earned, wire=False):
    """A medal on its ribbon: the disc (r) at cy, the ribbon above it."""
    m = next(x for x in MEDALS if x[0] == key)
    metal, stripes = m[3], m[4]
    ribbon(surf, stripes, int(cx - r * 0.7), int(cy - r * 2.1), int(r * 1.4), int(r * 0.9), wire, earned)
    if wire:
        c = gfx.WIRE if earned else gfx.WIRE_DIM
        thick(surf, c, [(cx - r * 0.7, cy - r * 1.2), (cx, cy - r * 0.9), (cx + r * 0.7, cy - r * 1.2)], 1)
        gfx.circle(surf, c, (cx, cy), r, 1)
        icon(surf, EMBLEM[key], cx, cy, r * 1.1, c)
        return
    tail = stripes[1] if earned else (48, 52, 62)
    gfx.poly(surf, shade(tail, 0.8), [(cx - r * 0.7, cy - r * 1.2), (cx + r * 0.7, cy - r * 1.2), (cx, cy - r * 0.6)])
    if earned:
        gfx.circle(surf, shade(metal, 0.55), (cx, cy), r)
        gfx.circle(surf, metal, (cx, cy), r * 0.88)
        gfx.circle(surf, shade(metal, 1.18), (cx - r * 0.18, cy - r * 0.18), r * 0.55)
        gfx.circle(surf, metal, (cx, cy), r * 0.6)
        gfx.circle(surf, shade(metal, 0.7), (cx, cy), r * 0.74, 1)
        icon(surf, EMBLEM[key], cx, cy, r * 1.0, shade(metal, 0.38), metal)
    else:
        gfx.circle(surf, (34, 38, 48), (cx, cy), r)
        gfx.circle(surf, (70, 76, 92), (cx, cy), r, 1)
        icon(surf, EMBLEM[key], cx, cy, r * 1.0, (70, 76, 92), (34, 38, 48))
