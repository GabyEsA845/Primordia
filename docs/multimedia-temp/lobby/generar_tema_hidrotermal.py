"""Tema «Hydro» del lobby: poro de una fuente hidrotermal alcalina (dirección A, 2026-11-30).

Mismas piezas y nombres que los temas de los pisos (ver environment/README.md y floor3-environment/README.md), para que el
lobby se monte como una sala más del juego: suelo de agua turquesa con granos y costras, pared de carbonato en panal
(tapa oscura vista desde arriba y cara clara con estratos y poros que brillan) y la charca hidrotermal como pieza aparte.

Escribe Hydro/tiles/*.png, Hydro/Tileset_Hydro.png, Hydro/Doorway_Top.png, Hydro/props/*.png, la vista de piezas y una
escena de prueba (sala rectangular con irregularidades, con la célula del jugador a escala real).
Regenerar: "$LOCALAPPDATA/Programs/Python/Python312/python.exe" generar_tema_hidrotermal.py
"""
import math
import os
import random

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'Hydro')
T = 16


def C(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


OUTL = C('#181425')
VOID = C('#100c16')
FLOOR = [C('#133638'), C('#174240'), C('#1b4c49'), C('#215853'), C('#2b6a60')]
GLINT = [C('#3f8f7c'), C('#69c2a2')]
GRAIN = [C('#5a5a48'), C('#8a826a'), C('#c2b48e')]
CAP = [C('#1e171e'), C('#2c2228'), C('#3b2e30'), C('#4c3c3a'), C('#5f4c44')]
FACE = [C('#3e3036'), C('#5e4a44'), C('#806650'), C('#a4855f'), C('#c6a87c'), C('#e2cda0')]
LIP_LIGHT = C('#efe0bc')
STRIPE = [OUTL, C('#e6d2a4'), C('#a8875f')]          # desde el suelo hacia dentro: oscuro, claro, medio
GLOW = [C('#2f9e8c'), C('#5ed8c0'), C('#b4fff0')]
MAT = [C('#2f5a3a'), C('#4e8a4e'), C('#86bf62')]       # tapete de bacterias
BUBBLE = C('#c8ecff')


def blank(w=T, h=T, color=(0, 0, 0, 0)):
    return np.array(Image.new('RGBA', (w, h), color))


def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(img.astype(np.uint8), 'RGBA').save(path)


def put(img, x, y, c):
    if 0 <= y < img.shape[0] and 0 <= x < img.shape[1]:
        img[y, x] = c


def pnoise(seed, w=T, h=T, terms=4, base=1):
    """Ruido que da la vuelta (encaja en mosaico): suma de senos con frecuencias enteras."""
    r = random.Random(seed)
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    out = np.zeros((h, w), np.float32)
    for i in range(terms):
        kx, ky = r.randint(-2, 2) * base, r.randint(-2, 2) * base
        if kx == 0 and ky == 0:
            kx = base
        out += math.pow(0.7, i) * np.sin(2 * math.pi * (kx * xs / w + ky * ys / h) + r.uniform(0, 6.28))
    return (out - out.min()) / max(1e-6, out.max() - out.min())


# ---------- Suelo ----------

def floor_base(seed=1):
    n = pnoise(seed, terms=5)
    img = blank()
    for y in range(T):
        for x in range(T):
            v = n[y, x]
            img[y, x] = FLOOR[2] if v > 0.36 else FLOOR[1]
            if v > 0.82:
                img[y, x] = FLOOR[3]
    return img


def floor_tile(i):
    img = floor_base()
    r = random.Random(100 + i)
    if i == 1:      # granos minerales
        for _ in range(4):
            x, y = r.randint(3, 12), r.randint(3, 12)
            put(img, x, y, GRAIN[r.randint(1, 2)])
            put(img, x, y + 1, FLOOR[0])
    elif i == 2:    # destello de luz del agua
        x0, y0 = r.randint(3, 6), r.randint(4, 9)
        for k, (dx, dy) in enumerate([(0, 1), (1, 0), (2, 0), (3, 1), (4, 1), (5, 0), (6, 0)]):
            put(img, x0 + dx, y0 + dy, GLINT[1] if k in (2, 5) else GLINT[0])
    elif i == 3:    # placa de costra medio sumergida
        cx, cy = 8, 8
        for y in range(4, 12):
            for x in range(3, 13):
                if ((x - cx) / 4.6) ** 2 + ((y - cy) / 3.2) ** 2 < 1:
                    img[y, x] = GRAIN[0] if y > cy else GRAIN[1]
        for x in range(5, 11):
            put(img, x, 5, GRAIN[2])
        for x in range(5, 12):
            put(img, x, 11, FLOOR[0])
    elif i == 4:    # burbujas pegadas al fondo
        for bx, by, big in ((5, 6, True), (10, 10, False), (11, 5, False)):
            if big:
                for dx, dy in ((0, -1), (1, -1), (-1, 0), (2, 0), (-1, 1), (2, 1), (0, 2), (1, 2)):
                    put(img, bx + dx, by + dy, BUBBLE)
                put(img, bx, by, (255, 255, 255, 255))
            else:
                for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                    put(img, bx + dx, by + dy, BUBBLE)
    elif i == 5:    # cristalitos de carbonato
        for x, y in ((6, 9), (9, 7)):
            put(img, x, y, FACE[5])
            put(img, x, y - 1, FACE[4])
            put(img, x + 1, y, FACE[3])
            put(img, x, y + 1, FLOOR[0])
            put(img, x + 1, y + 1, FLOOR[0])
    return img


def floor_shadow(i):
    img = floor_tile(0 if i == 0 else 1)
    img[0] = OUTL
    for y, k in ((1, 0.75), (2, 0.55), (3, 0.35), (4, 0.2)):
        img[y] = (img[y] * (1 - k) + np.array(FLOOR[0]) * k * 0.6 + np.array(OUTL) * k * 0.4).astype(int)
    for x in range(T):
        if (x * 7) % 5 == 0:
            put(img, x, 1, FLOOR[0])
    return img


# ---------- Tapa de carbonato en panal (vista desde arriba) ----------

HEX_PTS = [(2, 2), (10, 2), (6, 7), (14, 7), (2, 12), (10, 12)]


def cap_tile(variant=0):
    img = blank()
    for y in range(T):
        for x in range(T):
            best, second, bp = 99, 99, None
            for px, py in HEX_PTS:
                for ox in (-16, 0, 16):
                    for oy in (-16, 0, 16):
                        d = math.hypot(x - px - ox, (y - py - oy) * 1.15)
                        if d < best:
                            best, second, bp = d, best, (px + ox, py + oy)
                        elif d < second:
                            second = d
            if second - best < 1.1:
                img[y, x] = CAP[0]
                continue
            lx, ly = (x - bp[0]) / 4.0, (y - bp[1]) / 3.5
            v = 0.55 - 0.3 * lx - 0.35 * ly - 0.15 * (lx * lx + ly * ly)
            img[y, x] = CAP[3] if v > 0.62 else CAP[2] if v > 0.2 else CAP[1]
    if variant:                     # un poro que brilla en una celda
        px, py = HEX_PTS[[2, 5, 3][variant - 1]]
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            put(img, px + dx - 1, py + dy - 1, OUTL)
        put(img, px, py, GLOW[0])
        put(img, px - 1, py, GLOW[1] if variant == 2 else GLOW[0])
    return img


# ---------- Cara de la pared de arriba (2 tiles de alto, en pares) ----------

def hang_profile(x, phase=0.0):
    """Lóbulos de la tapa que cuelgan sobre la cara (2 por tile), iguales en todas las variantes."""
    return int(round(1.5 + 2.5 * max(0.0, math.sin(math.pi * ((x + phase) % 8) / 8))))


def face_column(variant):
    """16x32: Upper encima de Lower."""
    h = 2 * T
    img = blank(T, h)
    strata = pnoise(40, T, h, terms=3)
    cap = cap_tile()
    for y in range(h):
        t = y / (h - 1)
        for x in range(T):
            wave = int(round(1.4 * math.sin(2 * math.pi * x / 16 + y * 0.3)))
            band = ((y + wave) // 5) % 2
            v = 0.78 - 0.55 * t + 0.12 * (strata[y, x] - 0.5) - 0.07 * band
            idx = 5 if v > 0.86 else 4 if v > 0.68 else 3 if v > 0.5 else 2 if v > 0.32 else 1
            img[y, x] = FACE[idx]
            if (y + wave) % 5 == 0 and y > 6:
                img[y, x] = FACE[max(1, idx - 1)]
    # Poros con luz por debajo (iguales en todas las variantes para que el borde encaje; dentro del tile).
    for px, py in ((4, 12), (11, 21)):
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            put(img, px + dx, py + dy, OUTL)
        put(img, px, py + 2, FACE[min(5, 3)])
        put(img, px + 1, py + 2, FACE[4])
    if variant == 1:        # veta de agua que brilla
        x = 7
        for y in range(8, 30):
            x += 1 if (y * 5) % 7 == 0 else -1 if (y * 3) % 11 == 0 else 0
            put(img, x, y, GLOW[0])
            if y % 4 == 0:
                put(img, x + 1, y, GLOW[1])
    elif variant == 2:      # columna de carbonato blanco empotrada
        for y in range(15, 30):
            for x in range(5, 11):
                d = abs(x - 7.5) / (3 * min(1.0, (y - 13) / 6))
                if d < 1:
                    img[y, x] = FACE[5] if x < 7 else FACE[4] if d < 0.7 else FACE[3]
            if y % 6 == 0:
                for x in range(6, 10):
                    put(img, x, y, FACE[3])
        for x in range(5, 11):
            put(img, x, 29, FACE[2])
    elif variant == 3:      # tapete de bacterias abajo, con gotas
        for x in range(T):
            top = 24 + int(round(1.5 * math.sin(x * 0.9)))
            for y in range(top, 30):
                img[y, x] = MAT[1] if y == top else MAT[0]
            put(img, x, top, MAT[2] if x % 3 == 0 else MAT[1])
    # Bordes: lóbulos de la tapa que cuelgan, línea oscura y luz de canto.
    for x in range(T):
        hang = hang_profile(x)
        for y in range(hang):
            img[y, x] = cap[y, x]
        img[hang, x] = OUTL
        img[hang + 1, x] = LIP_LIGHT
        if hang + 2 < h:
            img[hang + 2, x] = FACE[5]
    img[h - 2] = (img[h - 2] * 0.6 + np.array(FACE[0]) * 0.4).astype(int)
    img[h - 1] = OUTL
    for x in (3, 12):       # gotas minerales al pie
        put(img, x, h - 2, FACE[2])
    return img


def stripe(img, side):
    """Franja de borde de 3 px en el lado que da al suelo: oscuro, claro, medio."""
    for k, c in enumerate(STRIPE):
        if side == 'right':
            img[:, T - 1 - k] = c
        elif side == 'left':
            img[:, k] = c
        elif side == 'top':
            img[k, :] = c
        elif side == 'bottom':
            img[T - 1 - k, :] = c


def corner_ring(img, corner, convex):
    """Une dos franjas en una esquina: convexa (masa de pared con suelo en dos lados) o cóncava (solo la diagonal)."""
    cx = 0 if 'L' in corner else T - 1
    cy = 0 if 'T' in corner else T - 1
    sx = 1 if cx == 0 else -1
    sy = 1 if cy == 0 else -1
    for dy in range(4):
        for dx in range(4):
            x, y = cx + sx * dx, cy + sy * dy
            r = math.hypot(dx, dy)
            if convex:
                k = min(dx, dy) if dx < 3 and dy < 3 else None
                if dx == 0 and dy == 0:
                    img[y, x] = VOID
                elif dx + dy == 1:
                    img[y, x] = OUTL
                elif k is not None and r < 3.2:
                    img[y, x] = STRIPE[min(2, int(r))]
            else:
                if r < 0.9:
                    img[y, x] = OUTL
                elif r < 1.9:
                    img[y, x] = STRIPE[1]
                elif r < 2.9:
                    img[y, x] = STRIPE[2]


def edge(side):
    img = cap_tile()
    stripe(img, side)
    return img


def corner_inner(which):
    """Esquina de dentro de abajo: franja solo en la esquina de arriba que toca el suelo en diagonal."""
    img = cap_tile()
    corner_ring(img, 'TR' if which == 'BL' else 'TL', convex=False)
    return img


def outer_top(which):
    img = cap_tile()
    stripe(img, 'top')
    stripe(img, 'left' if which == 'L' else 'right')
    corner_ring(img, 'T' + which, convex=True)
    return img


def face_end(column, which):
    img = column.copy()
    for k, c in enumerate(STRIPE):
        x = k if which == 'L' else T - 1 - k
        img[:, x] = c
    # El canto de arriba de la cara dobla la esquina.
    return img


def doorway_top():
    """Arco de 32x32 en la cara de arriba (2x2 celdas): boca oscura con canto claro de carbonato."""
    a, b = face_column(0), face_column(2)
    img = np.concatenate([a, b], axis=1)
    cx = 15.5
    for y in range(32):
        for x in range(32):
            dx = abs(x - cx)
            top = 7 + (dx / 11.0) ** 2 * 10 if dx < 11 else 99
            if y >= top:
                depth = (y - top)
                img[y, x] = VOID if depth > 3 or dx < 8 else OUTL
            elif y >= top - 1.2 and dx < 11.5:
                img[y, x] = LIP_LIGHT
            elif y >= top - 2.4 and dx < 12.5:
                img[y, x] = STRIPE[2]
    img[31, :] = OUTL
    return img


# ---------- Charca hidrotermal (pieza aparte, 112x80) ----------

def pool_prop():
    w, h = 112, 80
    img = blank(w, h)
    cx, cy = w / 2 - 0.5, h / 2 - 2
    rng = random.Random(5)
    wob = [rng.uniform(-0.035, 0.035) for _ in range(4)] + [0.0] * 8

    def pdist(x, y):
        a = math.atan2(y - cy, x - cx)
        k = sum(wob[i] * math.sin((i + 2) * a + i) for i in range(12))
        return math.hypot((x - cx) / 40.0, (y - cy) / 27.0) * (1 + k)

    for y in range(h):
        for x in range(w):
            d = pdist(x, y)
            if d >= 1.42:
                continue
            ux, uy = (x - cx), (y - cy)
            n = max(1e-3, math.hypot(ux, uy))
            ux, uy = ux / n, uy / n
            if d < 1.0:
                depth = 1 - d
                if d < 0.16:
                    c = GLOW[2]
                elif d < 0.4:
                    c = GLOW[1]
                elif d < 0.62:
                    c = GLOW[0]
                elif d < 0.84:
                    c = FLOOR[4]
                else:
                    c = FLOOR[3]
                if 0.3 < d < 0.9 and math.sin(d * 28) > 0.86:
                    c = GLOW[1] if d < 0.62 else GLINT[0]
                if d > 0.94:
                    c = GLOW[1] if uy < 0 else FLOOR[2]
                img[y, x] = c
                continue
            outer = d > 1.17
            facing = 1 if outer else -1
            sh = facing * (ux * -0.6 + uy * -0.8)
            ridge = max(0.0, 1 - abs(d - 1.17) / 0.25)
            v = 0.45 + 0.32 * sh + 0.18 * ridge
            if outer and uy > 0.3 and d > 1.27:
                v -= 0.25                       # ladera sur, de frente
            cell = (int((x + (y // 5) * 3) / 6) + y // 5) % 3 == 0 and (x + y) % 6 == 0
            idx = 5 if v > 0.82 else 4 if v > 0.62 else 3 if v > 0.42 else 2 if v > 0.24 else 1
            img[y, x] = FACE[idx]
            if cell:
                img[y, x] = FACE[max(1, idx - 2)]
            if abs(d - 1.15) < 0.03 and uy < 0.2:
                img[y, x] = LIP_LIGHT
    # Contorno de fuera.
    alpha = img[:, :, 3] > 0
    out = img.copy()
    for y in range(h):
        for x in range(w):
            if alpha[y, x]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < h and alpha[yy, xx]:
                    out[y, x] = OUTL
                    break
    img = out
    for bx, by, r in ((cx - 8, cy - 4, 2), (cx + 6, cy - 9, 1), (cx + 2, cy + 3, 1), (cx - 14, cy + 6, 1), (cx + 13, cy - 1, 2)):
        bx, by = int(bx), int(by)
        for yy in range(by - r - 1, by + r + 2):
            for xx in range(bx - r - 1, bx + r + 2):
                dd = (xx - bx) ** 2 + (yy - by) ** 2
                if r * r - r <= dd <= r * r + r:
                    put(img, xx, yy, BUBBLE)
        put(img, bx - (r > 1), by - r, (255, 255, 255, 255))
    return img


# ---------- Hojas ----------

def build_tiles():
    tiles = {}
    for i in range(6):
        tiles[f'Floor_{i}'] = floor_tile(i)
    tiles['Floor_ShadowTop_0'] = floor_shadow(0)
    tiles['Floor_ShadowTop_1'] = floor_shadow(1)
    tiles['Wall_Cap'] = cap_tile(0)
    for v in (1, 2, 3):
        tiles[f'Wall_Cap_{v}'] = cap_tile(v)
    columns = [face_column(v) for v in range(4)]
    for v, col in enumerate(columns):
        tiles[f'Wall_FaceUpper_{v}'] = col[:T]
        tiles[f'Wall_FaceLower_{v}'] = col[T:]
    tiles['Wall_EdgeLeft'] = edge('right')
    tiles['Wall_EdgeRight'] = edge('left')
    tiles['Wall_EdgeBottom'] = edge('top')
    tiles['Wall_CornerBL'] = corner_inner('BL')
    tiles['Wall_CornerBR'] = corner_inner('BR')
    tiles['Wall_OuterTopLeft'] = outer_top('L')
    tiles['Wall_OuterTopRight'] = outer_top('R')
    for which in ('L', 'R'):
        col = face_end(columns[0], which)
        name = 'Left' if which == 'L' else 'Right'
        tiles[f'Wall_FaceUpper_End{name}'] = col[:T]
        tiles[f'Wall_FaceLower_End{name}'] = col[T:]
    return tiles


def write_sheets(tiles):
    for name, img in tiles.items():
        save(img, os.path.join(OUT, 'tiles', name + '.png'))
    names = list(tiles)
    cols = 8
    rows = (len(names) + cols - 1) // cols
    sheet = blank(cols * T, rows * T)
    for i, name in enumerate(names):
        x, y = (i % cols) * T, (i // cols) * T
        sheet[y:y + T, x:x + T] = tiles[name]
    save(sheet, os.path.join(OUT, 'Tileset_Hydro.png'))
    return names


# ---------- Escena de prueba: sala rectangular con irregularidades ----------

def room_grid():
    """'#' pared, '.' suelo. 40x27 celdas: suelo de 36x19 con entrantes, una columna, y 4 salidas de 2 celdas."""
    w, h = 40, 27
    g = [['#'] * w for _ in range(h)]

    def floor(x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = '.'

    def wall(x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = '#'

    floor(2, 6, 37, 24)          # cuerpo
    floor(27, 4, 35, 5)          # alcoba de prácticas (arriba a la derecha), un escalón más alta
    wall(2, 6, 8, 7)             # entrante de arriba a la izquierda (la salida va en su cara)
    wall(31, 21, 37, 24)         # esquina de abajo a la derecha cortada
    wall(2, 18, 3, 20)           # saliente en la pared izquierda
    wall(10, 16, 11, 18)         # columna de carbonato
    floor(0, 13, 1, 14)          # salida oeste (piso 2)
    floor(38, 13, 39, 14)        # salida este (piso 3)
    floor(19, 25, 20, 26)        # salida sur (piso 4)
    return g


def compose(g, tiles, doorways):
    h, w = len(g), len(g[0])
    img = blank(w * T, h * T)

    def fl(x, y):
        return 0 <= x < w and 0 <= y < h and g[y][x] == '.'

    def hashv(x, y, m):
        return (x * 73856093 ^ y * 19349663) % m

    face_rows = {}
    for y in range(h):
        for x in range(w):
            if g[y][x] == '.':
                if not fl(x, y - 1):
                    tile = tiles[f'Floor_ShadowTop_{hashv(x, y, 2)}']
                else:
                    v = hashv(x, y, 12)
                    rare = v == 4 and hashv(y, x, 2) == 0
                    tile = tiles[f'Floor_{v}'] if 0 < v < 6 and hashv(y, x, 3) == 0 and not rare else tiles['Floor_0']
            else:
                if fl(x, y + 1):
                    v = hashv(x, y - 1, 4)
                    tile = tiles[f'Wall_FaceLower_{v}']
                    if fl(x - 1, y):
                        tile = tiles['Wall_FaceLower_EndLeft']
                    elif fl(x + 1, y):
                        tile = tiles['Wall_FaceLower_EndRight']
                elif fl(x, y + 2) and g[y + 1][x] == '#':
                    v = hashv(x, y, 4)
                    tile = tiles[f'Wall_FaceUpper_{v}']
                    if fl(x - 1, y) or fl(x - 1, y + 1):
                        tile = tiles['Wall_FaceUpper_EndLeft']
                    elif fl(x + 1, y) or fl(x + 1, y + 1):
                        tile = tiles['Wall_FaceUpper_EndRight']
                elif fl(x, y - 1) and fl(x - 1, y):
                    tile = tiles['Wall_OuterTopLeft']
                elif fl(x, y - 1) and fl(x + 1, y):
                    tile = tiles['Wall_OuterTopRight']
                elif fl(x + 1, y) or (fl(x + 1, y + 1) and not fl(x, y + 1)) and fl(x + 1, y + 2):
                    tile = tiles['Wall_EdgeLeft']
                elif fl(x - 1, y) or (fl(x - 1, y + 1) and not fl(x, y + 1)) and fl(x - 1, y + 2):
                    tile = tiles['Wall_EdgeRight']
                elif fl(x, y - 1):
                    tile = tiles['Wall_EdgeBottom']
                elif fl(x + 1, y - 1):
                    tile = tiles['Wall_CornerBL']
                elif fl(x - 1, y - 1):
                    tile = tiles['Wall_CornerBR']
                else:
                    v = hashv(x, y, 7)
                    tile = tiles[f'Wall_Cap_{v}'] if 1 <= v <= 3 and hashv(y, x, 2) == 0 else tiles['Wall_Cap']
            img[y * T:(y + 1) * T, x * T:(x + 1) * T] = tile
    door = doorway_top()
    for dx, dy in doorways:
        img[dy * T:dy * T + 32, dx * T:dx * T + 32] = door
    # Fuera de la sala (más allá de la tapa) todo se hunde en la penumbra, como en las salas del juego.
    return img


def paste(dst, src, x, y):
    h, w = src.shape[:2]
    region = dst[y:y + h, x:x + w]
    a = src[:, :, 3:4] / 255.0
    region[:, :, :3] = (src[:, :, :3] * a + region[:, :, :3] * (1 - a)).astype(int)


def main():
    tiles = build_tiles()
    names = write_sheets(tiles)
    save(doorway_top(), os.path.join(OUT, 'Doorway_Top.png'))
    pool = pool_prop()
    save(pool, os.path.join(OUT, 'props', 'Prop_HydroPool.png'))

    # Vista de piezas a x3.
    cols = 8
    rows = (len(names) + cols - 1) // cols
    view = blank(cols * (T + 4) + 4, rows * (T + 4) + 4, C('#16352e'))
    for i, name in enumerate(names):
        x, y = 4 + (i % cols) * (T + 4), 4 + (i // cols) * (T + 4)
        view[y:y + T, x:x + T] = tiles[name]
    Image.fromarray(view.astype(np.uint8)).resize((view.shape[1] * 3, view.shape[0] * 3), Image.NEAREST).save(
        os.path.join(HERE, 'vista_previa_piezas_hydro.png'))

    g = room_grid()
    scene = compose(g, tiles, doorways=[(19, 4), (4, 6)])
    # Charca en el centro de la sala y célula del jugador en el punto de aparición.
    paste(scene, pool, 20 * T - 56, 12 * T - 40)
    sheet = Image.open(os.path.join(HERE, '..', 'player', 'Player_Idle_down.png')).convert('RGBA')
    cell = np.array(sheet.crop((0, 0, sheet.height, sheet.height)))
    paste(scene, cell, 20 * T - cell.shape[1] // 2, 20 * T - cell.shape[0] // 2)
    img = Image.fromarray(scene.astype(np.uint8))
    img.save(os.path.join(HERE, 'escena_hydro.png'))
    img.convert('RGB').resize((img.width * 2, img.height * 2), Image.NEAREST).save(os.path.join(HERE, 'escena_hydro_x2.png'))
    cx, cy = 20 * T, 15 * T
    crop = img.crop((cx - 240, cy - 135, cx + 240, cy + 135))
    crop.convert('RGB').resize((480 * 3, 270 * 3), Image.NEAREST).save(os.path.join(HERE, 'escena_hydro_pantalla_x3.png'))
    print('Tema Hydro:', len(names), 'tiles; escena', img.size)


if __name__ == '__main__':
    main()
