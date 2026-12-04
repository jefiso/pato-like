import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import math, random

W, H = 1920, 1080
FX0, FX1, FY0, FY1 = 48, 1872, 132, 1032       # chão jogável
CX, CY = 960, (FY0 + FY1) // 2                  # centros das bordas
GAP_HW, GAP_HH = 130, 110                       # meia-largura das passagens
S = 2                                           # supersampling dos desenhos

yy, xx = np.mgrid[0:H, 0:W]
in_floor = (xx >= FX0) & (xx < FX1) & (yy >= FY0) & (yy < FY1)
gap_tb = (np.abs(xx - CX) <= GAP_HW) & ((yy < FY0) | (yy >= FY1))
gap_lr = (np.abs(yy - CY) <= GAP_HH) & ((xx < FX0) | (xx >= FX1))
in_gap = gap_tb | gap_lr
in_border = ~in_floor & ~in_gap


def fbm(seed, scales=(256, 128, 64, 32, 16, 8), gain=0.55):
    rng = np.random.default_rng(seed)
    out = np.zeros((H, W), np.float32)
    amp, tot = 1.0, 0.0
    for s in scales:
        gw, gh = W // s + 3, H // s + 3
        g = rng.random((gh, gw)).astype(np.float32)
        im = Image.fromarray(g, "F").resize((gw * s, gh * s), Image.BICUBIC)
        a = np.asarray(im)
        ox, oy = rng.integers(0, s), rng.integers(0, s)
        out += amp * a[oy:oy + H, ox:ox + W]
        tot += amp
        amp *= gain
    out /= tot
    out = (out - out.min()) / (out.max() - out.min() + 1e-6)
    return out


def lerp(c1, c2, t):
    c1, c2 = np.array(c1, np.float32), np.array(c2, np.float32)
    return c1 + (c2 - c1) * t[..., None]


def ramp(t, stops):
    """stops: list of (pos, rgb)"""
    out = np.zeros(t.shape + (3,), np.float32)
    for (p0, c0), (p1, c1) in zip(stops[:-1], stops[1:]):
        m = (t >= p0) & (t <= p1)
        tt = np.clip((t - p0) / (p1 - p0 + 1e-6), 0, 1)
        out[m] = lerp(c0, c1, tt)[m]
    out[t < stops[0][0]] = stops[0][1]
    out[t > stops[-1][0]] = stops[-1][1]
    return out


def layer():
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def finish_layer(im):
    return np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255.0


def over(base, rgba, mask=None):
    a = rgba[..., 3:4]
    if mask is not None:
        a = a * mask[..., None]
    return base * (1 - a) + rgba[..., :3] * 255 * a


def feather(mask_bool, r=1.5):
    im = Image.fromarray((mask_bool * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))
    return np.asarray(im).astype(np.float32) / 255


def edge_shadow(img, strength=0.45, size=22):
    """sombra suave no chão junto às bordas (sem obstáculo)"""
    sh = np.zeros((H, W), np.float32)
    d_list = [
        (xx - FX0, np.abs(yy - CY) > GAP_HH),
        (FX1 - 1 - xx, np.abs(yy - CY) > GAP_HH),
        (yy - FY0, np.abs(xx - CX) > GAP_HW),
        (FY1 - 1 - yy, np.abs(xx - CX) > GAP_HW),
    ]
    for d, ok in d_list:
        v = np.exp(-np.clip(d, 0, None) / size) * ok * in_floor
        sh = np.maximum(sh, v)
    sh = feather(sh > -1, 0) * 0 + np.asarray(Image.fromarray((sh * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))) / 255.0
    return img * (1 - strength * sh[..., None])


def border_points(rng, n, avoid=60, inset=None):
    """pontos aleatórios na faixa de borda, longe das passagens"""
    pts = []
    while len(pts) < n:
        x, y = rng.uniform(-30, W + 30), rng.uniform(-30, H + 30)
        xi, yi = int(np.clip(x, 0, W - 1)), int(np.clip(y, 0, H - 1))
        if in_floor[yi, xi]:
            continue
        if abs(x - CX) < GAP_HW + avoid and (y < FY0 or y > FY1):
            continue
        if abs(y - CY) < GAP_HH + avoid and (x < FX0 or x > FX1):
            continue
        pts.append((x, y))
    return pts


def sprinkle(img, rng, n, colors, rmin, rmax, region, alpha=1.0):
    """pequenos detalhes planos no chão"""
    im, d = layer()
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if not region[int(y), int(x)]:
            continue
        r = rng.uniform(rmin, rmax) * S
        c = colors[rng.integers(len(colors))]
        d.ellipse([x * S - r, y * S - r * 0.8, x * S + r, y * S + r * 0.8],
                  fill=tuple(int(v) for v in c) + (int(255 * alpha),))
    return over(img, finish_layer(im))


def grass_tufts(img, rng, n, cols, region, length=(5, 10)):
    im, d = layer()
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if not region[int(y), int(x)]:
            continue
        c = cols[rng.integers(len(cols))]
        for k in range(rng.integers(3, 6)):
            ang = math.radians(rng.uniform(-35, 35) - 90)
            L = rng.uniform(*length) * S
            x0, y0 = x * S + rng.uniform(-3, 3) * S, y * S
            d.line([x0, y0, x0 + math.cos(ang) * L, y0 + math.sin(ang) * L],
                   fill=tuple(c) + (210,), width=int(1.4 * S))
    return over(img, finish_layer(im))


def tree(d, x, y, r, rng, base=(46, 92, 48)):
    x, y, r = x * S, y * S, r * S
    d.ellipse([x - r * 1.05 + 8 * S, y - r * 1.0 + 12 * S, x + r * 1.05 + 8 * S, y + r * 1.05 + 12 * S], fill=(10, 25, 12, 110))
    for i in range(9):
        a = rng.uniform(0, 2 * math.pi)
        rr = r * rng.uniform(0.45, 0.62)
        ox, oy = math.cos(a) * r * 0.45, math.sin(a) * r * 0.45
        shade = rng.uniform(0.75, 1.0)
        c = tuple(int(v * shade) for v in base)
        d.ellipse([x + ox - rr, y + oy - rr, x + ox + rr, y + oy + rr], fill=c + (255,))
    for i in range(7):
        a = rng.uniform(math.pi * 0.9, math.pi * 1.6)
        rr = r * rng.uniform(0.2, 0.35)
        ox, oy = math.cos(a) * r * 0.35, math.sin(a) * r * 0.35
        c = tuple(min(255, int(v * 1.35)) for v in base)
        d.ellipse([x + ox - rr, y + oy - rr, x + ox + rr, y + oy + rr], fill=c + (160,))


def save(img, name):
    # as imagens vão para ferramentas/fundos/ (ao lado deste script)
    import os
    pasta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fundos")
    os.makedirs(pasta, exist_ok=True)
    name = os.path.join(pasta, name)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").save(name, optimize=True)


# ---------------------------------------------------------------- LAGO
def lago():
    rng = np.random.default_rng(1)
    n = fbm(10)
    floor = ramp(n, [(0, (70, 128, 58)), (0.5, (92, 152, 70)), (1, (118, 172, 84))])
    # faixa de areia junto à margem (caminhável)
    dist = np.minimum.reduce([xx - FX0, FX1 - xx, yy - FY0, FY1 - yy]).astype(np.float32)
    sand_t = np.clip(1 - (dist + (fbm(11, (64, 32, 16)) - 0.5) * 30) / 38, 0, 1)
    sand = ramp(fbm(12, (32, 16, 8)), [(0, (196, 176, 128)), (1, (222, 204, 156))])
    floor = floor * (1 - sand_t[..., None]) + sand * sand_t[..., None]
    floor = grass_tufts(floor, rng, 2600, [(60, 115, 48), (130, 185, 90)], in_floor & (sand_t < 0.2))
    floor = sprinkle(floor, rng, 260, [(250, 250, 240), (248, 220, 90), (240, 160, 190)], 1.6, 2.6, in_floor & (sand_t < 0.1))
    floor = sprinkle(floor, rng, 120, [(150, 140, 120), (170, 160, 140)], 1.2, 2.2, in_floor & (sand_t > 0.5))

    # água
    wn = fbm(13)
    rip = np.sin((xx * 0.035 + yy * 0.012) + wn * 10) * 0.5 + 0.5
    water = ramp(wn * 0.8 + rip * 0.2, [(0, (34, 92, 140)), (0.5, (48, 120, 168)), (1, (78, 156, 196))])
    shore = np.exp(-np.minimum.reduce([np.abs(xx - FX0), np.abs(xx - FX1), np.abs(yy - FY0), np.abs(yy - FY1)]) / 14.0)
    water = water + shore[..., None] * np.array([40, 50, 30])
    img = np.where(in_floor[..., None], floor, water)

    # decoração: nenúfares e juncos
    im, d = layer()
    for (x, y) in border_points(rng, 70, 40):
        r = rng.uniform(8, 16) * S
        a = rng.uniform(0, 360)
        d.pieslice([x * S - r, y * S - r, x * S + r, y * S + r], a + 25, a + 360, fill=(58, 128, 60, 255))
        d.arc([x * S - r * 0.7, y * S - r * 0.7, x * S + r * 0.7, y * S + r * 0.7], a + 60, a + 300, fill=(88, 160, 80, 255), width=S)
        if rng.random() < 0.25:
            d.ellipse([x * S - 4 * S, y * S - 4 * S, x * S + 4 * S, y * S + 4 * S], fill=(245, 190, 215, 255))
    for (x, y) in border_points(rng, 40, 70):
        for k in range(8):
            ox, oy = rng.uniform(-10, 10), rng.uniform(-6, 6)
            d.line([(x + ox) * S, (y + oy) * S, (x + ox + rng.uniform(-6, 6)) * S, (y + oy - rng.uniform(14, 26)) * S], fill=(96, 140, 60, 255), width=2 * S)
    dec = finish_layer(im)
    img = over(img, dec, feather(in_border, 1))

    # pontes de madeira nas passagens
    im, d = layer()
    def bridge(x0, y0, x1, y1, horiz):
        d.rectangle([x0 * S + 6 * S, y0 * S + 6 * S, x1 * S + 6 * S, y1 * S + 6 * S], fill=(10, 40, 60, 110))
        step = 22
        if horiz:
            for x in range(int(x0), int(x1), step):
                sh = rng.uniform(0.85, 1.05)
                d.rectangle([x * S, y0 * S, (x + step - 3) * S, y1 * S], fill=(int(150 * sh), int(108 * sh), int(64 * sh), 255))
        else:
            for y in range(int(y0), int(y1), step):
                sh = rng.uniform(0.85, 1.05)
                d.rectangle([x0 * S, y * S, x1 * S, (y + step - 3) * S], fill=(int(150 * sh), int(108 * sh), int(64 * sh), 255))
    bw = GAP_HW - 30
    bridge(CX - bw, 0, CX + bw, FY0 + 4, False)
    bridge(CX - bw, FY1 - 4, CX + bw, H, False)
    bh = GAP_HH - 25
    bridge(0, CY - bh, FX0 + 4, CY + bh, True)
    bridge(FX1 - 4, CY - bh, W, CY + bh, True)
    img = over(img, finish_layer(im))
    img = edge_shadow(img, 0.15, 12)
    save(img, "Lago.png")


# ---------------------------------------------------------------- FLORESTA
def floresta():
    rng = np.random.default_rng(2)
    n = fbm(20)
    n2 = fbm(21, (128, 64, 32))
    floor = ramp(n, [(0, (58, 96, 44)), (0.55, (78, 120, 54)), (1, (98, 138, 64))])
    dirt = ramp(fbm(22, (32, 16, 8)), [(0, (102, 80, 54)), (1, (130, 104, 72))])
    dt = np.clip((n2 - 0.62) * 6, 0, 1)
    floor = floor * (1 - dt[..., None]) + dirt * dt[..., None]
    floor = grass_tufts(floor, rng, 3000, [(48, 84, 38), (104, 146, 66)], in_floor)
    floor = sprinkle(floor, rng, 900, [(170, 110, 40), (190, 140, 50), (140, 70, 30), (160, 150, 60)], 2, 4, in_floor, 0.9)
    floor = sprinkle(floor, rng, 140, [(120, 120, 112), (140, 138, 128)], 1.2, 2.4, in_floor)

    # chão das bordas + trilhas nas passagens
    under = ramp(fbm(23), [(0, (24, 44, 22)), (1, (40, 66, 34))])
    path = ramp(fbm(24, (32, 16, 8)), [(0, (110, 86, 58)), (1, (138, 110, 76))])
    img = np.where(in_floor[..., None], floor, under)
    pm = feather(in_gap, 4)
    img = img * (1 - pm[..., None]) + path * pm[..., None]
    # trilha entra um pouco no chão
    tr = ((np.abs(xx - CX) < GAP_HW - 20) & ((yy < FY0 + 60) | (yy > FY1 - 60))) | ((np.abs(yy - CY) < GAP_HH - 20) & ((xx < FX0 + 60) | (xx > FX1 - 60)))
    tm = feather(tr, 14) * 0.85
    img = img * (1 - tm[..., None]) + path * tm[..., None]

    im, d = layer()
    pts = border_points(rng, 120, 40)
    pts.sort(key=lambda p: p[1])
    greens = [(44, 92, 46), (36, 80, 40), (58, 104, 50), (30, 72, 44)]
    for (x, y) in pts:
        r = rng.uniform(42, 70) if (y < FY0 or y > FY1) else rng.uniform(36, 56)
        tree(d, x, y, r, rng, greens[rng.integers(len(greens))])
    for (x, y) in border_points(rng, 80, 30):
        tree(d, x, y, rng.uniform(14, 22), rng, (66, 118, 56))
    img = over(img, finish_layer(im), feather(in_border, 1.5))
    img = edge_shadow(img, 0.5, 18)
    save(img, "Floresta.png")


# ---------------------------------------------------------------- PÂNTANO
def pantano():
    rng = np.random.default_rng(3)
    n = fbm(30)
    floor = ramp(n, [(0, (66, 70, 40)), (0.5, (86, 88, 50)), (1, (104, 104, 60))])
    moss = fbm(31, (128, 64, 32))
    mt = np.clip((moss - 0.55) * 5, 0, 1)
    floor = floor * (1 - 0.6 * mt[..., None]) + np.array([78, 108, 46]) * 0.6 * mt[..., None]
    wet = fbm(32, (64, 32, 16))
    wt = np.clip((wet - 0.78) * 8, 0, 1) * 0.5      # manchas úmidas rasas (planas)
    floor = floor * (1 - wt[..., None]) + np.array([60, 72, 52]) * wt[..., None]
    floor = grass_tufts(floor, rng, 1800, [(70, 84, 40), (110, 116, 60)], in_floor)
    floor = sprinkle(floor, rng, 200, [(200, 190, 150), (180, 120, 80)], 1.5, 2.6, in_floor)

    wn = fbm(33)
    water = ramp(wn, [(0, (34, 50, 36)), (0.5, (48, 70, 46)), (1, (70, 94, 56))])
    algae = np.clip((fbm(34, (64, 32, 16, 8)) - 0.6) * 4, 0, 1)
    water = water * (1 - algae[..., None]) + np.array([92, 120, 52]) * algae[..., None]
    img = np.where(in_floor[..., None], floor, water)

    im, d = layer()
    # tocos e árvores mortas (vistos de cima)
    for (x, y) in border_points(rng, 22, 70):
        r = rng.uniform(12, 22) * S
        X, Y = x * S, y * S
        d.ellipse([X - r + 5 * S, Y - r + 7 * S, X + r + 5 * S, Y + r + 7 * S], fill=(10, 18, 10, 110))
        for k in range(rng.integers(2, 5)):
            a = rng.uniform(0, 2 * math.pi); L = rng.uniform(30, 60) * S
            d.line([X, Y, X + math.cos(a) * L, Y + math.sin(a) * L], fill=(62, 50, 38, 255), width=int(rng.uniform(4, 7) * S))
        d.ellipse([X - r, Y - r, X + r, Y + r], fill=(84, 66, 46, 255))
        d.ellipse([X - r * 0.7, Y - r * 0.7, X + r * 0.7, Y + r * 0.7], fill=(126, 100, 70, 255))
        d.ellipse([X - r * 0.35, Y - r * 0.35, X + r * 0.35, Y + r * 0.35], outline=(96, 74, 52, 255), width=S)
    # taboas / juncos
    for (x, y) in border_points(rng, 90, 40):
        for k in range(rng.integers(5, 10)):
            ox, oy = rng.uniform(-12, 12), rng.uniform(-6, 6)
            tx, ty = x + ox + rng.uniform(-6, 6), y + oy - rng.uniform(16, 30)
            d.line([(x + ox) * S, (y + oy) * S, tx * S, ty * S], fill=(88, 110, 50, 255), width=2 * S)
            if rng.random() < 0.4:
                d.ellipse([tx * S - 2.5 * S, ty * S - 5 * S, tx * S + 2.5 * S, ty * S + 5 * S], fill=(96, 62, 36, 255))
    # lentilhas d'água
    for (x, y) in border_points(rng, 500, 10):
        r = rng.uniform(1.5, 3.5) * S
        d.ellipse([x * S - r, y * S - r, x * S + r, y * S + r], fill=(130, 160, 70, 230))
    img = over(img, finish_layer(im), feather(in_border, 1))

    # passarelas de tábuas
    im, d = layer()
    def walkway(x0, y0, x1, y1, horiz):
        d.rectangle([x0 * S + 6 * S, y0 * S + 6 * S, x1 * S + 6 * S, y1 * S + 6 * S], fill=(10, 20, 10, 120))
        step = 20
        if horiz:
            for x in range(int(x0), int(x1), step):
                sh = rng.uniform(0.75, 1.0); jy = rng.uniform(-4, 4)
                d.rectangle([x * S, (y0 + jy) * S, (x + step - 4) * S, (y1 + jy) * S], fill=(int(116 * sh), int(92 * sh), int(64 * sh), 255))
        else:
            for y in range(int(y0), int(y1), step):
                sh = rng.uniform(0.75, 1.0); jx = rng.uniform(-4, 4)
                d.rectangle([(x0 + jx) * S, y * S, (x1 + jx) * S, (y + step - 4) * S], fill=(int(116 * sh), int(92 * sh), int(64 * sh), 255))
    bw = GAP_HW - 30
    walkway(CX - bw, 0, CX + bw, FY0 + 4, False)
    walkway(CX - bw, FY1 - 4, CX + bw, H, False)
    bh = GAP_HH - 25
    walkway(0, CY - bh, FX0 + 4, CY + bh, True)
    walkway(FX1 - 4, CY - bh, W, CY + bh, True)
    img = over(img, finish_layer(im))

    # névoa leve
    fog = fbm(35, (512, 256, 128))
    img = img * (1 - 0.12 * fog[..., None]) + np.array([200, 210, 190]) * 0.12 * fog[..., None]
    img = edge_shadow(img, 0.3, 14)
    save(img, "Pantano.png")


# ---------------------------------------------------------------- CIDADE
def cidade():
    rng = np.random.default_rng(4)
    # calçamento de pedras retangulares
    tw, th = 64, 32
    row = yy // th
    col = (xx + (row % 2) * (tw // 2)) // tw
    lx = (xx + (row % 2) * (tw // 2)) % tw
    ly = yy % th
    tid = (row * 97 + col * 131) % 1000
    tone = (np.sin(tid * 12.9898) * 43758.5453) % 1
    base = ramp(np.clip(tone * 0.6 + fbm(40, (64, 32, 16, 8)) * 0.4, 0, 1),
                [(0, (128, 124, 118)), (0.5, (150, 146, 138)), (1, (172, 166, 156))])
    grout = (lx < 2) | (ly < 2)
    floor = np.where(grout[..., None], np.array([92, 88, 84], np.float32), base)
    bevel = ((lx >= 2) & (lx < 4)) | ((ly >= 2) & (ly < 4))
    floor = np.where((bevel & ~grout)[..., None], floor * 1.08, floor)
    dirt = fbm(41)
    floor = floor * (0.92 + 0.12 * dirt[..., None])

    # bueiros pequenos (planos)
    im, d = layer()
    for (gx, gy) in [(300, 340), (1620, 860), (1500, 300), (420, 880)]:
        d.rectangle([(gx - 22) * S, (gy - 14) * S, (gx + 22) * S, (gy + 14) * S], fill=(60, 60, 64, 255))
        for k in range(-18, 20, 6):
            d.line([(gx + k) * S, (gy - 11) * S, (gx + k) * S, (gy + 11) * S], fill=(30, 30, 34, 255), width=3 * S)
    # rachaduras
    for _ in range(40):
        x, y = rng.uniform(FX0 + 20, FX1 - 20), rng.uniform(FY0 + 20, FY1 - 20)
        pts = [(x * S, y * S)]
        for k in range(rng.integers(3, 7)):
            x += rng.uniform(-14, 14); y += rng.uniform(-14, 14)
            pts.append((x * S, y * S))
        d.line(pts, fill=(80, 76, 72, 200), width=S)
    floor = over(floor, finish_layer(im))
    floor = sprinkle(floor, rng, 160, [(90, 140, 60), (110, 150, 70)], 1.5, 3, in_floor & grout)

    # ruas (asfalto) nas passagens
    asphalt = ramp(fbm(42, (32, 16, 8, 4)), [(0, (52, 54, 58)), (1, (72, 74, 78))])
    # bordas: telhados/prédios
    img = floor.copy()
    roofs = np.zeros((H, W, 3), np.float32)
    im, d = layer()
    d.rectangle([0, 0, W * S, H * S], fill=(70, 66, 64, 255))
    roof_cols = [(150, 70, 56), (112, 92, 78), (84, 96, 110), (130, 110, 90), (96, 80, 70), (160, 92, 64)]
    def roof(x0, y0, x1, y1):
        c = roof_cols[rng.integers(len(roof_cols))]
        d.rectangle([x0 * S, y0 * S, x1 * S, y1 * S], fill=c + (255,))
        horiz = (x1 - x0) > (y1 - y0)
        n = int(((x1 - x0) if not horiz else (y1 - y0)) / 8)
        if horiz:
            for y in np.arange(y0, y1, 8):
                d.line([x0 * S, y * S, x1 * S, y * S], fill=tuple(int(v * 0.82) for v in c) + (255,), width=S)
        else:
            for x in np.arange(x0, x1, 8):
                d.line([x * S, y0 * S, x * S, y1 * S], fill=tuple(int(v * 0.82) for v in c) + (255,), width=S)
        d.rectangle([x0 * S, y0 * S, x1 * S, y1 * S], outline=(40, 36, 34, 255), width=2 * S)
        if rng.random() < 0.5:   # chaminé
            cx_, cy_ = rng.uniform(x0 + 10, max(x0 + 11, x1 - 20)), rng.uniform(y0 + 10, max(y0 + 11, y1 - 20))
            d.rectangle([cx_ * S, cy_ * S, (cx_ + 12) * S, (cy_ + 12) * S], fill=(120, 60, 50, 255), outline=(50, 30, 26, 255), width=S)
    # topo: fachadas com janelas (132 px)
    def facades(xa, xb):
        x = xa
        while x < xb:
            w = rng.uniform(110, 200); w = min(w, xb - x)
            c = [(176, 150, 120), (150, 120, 100), (190, 176, 150), (130, 140, 150), (168, 110, 90)][rng.integers(5)]
            d.rectangle([x * S, 0, (x + w) * S, FY0 * S], fill=c + (255,), outline=(50, 44, 40, 255), width=2 * S)
            d.rectangle([x * S, 0, (x + w) * S, 16 * S], fill=(80, 60, 54, 255))
            for wx in np.arange(x + 14, x + w - 24, 30):
                for wy in (30, 74):
                    lit = rng.random() < 0.3
                    d.rectangle([wx * S, wy * S, (wx + 16) * S, (wy + 26) * S], fill=((250, 220, 140) if lit else (60, 80, 100)) + (255,), outline=(40, 36, 34, 255), width=S)
            d.rectangle([x * S, (FY0 - 10) * S, (x + w) * S, FY0 * S], fill=(110, 104, 98, 255))
            x += w
    facades(0, CX - GAP_HW)
    facades(CX + GAP_HW, W)
    # laterais e baixo: telhados
    def roof_strip_v(x0, x1, ya, yb):
        y = ya
        while y < yb:
            h = min(rng.uniform(90, 180), yb - y); roof(x0, y, x1, y + h); y += h
    def roof_strip_h(y0, y1, xa, xb):
        x = xa
        while x < xb:
            w = min(rng.uniform(120, 220), xb - x); roof(x, y0, x + w, y1); x += w
    roof_strip_v(-4, FX0, FY0, CY - GAP_HH)
    roof_strip_v(-4, FX0, CY + GAP_HH, H)
    roof_strip_v(FX1, W + 4, FY0, CY - GAP_HH)
    roof_strip_v(FX1, W + 4, CY + GAP_HH, H)
    roof_strip_h(FY1, H + 4, 0, CX - GAP_HW)
    roof_strip_h(FY1, H + 4, CX + GAP_HW, W)
    # cantos superiores laterais (abaixo das fachadas já cobertos)
    dec = finish_layer(im)
    img = np.where(in_floor[..., None], img, dec[..., :3] * 255)
    am = feather(in_gap, 1)
    img = img * (1 - am[..., None]) + asphalt * am[..., None]

    # faixas de pedestre nas ruas
    im, d = layer()
    for k in range(-GAP_HW + 20, GAP_HW - 20, 26):
        d.rectangle([(CX + k) * S, (FY0 - 70) * S, (CX + k + 14) * S, (FY0 - 20) * S], fill=(225, 225, 215, 230))
        d.rectangle([(CX + k) * S, (FY1 + 8) * S, (CX + k + 14) * S, (FY1 + 42) * S], fill=(225, 225, 215, 230))
    for k in range(-GAP_HH + 20, GAP_HH - 20, 26):
        d.rectangle([4 * S, (CY + k) * S, (FX0 - 8) * S, (CY + k + 14) * S], fill=(225, 225, 215, 230))
        d.rectangle([(FX1 + 8) * S, (CY + k) * S, (W - 4) * S, (CY + k + 14) * S], fill=(225, 225, 215, 230))
    img = over(img, finish_layer(im), feather(in_gap, 1))
    img = edge_shadow(img, 0.45, 14)
    save(img, "Cidade.png")


if __name__ == "__main__":
    import sys
    for f in (sys.argv[1:] or ["lago", "floresta", "pantano", "cidade"]):
        globals()[f]()
        print("ok", f)
