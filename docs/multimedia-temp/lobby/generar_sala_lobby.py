"""Sala central del lobby: poro de una fuente hidrotermal alcalina (dirección A, 2026-11-30).

Una sola imagen pintada de 42x24 u (672x384 px, 16 PPU), con forma orgánica: lóbulo de la zona de prácticas (noreste),
rincón de la salida (suroeste) y gargantas hacia las ramas (oeste piso 2, este piso 3, sur piso 4, norte sellado).
Suelo: fondo del poro bajo agua turquesa con cáusticas y costras minerales. Paredes: carbonato en panal, con cara vertical
en los bordes que miran al sur. Foco de luz: la charca hidrotermal de inicio.

Escribe Lobby_Room.png (1:1), Lobby_Mask.png (blanco = suelo, para las colisiones) y las vistas de revisión.
Regenerar: "$LOCALAPPDATA/Programs/Python/Python312/python.exe" generar_sala_lobby.py
"""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 672, 384            # 42 x 24 u
U = 16
CX, CY = W // 2, H // 2    # mundo (0, 0)
rng = np.random.default_rng(7)


def hexa(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


def pal(*hs):
    return np.stack([hexa(h) for h in hs])


# Paletas (luz arriba a la izquierda; sombras hacia azul-morado, luces hacia amarillo).
WATER = pal('#0c2629', '#113536', '#164744', '#1c5a52', '#246d5f', '#2f826d', '#45a083')
CAUSTIC = pal('#5cc49c', '#8ee6be')
MINERAL = pal('#2a1f2b', '#4a3739', '#6f5548', '#957559', '#bb9a72', '#dcc394', '#f0e4c2')
CRUST = pal('#3a3a34', '#5d5a48', '#8a8263', '#b9ad84')
GLOW = pal('#3fbfa8', '#6fe6cc', '#b4fff0')
VOID = hexa('#110d17')
OUTL = hexa('#181425')
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=np.float32) / 16.0 - 0.47


def noise(scale, octaves=3, seed=0):
    """Ruido de valor suave (W x H), entre 0 y 1."""
    r = np.random.default_rng(seed)
    out = np.zeros((H, W), np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        s = max(2, int(scale / (2 ** o)))
        gw, gh = W // s + 3, H // s + 3
        grid = r.random((gh, gw)).astype(np.float32)
        ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
        fx, fy = xs / s, ys / s
        x0, y0 = fx.astype(int), fy.astype(int)
        tx, ty = fx - x0, fy - y0
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        a = grid[y0, x0] * (1 - tx) + grid[y0, x0 + 1] * tx
        b = grid[y0 + 1, x0] * (1 - tx) + grid[y0 + 1, x0 + 1] * tx
        out += amp * (a * (1 - ty) + b * ty)
        total += amp
        amp *= 0.5
    return out / total


def quant(level, ramp, dither=True):
    """level 0..1 -> color de la rampa, con trama ordenada en los saltos."""
    n = len(ramp)
    v = np.clip(level, 0, 0.999) * (n - 1)
    if dither:
        v = v + BAYER[np.arange(H)[:, None] % 4, np.arange(W)[None, :] % 4] * 0.9
    idx = np.clip(np.round(v), 0, n - 1).astype(int)
    return ramp[idx]


ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)

# ---------- Forma ----------
# Unión suave de elipses (cx, cy, rx, ry) en px, y hacia abajo.
BLOBS = [
    (326, 200, 196, 108),   # cuerpo principal
    (522, 108, 116, 70),    # lóbulo noreste: zona de prácticas
    (156, 176, 100, 76),    # lóbulo oeste
    (112, 300, 58, 44),     # rincón suroeste: salida
    (338, 298, 86, 54),     # panza sur
]


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


d = np.full((H, W), 9.0, np.float32)
for cx, cy, rx, ry in BLOBS:
    di = np.sqrt(((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2)
    d = smin(d, di, 0.22)


def corridor(x0, y0, x1, y1, half):
    """Garganta recta con extremos redondeados; devuelve la distancia normalizada (1 = borde)."""
    px, py = xs - x0, ys - y0
    vx, vy = x1 - x0, y1 - y0
    t = np.clip((px * vx + py * vy) / (vx * vx + vy * vy), 0, 1)
    wobble = 1 + (noise(20, 2, seed=int(abs(x0) + abs(y0))) - 0.5) * 0.45
    return np.hypot(px - t * vx, py - t * vy) / (half * wobble)


# Pasillos de 6 u (las ramas del LobbyBuilder) centrados en los ejes.
for g in (corridor(-40, CY, 140, CY, 46), corridor(W + 40, CY, 540, CY, 46),
          corridor(CX, H + 40, CX, 300, 46), corridor(CX, -40, CX, 90, 46)):
    d = smin(d, g, 0.25)

edge_noise = noise(48, 3, seed=1) - 0.5
d = d + edge_noise * 0.16
floor = d < 1.0

Image.fromarray((floor * 255).astype(np.uint8)).save(os.path.join(HERE, 'Lobby_Mask.png'))


def dist_to(mask, limit):
    """Distancia (px, aprox. 8-vecinos) de cada píxel a la zona `mask`, hasta `limit`."""
    dist = np.where(mask, 0, limit).astype(np.float32)
    cur = mask.copy()
    for i in range(1, limit):
        grow = cur.copy()
        grow[1:, :] |= cur[:-1, :]
        grow[:-1, :] |= cur[1:, :]
        grow[:, 1:] |= cur[:, :-1]
        grow[:, :-1] |= cur[:, 1:]
        new = grow & ~cur
        if not new.any():
            break
        dist[new] = i
        cur = grow
    return dist


wall = ~floor
d_wall = dist_to(wall, 60)      # dentro del suelo: distancia a la pared
d_floor = dist_to(floor, 80)    # en la pared: distancia al suelo

# ---------- Charca hidrotermal de inicio (mundo 0, 3) ----------
PX, PY, PRX, PRY = CX, CY - 3 * U, 58, 40
pd = np.sqrt(((xs - PX) / PRX) ** 2 + ((ys - PY) / PRY) ** 2)
glow_light = np.clip(1 - np.hypot((xs - PX) / 2.6, (ys - PY) / 1.8) / 150, 0, 1) ** 1.6

# ---------- Suelo ----------
img = np.zeros((H, W, 3), np.float32)
n_big = noise(90, 3, seed=2)
n_small = noise(14, 2, seed=3)
ao = np.clip(d_wall / 46, 0, 1) ** 0.7
level = 0.12 + 0.42 * ao + 0.18 * (n_big - 0.5) + 0.06 * (n_small - 0.5) + 0.42 * glow_light
# Luz que entra de arriba a la izquierda.
level += 0.08 * (1 - xs / W) + 0.06 * (1 - ys / H)
floor_col = quant(level, WATER)

# Cáusticas: red fina de luz (cresta del ruido), más viva cerca de la charca.
c1 = np.abs(noise(22, 2, seed=4) - 0.5)
c2 = np.abs(noise(31, 2, seed=5) - 0.5)
caustic = np.minimum(c1, c2)
cmask = (caustic < 0.006 + 0.014 * glow_light) & (ao > 0.45) & floor & (n_big > 0.42)
floor_col[cmask] = WATER[5]
floor_col[cmask & (glow_light > 0.35)] = CAUSTIC[0]
floor_col[cmask & (caustic < 0.004) & (glow_light > 0.55)] = CAUSTIC[1]

# Costras minerales: placas cerca de la pared y algunas sueltas.
crust_n = noise(26, 3, seed=6)
crust = floor & (crust_n + (1 - np.clip(d_wall / 24, 0, 1)) * 0.3 > 0.8) & (pd > 1.4)
crust_level = 0.25 + 0.6 * crust_n + 0.15 * (1 - ys / H)
crust_col = quant(crust_level, CRUST)
edge = crust & ~(np.roll(crust, -1, 0) & np.roll(crust, 1, 0) & np.roll(crust, -1, 1) & np.roll(crust, 1, 1))
floor_col[crust] = crust_col[crust] * 0.55 + floor_col[crust] * 0.45
lit = crust & ~np.roll(crust, 1, 0)          # borde de arriba: luz
floor_col[lit] = CRUST[2] * 0.7 + floor_col[lit] * 0.3
dark = edge & ~np.roll(crust, -1, 0)         # borde de abajo: sombra
floor_col[dark] = WATER[0]

# Granos y cristalitos sueltos.
for _ in range(260):
    x, y = int(rng.integers(4, W - 4)), int(rng.integers(4, H - 4))
    if not floor[y, x] or pd[y, x] < 1.3 or d_wall[y, x] < 4:
        continue
    if rng.random() < 0.55:
        floor_col[y, x] = CRUST[2] if rng.random() < 0.6 else MINERAL[4]
        floor_col[y + 1, x] = WATER[1]
    else:
        floor_col[y, x] = MINERAL[5]
        floor_col[y, x + 1] = MINERAL[3]
        floor_col[y + 1, x] = MINERAL[2]
        floor_col[y + 1, x + 1] = WATER[0]

img[floor] = floor_col[floor]

# ---------- Paredes de carbonato en panal ----------
# Voronoi sobre una rejilla hexagonal con temblor.
pts = []
step = 13
for j in range(-2, H // 11 + 3):
    for i in range(-2, W // step + 3):
        x = i * step + (step / 2 if j % 2 else 0) + rng.uniform(-3.5, 3.5)
        y = j * 11 + rng.uniform(-3, 3)
        pts.append((x, y))
pts = np.array(pts, np.float32)
d1 = np.full((H, W), 1e9, np.float32)
d2 = np.full((H, W), 1e9, np.float32)
cell = np.zeros((H, W), np.int32)
cell_cx = np.zeros((H, W), np.float32)
cell_cy = np.zeros((H, W), np.float32)
for k, (px, py) in enumerate(pts):
    dd = (xs - px) ** 2 + (ys - py) ** 2
    closer = dd < d1
    d2 = np.where(closer, d1, np.minimum(d2, dd))
    d1 = np.where(closer, dd, d1)
    cell = np.where(closer, k, cell)
    cell_cx = np.where(closer, px, cell_cx)
    cell_cy = np.where(closer, py, cell_cy)
seam = (np.sqrt(d2) - np.sqrt(d1)) < 1.6
# Cúpula de cada celda: luz arriba a la izquierda.
lx, ly = (xs - cell_cx) / 7.0, (ys - cell_cy) / 6.0
dome = np.clip(0.62 - 0.38 * lx - 0.42 * ly - 0.25 * (lx * lx + ly * ly), 0, 1)
# Profundidad: lejos del suelo la roca se hunde en la penumbra.
depth = np.clip(1 - d_floor / 70, 0, 1)
pore = (np.array([hash((int(k) * 2654435761) % 977) % 13 for k in range(len(pts))]) == 0)[cell] & (depth > 0.3)
cap_level = (0.18 + 0.62 * dome) * (0.35 + 0.65 * depth) + 0.12 * (n_small - 0.5)
cap = quant(cap_level, MINERAL[:6])
cap[seam] = MINERAL[1]
pore_in = pore & ~seam & (np.sqrt(d1) < 3.2)
cap[pore_in] = WATER[0]
cap[pore_in & (ly > 0.15)] = GLOW[0] * (0.5 + 0.5 * depth[..., None][pore_in & (ly > 0.15)])
far = depth < 0.08
cap[far] = VOID + (cap[far] - VOID) * 0.15

# Cara vertical: pared con suelo justo debajo (mira al sur, hacia la cámara).
FACE = 26
below = np.zeros((H, W), np.int32)       # filas hasta el suelo, hacia abajo
below[:] = 999
for k in range(1, FACE + 1):
    hit = np.zeros((H, W), bool)
    hit[:-k, :] = floor[k:, :]
    below = np.where(hit & (below == 999), k, below)
face = wall & (below <= FACE)
t = (FACE - below) / FACE                 # 0 arriba de la cara ... 1 al pie
strata = noise(9, 2, seed=8)
stri = (np.sin(xs * 0.9 + strata * 9) > 0.86)
face_level = 0.62 - 0.45 * t + 0.14 * (strata - 0.5)
face_col = quant(face_level, MINERAL[1:6])
face_col[stri & (t > 0.15)] = MINERAL[1]
# Poros en la cara, con gotas de luz.
fpore = face & (noise(7, 1, seed=9) > 0.78) & (t > 0.2) & (t < 0.85)
face_col[fpore] = WATER[0]

img[wall] = cap[wall]
img[face] = face_col[face]

# Labio: borde superior de la cara (luz) y canto donde la pared toca el suelo por los lados.
top_face = face & ~np.roll(face, 1, 0)
img[top_face] = MINERAL[6]
img[np.roll(top_face, 1, 0) & face] = MINERAL[5]
rim = wall & ~face & (d_floor <= 2)
img[rim & (d_floor == 1)] = OUTL
img[rim & (d_floor == 2)] = MINERAL[5]
foot = face & (below == 1)
img[foot] = OUTL

# Sombra de la pared sobre el suelo (al pie de la cara y por los lados).
shadow = floor & (d_wall <= 5)
img[shadow] = img[shadow] * 0.72 + WATER[0] * 0.28
shadow2 = floor & (d_wall <= 2)
img[shadow2] = WATER[0]

# ---------- Gargantas: el suelo se va a la penumbra hacia cada rama ----------
fade = np.ones((H, W), np.float32)
for f in (np.clip(xs / 120, 0, 1), np.clip((W - xs) / 120, 0, 1), np.clip((H - ys) / 80, 0, 1), np.clip(ys / 80, 0, 1)):
    fade = np.minimum(fade, f ** 1.3)
fade_q = np.clip(fade + BAYER[ys.astype(int) % 4, xs.astype(int) % 4] * 0.25, 0, 1)
fade_steps = np.round(fade_q * 4) / 4
img = VOID + (img - VOID) * (0.08 + 0.92 * fade_steps[..., None])

# ---------- Charca hidrotermal: montículo de carbonato alrededor del respiradero ----------
pdn = pd + (noise(10, 2, seed=12) - 0.5) * 0.16
pool = pdn < 1.0
mound = (pdn >= 1.0) & (pdn < 1.42)
ux, uy = (xs - PX) / PRX, (ys - PY) / PRY
un = np.maximum(np.hypot(ux, uy), 1e-3)
ux, uy = ux / un, uy / un
facing = np.where(pdn > 1.17, 1.0, -1.0)          # ladera de fuera mira hacia fuera; la de dentro, hacia el agua
shade_m = facing * (ux * -0.6 + uy * -0.8)          # luz arriba a la izquierda
ridge = np.clip(1 - np.abs(pdn - 1.17) / 0.25, 0, 1)
m_level = 0.42 + 0.3 * shade_m + 0.16 * ridge + 0.16 * (dome - 0.5)
m_level -= 0.18 * ((pdn > 1.26) & (uy > 0.3))       # la ladera sur se ve de frente: más oscura
m_col = quant(m_level, MINERAL[1:7])
m_col[seam] = MINERAL[2]
img[mound] = m_col[mound]
img[mound & (np.abs(pdn - 1.15) < 0.025) & (uy < 0.2)] = MINERAL[6]
contact = ~mound & ~pool & (pdn >= 1.42) & (pdn < 1.52) & (uy > 0.1)
img[contact] = img[contact] * 0.55 + WATER[0] * 0.45
depth_p = np.clip(1 - pdn, 0, 1)
ripple = (np.sin(pdn * 26) > 0.84) & (pdn < 0.88) & (pdn > 0.28)
water_level = 0.2 + 0.8 * depth_p ** 0.75
pool_col = quant(water_level, np.concatenate([WATER[3:], GLOW]))
pool_col[ripple] = GLOW[1]
img[pool] = pool_col[pool]
lip = pool & (pdn >= 0.95)
img[lip & (uy < 0)] = GLOW[1]
img[lip & (uy >= 0)] = WATER[2]
img[pdn < 0.2] = GLOW[2]
# Burbujas que suben del respiradero.
for bx, by, r in ((PX - 10, PY - 6, 2), (PX + 7, PY - 12, 1), (PX + 2, PY + 4, 1), (PX - 18, PY + 8, 1), (PX + 16, PY - 2, 2)):
    for yy in range(by - r - 1, by + r + 2):
        for xx in range(bx - r - 1, bx + r + 2):
            dd = (xx - bx) ** 2 + (yy - by) ** 2
            if r * r - r <= dd <= r * r + r:
                img[yy, xx] = hexa('#c8ecff')
    img[by - r, bx - r + 1 if r > 1 else bx] = hexa('#ffffff')

room = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
room.save(os.path.join(HERE, 'Lobby_Room.png'))
room.resize((W * 2, H * 2), Image.NEAREST).save(os.path.join(HERE, 'vista_previa_sala_x2.png'))

# ---------- Escena de prueba: una pantalla de juego (480x270) con la célula del jugador ----------
player_sheet = Image.open(os.path.join(HERE, '..', 'player', 'Player_Idle_down.png')).convert('RGBA')
cell_px = player_sheet.height
player = player_sheet.crop((0, 0, cell_px, cell_px))
scene = room.convert('RGBA')
sx, sy = CX, CY + 8 * U                  # punto de aparición (0, -8)
scene.alpha_composite(player, (sx - cell_px // 2, sy - cell_px // 2))
cam_x, cam_y = CX, CY + 2 * U            # cámara entre la aparición y la charca
view = scene.crop((cam_x - 240, cam_y - 135, cam_x + 240, cam_y + 135))
view.convert('RGB').resize((480 * 3, 270 * 3), Image.NEAREST).save(os.path.join(HERE, 'escena_pantalla_x3.png'))
scene.convert('RGB').resize((W * 2, H * 2), Image.NEAREST).save(os.path.join(HERE, 'escena_sala_completa_x2.png'))
print('Sala del lobby generada:', W, 'x', H)
