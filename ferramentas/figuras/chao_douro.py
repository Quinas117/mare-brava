"""Pinta o chão da arena do Douro: terreiro de lajes, barra de azulejo com parras e uvas. Faz também o xisto dos muros.
python chao_douro.py <pasta das texturas>"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from so_funcoes import carregar
exec(carregar(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chao_pintado.py'), ('S', 'W', 'tau', 'rng')))
SAIDA = sys.argv[1]

def pedras(nx, ny, N, junta, forma=3.0, semente=1, aberto=(.25, .75)):
    """pedras irregulares que se repetem: devolve a face de cada pedra (0 na junta) e o número dela"""
    g = np.random.default_rng(semente); jit = g.uniform(*aberto, (ny, nx, 2)); Yp, Xp = np.mgrid[0:N, 0:N].astype(np.float32); u, v = Xp / N * nx, Yp / N * ny
    m1 = np.full((N, N), 1e9, np.float32); m2 = m1.copy(); qual = np.zeros((N, N), np.int32); ix, iy = u.astype(int), v.astype(int)
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            a, b = ix + dx, iy + dy; A, B = a % nx, b % ny; D = (np.abs(u - a - jit[B, A, 0]) ** forma + np.abs(v - b - jit[B, A, 1]) ** forma) ** (1 / forma)
            menor = D < m1; m2 = np.where(menor, m1, np.minimum(m2, D)); qual = np.where(menor, B * nx + A, qual); m1 = np.where(menor, D, m1)
    f = np.clip((m2 - m1) / junta, 0, 1); return f * f * (3 - 2 * f), qual
def sem_costura(N, escalas, semente):
    g = ruido(N, N, escalas, semente); return (g + g[::-1] + g[:, ::-1] + g[::-1, ::-1]) / 4
def relevo(alt, forca):
    gx = np.roll(alt, -1, 1) - np.roll(alt, 1, 1); gy = np.roll(alt, -1, 0) - np.roll(alt, 1, 0); n = np.dstack([-gx * forca, gy * forca, np.ones_like(alt)])
    return n / np.linalg.norm(n, axis=2, keepdims=True)
def guardar(nome, cor, n, ao, rug):
    Image.fromarray((np.clip(cor, 0, 1) * 255).astype(np.uint8)).save(f'{SAIDA}/{nome}_diff.jpg', quality=92)
    Image.fromarray(((n * .5 + .5) * 255).astype(np.uint8)).save(f'{SAIDA}/{nome}_nor_gl.jpg', quality=93)
    Image.fromarray((np.dstack([ao, rug, ao * 0]).clip(0, 1) * 255).astype(np.uint8)).save(f'{SAIDA}/{nome}_arm.jpg', quality=90); print(nome)

def xisto():
    """muro de pedra seca, lascas deitadas; repete a cada 2 m"""
    N = 1024; f, q = pedras(5, 20, N, .20, 4.0, 3); g = np.random.default_rng(5); r = g.random((100, 3)).astype(np.float32); n1 = sem_costura(N, [60, 24, 9, 4], 11); n2 = sem_costura(N, [200, 80], 12)
    tons = np.array([[.52, .43, .33], [.58, .46, .32], [.42, .38, .34], [.62, .47, .29], [.48, .45, .42]], np.float32); cor = tons[(r[:, 0] * 5).astype(int)][q] * (.72 + .5 * r[:, 1][q])[..., None]
    cor *= (.62 + .75 * n1)[..., None]; fer = np.clip(n2 - .52, 0, 1)[..., None] * 2.2; cor = cor * (1 - fer) + np.array([.50, .30, .12]) * fer; cor = cor * f[..., None] + np.array([.075, .06, .045]) * (1 - f[..., None])
    alt = f * (.7 + .6 * r[:, 2][q]) + n1 * .5; guardar('xisto', cor, relevo(alt, 2.6), .35 + .65 * f, .95 - .2 * f * n1)
def lajes():
    """lajeado do terreiro; repete a cada 4 m"""
    N = 1024; f, q = pedras(6, 6, N, .055, 5.0, 8, (.22, .78)); g = np.random.default_rng(9); r = g.random((36, 3)).astype(np.float32); n1 = sem_costura(N, [40, 16, 6, 3], 21); n2 = sem_costura(N, [260, 120], 22)
    tons = np.array([[.84, .77, .64], [.80, .745, .645], [.86, .78, .62], [.775, .735, .655], [.82, .735, .60]], np.float32); cor = tons[(r[:, 0] * 5).astype(int)][q] * (.90 + .16 * r[:, 1][q])[..., None]
    cor *= (.82 + .34 * n1)[..., None]; cor *= 1 - np.clip(n2 - .5, 0, 1)[..., None] * np.array([.2, .26, .36]); cor = cor * f[..., None] + np.array([.33, .27, .19]) * (1 - f[..., None])
    alt = f * (.8 + .25 * r[:, 2][q]) + n1 * .35; guardar('lajes', cor, relevo(alt, 1.8), .5 + .5 * f, .86 - .22 * f * (.6 + .6 * n1)); return cor.astype(np.float32)

def parra(t, x, y, a, s, cor=190, nervo=20):
    """folha de videira de cinco pontas; (x, y) é o pé"""
    p = []
    for i in range(61):
        f = -math.pi + tau * i / 60; k = abs(math.cos(f * 2.5)) ** .55; r = s * (.36 + .30 * k + .10 * math.cos(f)) * (1 if abs(f) < 2.75 else .45) * (1 + .05 * math.cos(f * 21)); p.append((r * math.cos(f), r * math.sin(f)))
    c, q = math.cos(a), math.sin(a); T = lambda u, v: (x + (u + s * .32) * c - v * q, y + (u + s * .32) * q + v * c)
    t.o.polygon(px([T(*v) for v in p]), fill=0); t.d.polygon(px([T(*v) for v in p]), fill=cor); linha(t.d, [T(*v) for v in p], min(255, cor + 45), .012)
    for f, r in ((0, .62), (1.22, .50), (-1.22, .50), (2.35, .36), (-2.35, .36)): linha(t.d, [T(-s * .30, 0), T(r * s * math.cos(f), r * s * math.sin(f))], nervo, .016)
def cacho(t, x, y, a, s, ouro=False):
    """cacho de uvas a cair na direção a"""
    c, q = math.cos(a), math.sin(a); d = t.o if ouro else t.d
    for i, n in enumerate((3, 4, 4, 3, 2, 1)):
        for k in range(n):
            u = s * (.10 + i * .155); v = s * .19 * (k - (n - 1) / 2); X, Y = x + u * c - v * q, y + u * q + v * c; r = s * .105
            disco(t.o, X, Y, r * 1.12, 0); disco(t.d, X, Y, r * 1.12, 255 if not ouro else 235); disco(d, X, Y, r * .92, 225 if ouro else 205)
            if ouro: disco(t.d, X, Y, r * .92, 0)
            disco(t.o, X - r * .3, Y - r * .3, r * .28, 0) if ouro else None; disco(t.d, X - r * .3, Y - r * .3, r * .28, 10)
def medalhao(t, x, y, R):
    """coroa de parras à volta de um cacho"""
    disco(t.o, x, y, R, 0); disco(t.d, x, y, R, 215); disco(t.d, x, y, R * .965, 8); disco(t.o, x, y, R * .955, 215); disco(t.o, x, y, R * .925, 0); disco(t.d, x, y, R * .90, None, 190, .03)
    linha(t.d, [(x + R * (.70 + .035 * math.sin(9 * f)) * math.cos(f), y + R * (.70 + .035 * math.sin(9 * f)) * math.sin(f)) for f in np.linspace(0, tau, 160)], 225, .05)
    for k in range(18):
        f = tau * k / 18; s = 1 if k % 2 else -1; b = R * (.70 + .02 * s); parra(t, x + b * math.cos(f), y + b * math.sin(f), f + (0 if s > 0 else math.pi) + .35 * s, R * (.235 if s > 0 else .25), 205 if s > 0 else 135, 15)
        if k % 3 == 0: cacho(t, x + R * .68 * math.cos(f + .17), y + R * .68 * math.sin(f + .17), f + math.pi, R * .20)
    disco(t.d, x, y, R * .43, None, 170, .02); s = R * .42
    linha(t.d, [(x, y - s * 1.0), (x + s * .05, y - s * .62)], 240, .07); parra(t, x - s * .02, y - s * .66, -2.6, s * .85, 215); parra(t, x + s * .06, y - s * .66, -.5, s * .85, 175); cacho(t, x, y - s * .62, math.pi / 2, s * 1.65, True)
def barra(t):
    """barra de azulejo: vara de videira às voltas, com parra e cacho alternados"""
    for d, v in ((t.o, 0), (t.d, 10)):
        d.rectangle([0, 0, W, 1.25 * S], fill=v); d.rectangle([0, H - 1.25 * S, W, H], fill=v); d.rectangle([0, 0, 1.25 * S, H], fill=v); d.rectangle([W - 1.25 * S, 0, W, H], fill=v)
    def moldura(d, a, b, f): d.rectangle([a * S, a * S, W - a * S, H - a * S], outline=f, width=round((b - a) * S))
    moldura(t.d, .02, .15, 215); moldura(t.o, .18, .22, 215); moldura(t.d, 1.02, 1.07, 215); moldura(t.o, 1.09, 1.17, 220); moldura(t.d, 1.19, 1.25, 225)
    for x0, y0, x1, y1 in ((0, 0, 15, 0), (15, 0, 15, 14), (15, 14, 0, 14), (0, 14, 0, 0)):
        C = math.hypot(x1 - x0, y1 - y0); u = ((x1 - x0) / C, (y1 - y0) / C); v = (-u[1], u[0]); P = lambda s, e: (x0 + u[0] * s + v[0] * e, y0 + u[1] * s + v[1] * e); a = math.atan2(u[1], u[0]); n = round((C - 2.4) / .62); L = (C - 2.4) / n
        linha(t.d, [P(1.2 + (C - 2.4) * f, .62 + .13 * math.sin(math.pi * n * f)) for f in np.linspace(0, 1, n * 12)], 235, .034)
        for k in range(n):
            s = 1 if k % 2 == 0 else -1; q = 1.2 + L * (k + .5); parra(t, *P(q, .62 + .12 * s), a - s * 1.45, .40, 200 if k % 4 < 2 else 150); cacho(t, *P(q + L * .42, .62 + .02 * s), a + s * 1.35, .27)
    for x in (.62, 14.38):
        for y in (.62, 13.38):
            t.d.rectangle([(x - .4) * S, (y - .4) * S, (x + .4) * S, (y + .4) * S], fill=210); disco(t.d, x, y, .34, 12); disco(t.o, x, y, .07, 225)
            for k in range(4): parra(t, x + .05 * math.cos(tau * k / 4 + .78), y + .05 * math.sin(tau * k / 4 + .78), tau * k / 4 + .78, .27, 200)

def pintar(nome, x0, espelho, cheia, media, ouro, laje):
    t = Tinta(); barra(t); medalhao(t, 10.35, 7, 2.75)
    for i in range(5):   # azulejos soltos entre as lajes
        for j in range(5):
            x, y = 1.25 + 12.5 * (i + .5) / 5, 1.25 + 11.5 * (j + .5) / 5
            if math.hypot(x - 10.35, y - 7) > 3.2: t.d.polygon(px([(x - .3, y), (x, y - .3), (x + .3, y), (x, y + .3)]), fill=200); t.d.polygon(px([(x - .2, y), (x, y - .2), (x + .2, y), (x, y + .2)]), fill=12); disco(t.d, x, y, .07, 220)
    for g in ('cor', 'ouro'): setattr(t, g, getattr(t, g).filter(ImageFilter.GaussianBlur(1.6)).resize((W // 2, H // 2), Image.BOX))
    w, h = W // 2, H // 2; c = np.asarray(t.cor, np.float32) / 255; o = np.asarray(t.ouro, np.float32) / 255; n1 = ruido(w, h, [70, 30, 12, 5], 1); n2 = ruido(w, h, [260, 110, 40], 2)
    c = np.clip(c * (.74 + .55 * n1), 0, 1); o = np.clip(o * (.72 + .5 * n1), 0, 1); lin = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
    br = np.array([.90, .885, .835], np.float32); k = c[..., None]; f = np.where(k < .5, br + (lin(media) - br) * k * 2, lin(media) + (lin(cheia) - lin(media)) * (k - .5) * 2); f = f * (1 - o[..., None]) + lin(ouro) * (.85 + .3 * n1[..., None]) * o[..., None]
    m = S // 4; ty, tx = np.mgrid[0:h, 0:w]; r = rng.random((40, 40)).astype(np.float32); f *= (.90 + .10 * r[ty // m, tx // m])[..., None]
    # o lajeado repete a cada 4 m, a contar da origem do jogo, para bater certo com o relevo
    e = S / 2; X, Y = (tx + .5) / e, (ty + .5) / e; X = 15 - X if espelho else X; mx = np.minimum(np.minimum((tx + .5) / e, 15 - (tx + .5) / e), np.minimum(Y, 14 - Y)); N = laje.shape[0]
    chao = laje[((Y / 4) % 1 * N).astype(int), (((X + x0) / 4) % 1 * N).astype(int)]
    cx = np.abs((((tx + .5) / e - 1.25) % 2.5) - 1.25) + np.abs(((Y - 1.25) % 2.3) - 1.15); qx = 1.25 + 2.5 * (np.floor(((tx + .5) / e - 1.25) / 2.5) + .5); qy = 1.25 + 2.3 * (np.floor((Y - 1.25) / 2.3) + .5); d = np.hypot((tx + .5) / e - 10.35, Y - 7); az = (mx < 1.25) | (d < 2.75) | ((cx < .3) & (np.hypot(qx - 10.35, qy - 7) > 3.2)); az = np.asarray(Image.fromarray((az * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)), np.float32)[..., None] / 255
    f = chao * (1 - az) + f * az; f *= 1 - np.clip(n2 - .5, 0, 1)[..., None] * np.array([.25, .32, .42], np.float32)
    im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)); im = im.transpose(Image.FLIP_LEFT_RIGHT) if espelho else im; im.save(f'{SAIDA}/{nome}.jpg', quality=92); print(nome, im.size)

if __name__ == '__main__':
    xisto(); L = lajes()
    pintar('chao_douro_a', 0, False, '123a86', '6f97cf', 'd99a2b', L); pintar('chao_douro_b', 17, True, 'a8430f', 'e39a4e', '7a2348', L)
