"""Pinta o chão de azulejos de cada lado e a calçada de ondas do cais.
python chao_pintado.py <pasta das texturas>"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
SAIDA = sys.argv[1]
S = 272                      # píxeis por metro a desenhar; guarda-se a metade
W, H = 15 * S, 14 * S
tau = 2 * math.pi
rng = np.random.default_rng(7)

def ruido(w, h, escalas, semente=0):
    g = np.random.default_rng(semente); t = np.zeros((h, w), np.float32); s = 0
    for k, e in enumerate(escalas):
        a = g.integers(0, 255, (max(2, round(h / e)) + 1, max(2, round(w / e)) + 1), dtype=np.uint8)
        t += np.asarray(Image.fromarray(a).resize((w, h), Image.BICUBIC), np.float32) / 255 * .6 ** k; s += .6 ** k
    return t / s

class Tinta:
    """camadas de pigmento: 0 = vidrado branco, 255 = cor cheia"""
    def __init__(s):
        s.cor = Image.new('L', (W, H), 0); s.ouro = Image.new('L', (W, H), 0)
        s.d = ImageDraw.Draw(s.cor); s.o = ImageDraw.Draw(s.ouro)
def px(p): return [(x * S, y * S) for x, y in p]
def folha(x, y, a, L, l):
    """contorno de uma folha com base em (x, y)"""
    r = []
    for i in range(25):
        t = i / 24; r.append((t * L, l * math.sin(math.pi * t ** .8)))
    r += [(u, -v) for u, v in r[::-1]]; c, s = math.cos(a), math.sin(a)
    return [(x + u * c - v * s, y + u * s + v * c) for u, v in r]
def disco(d, x, y, r, f=None, o=None, w=0): d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=f, outline=o, width=max(1, round(w * S)) if o is not None else 0)
def linha(d, p, f, w): d.line(px(p), fill=f, width=max(1, round(w * S)), joint='curve')

def campo(t):
    """padrão de tapete, um desenho por metro, em tons leves para as figuras se lerem por cima"""
    for i in range(0, 16):
        for j in range(0, 15):
            x, y = i, j
            for k in range(4):
                a = k * tau / 4 + tau / 8
                f = folha(x + .07 * math.cos(a), y + .07 * math.sin(a), a, .40, .105); t.d.polygon(px(f), fill=74); linha(t.d, f + f[:1], 120, .010); linha(t.d, [(x + .1 * math.cos(a), y + .1 * math.sin(a)), (x + .4 * math.cos(a), y + .4 * math.sin(a))], 150, .008)
                a = k * tau / 4; f = folha(x + .08 * math.cos(a), y + .08 * math.sin(a), a, .24, .045); t.d.polygon(px(f), fill=120)
            disco(t.d, x, y, .085, 130); disco(t.o, x, y, .05, 200); disco(t.d, x, y, .05, 0)
            X, Y = x + .5, y + .5; disco(t.d, X, Y, .16, None, 135, .012); disco(t.d, X, Y, .10, 80)
            for k in range(8): a = tau * k / 8; disco(t.d, X + .21 * math.cos(a), Y + .21 * math.sin(a), .017, 130)
            for s in (-1, 1):   # laços que ligam os desenhos
                linha(t.d, [(X + s * (.16 + .34 * u), Y + s * .07 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 14)], 110, .012)
                linha(t.d, [(X - s * .07 * math.sin(math.pi * u), Y + s * (.16 + .34 * u)) for u in np.linspace(0, 1, 14)], 110, .012)

def rosa(t, x, y, R):
    """rosa dos ventos"""
    disco(t.o, x, y, R, 0); disco(t.d, x, y, R, 8)
    disco(t.d, x, y, R, 215); disco(t.d, x, y, R * .965, 10); disco(t.o, x, y, R * .955, 215); disco(t.o, x, y, R * .925, 0)
    disco(t.d, x, y, R * .90, 200); 
    n = 40
    for k in range(n):   # ondas claras sobre a faixa escura
        a = tau * k / n; X, Y = x + R * .835 * math.cos(a), y + R * .835 * math.sin(a)
        f = folha(X - .13 * R * .3 * math.cos(a), Y - .13 * R * .3 * math.sin(a), a + .5, R * .10, R * .026); t.d.polygon(px(f), fill=25)
    disco(t.d, x, y, R * .77, 10); disco(t.d, x, y, R * .75, None, 190, .02); disco(t.d, x, y, R * .72, 34)
    for k in range(64):
        a = tau * k / 64; m = .69 if k % 2 else .66
        linha(t.d, [(x + R * m * math.cos(a), y + R * m * math.sin(a)), (x + R * .72 * math.cos(a), y + R * .72 * math.sin(a))], 170, .014)
    def ponta(a, L, l, ouro):
        c, s = math.cos(a), math.sin(a); b = tau / 16
        for z in (-1, 1):
            p = [(x, y), (x + L * c, y + L * s), (x + l * math.cos(a + z * b), y + l * math.sin(a + z * b))]
            if z < 0: t.d.polygon(px(p), fill=0 if ouro else 235); (t.o.polygon(px(p), fill=235) if ouro else t.o.polygon(px(p), fill=0))
            else: t.o.polygon(px(p), fill=0); t.d.polygon(px(p), fill=18)
            linha(t.d, p + p[:1], 225, .014)
    for k in range(8): ponta(tau * (k + .5) / 8, R * .52, R * .11, True)
    for k in range(4): ponta(tau * (k + .5) / 4, R * .66, R * .17, False)
    for k in range(4): ponta(tau * k / 4, R * .90, R * .21, False)
    disco(t.d, x, y, R * .12, 230); disco(t.d, x, y, R * .095, 0); disco(t.o, x, y, R * .085, 235)
    for k in range(8): a = tau * k / 8; t.d.polygon(px(folha(x, y, a, R * .075, R * .016)), fill=220)

def barra(t):
    """barra de moldura: corda e ondas"""
    L = [(0, 0, 15, 0), (15, 0, 15, 14), (15, 14, 0, 14), (0, 14, 0, 0)]
    for d, v in ((t.o, 0), (t.d, 10)):
        d.rectangle([0, 0, W, 1.25 * S], fill=v); d.rectangle([0, H - 1.25 * S, W, H], fill=v); d.rectangle([0, 0, 1.25 * S, H], fill=v); d.rectangle([W - 1.25 * S, 0, W, H], fill=v)
    def moldura(d, a, b, f): d.rectangle([a * S, a * S, W - a * S, H - a * S], outline=f, width=round((b - a) * S))
    moldura(t.d, .02, .14, 190); moldura(t.d, .24, 1.0, 205); moldura(t.o, 1.05, 1.13, 220); moldura(t.d, 1.18, 1.21, 200)
    for x0, y0, x1, y1 in L:
        C = math.hypot(x1 - x0, y1 - y0); u = ((x1 - x0) / C, (y1 - y0) / C); v = (-u[1], u[0]); P = lambda s, e: (x0 + u[0] * s + v[0] * e, y0 + u[1] * s + v[1] * e)
        n = round((C - 2) / .5)
        for k in range(n):   # vagas enroladas, claras sobre a cor cheia
            s = 1 + (C - 2) * (k + .5) / n; q = []
            for i in range(26):
                f = i / 25; a = -2.3 + 5.4 * f; r = .17 * (1 - .72 * f); q.append(P(s + .02 + r * math.cos(a), .60 - r * math.sin(a)))
            linha(t.d, q, 18, .042); linha(t.d, [P(s - .25 + .5 * i / 12, .80 + .045 * math.cos(tau * i / 12)) for i in range(13)], 22, .034); disco(t.d, *P(s + .23, .40), .026, 30)
        for k in range(round(C / .16)): linha(t.d, [P(.16 * k, .19 - .035), P(.16 * k + .10, .19 + .035)], 170, .02)
    for x in (.62, 14.38):   # cantos
        for y in (.62, 13.38):
            t.d.rectangle([(x - .38) * S, (y - .38) * S, (x + .38) * S, (y + .38) * S], fill=205); disco(t.d, x, y, .32, 14); disco(t.d, x, y, .27, None, 190, .02); disco(t.o, x, y, .09, 225)
            for k in range(8): a = tau * k / 8; t.d.polygon(px(folha(x + .1 * math.cos(a), y + .1 * math.sin(a), a, .15, .04)), fill=215)

def pintar(nome, espelho, cheia, media, ouro):
    t = Tinta(); campo(t); rosa(t, 10.35, 7, 2.75)
    barra(t)
    for g in ('cor', 'ouro'): setattr(t, g, getattr(t, g).filter(ImageFilter.GaussianBlur(1.6)).resize((W // 2, H // 2), Image.BOX))
    w, h = W // 2, H // 2; c = np.asarray(t.cor, np.float32) / 255; o = np.asarray(t.ouro, np.float32) / 255
    borda = np.asarray(t.cor.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    n1 = ruido(w, h, [70, 30, 12, 5], 1); n2 = ruido(w, h, [260, 110, 40], 2)
    # aguada: o pigmento junta-se nas beiras e falha no meio
    c = np.clip(c * (.74 + .55 * n1) + c * np.clip(c - borda, 0, 1) * .45, 0, 1); o = np.clip(o * (.72 + .5 * n1), 0, 1)
    lin = lambda s: (np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255)
    br = np.array([.90, .885, .835], np.float32); k = c[..., None]
    f = np.where(k < .5, br + (lin(media) - br) * k * 2, lin(media) + (lin(cheia) - lin(media)) * (k - .5) * 2)
    f = f * (1 - o[..., None]) + lin(ouro) * (.85 + .3 * n1[..., None]) * o[..., None]
    # cada peça (meio metro) saiu do forno com o seu tom
    m = S // 4; ty, tx = np.mgrid[0:h, 0:w]; ty //= m; tx //= m; r = rng.random((40, 40, 3)).astype(np.float32)
    f *= (.90 + .10 * r[ty, tx, 0])[..., None]; f *= 1 - r[ty, tx, 1][..., None] * np.array([0, .015, .06], np.float32)
    f *= 1 - np.clip(n2 - .5, 0, 1)[..., None] * np.array([.35, .42, .55], np.float32)
    # craquelé fino do vidrado
    cr = np.abs(ruido(w, h, [46, 20], 5) - .5) < .0035
    f[cr] *= .90
    im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8))
    if espelho: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im.save(f'{SAIDA}/{nome}.jpg', quality=93); print(nome, im.size)

def calcada():
    """calçada portuguesa de ondas: pedrinhas brancas e pretas, repete a cada 2,4 m"""
    n, N = 30, 1024; ce = N / n; gx, gy = np.meshgrid(np.arange(n), np.arange(n)); jit = rng.uniform(.28, .72, (n, n, 2))
    Yp, Xp = np.mgrid[0:N, 0:N].astype(np.float32); m1 = np.full((N, N), 1e9, np.float32); m2 = m1.copy(); qual = np.zeros((N, N), np.int32)
    ix, iy = (Xp / ce).astype(int), (Yp / ce).astype(int)
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            a, b = ix + dx, iy + dy; A, B = a % n, b % n; ux = np.abs(Xp / ce - (a + jit[B, A, 0])); uy = np.abs(Yp / ce - (b + jit[B, A, 1])); D = (ux ** 3 + uy ** 3) ** (1 / 3)
            menor = D < m1; m2 = np.where(menor, m1, np.minimum(m2, D)); qual = np.where(menor, B * n + A, qual); m1 = np.where(menor, D, m1)
    e = m2 - m1; pedra = np.clip(e / .16, 0, 1); pedra = pedra * pedra * (3 - 2 * pedra)
    cx = (gx + jit[..., 0]).ravel() / n; cy = (gy + jit[..., 1]).ravel() / n
    onda = np.sin(tau * cx) * .13; preta = (((cy + onda) * 2) % 1) < .42
    r = rng.random((n * n, 3)); clara = np.array([.74, .71, .64]) * (.80 + .28 * r[:, :1]) * (1 - r[:, 1:2] * np.array([0, .04, .12])); esc = np.array([.115, .118, .125]) * (.75 + .7 * r[:, :1])
    cor = np.where(preta[:, None], esc, clara).astype(np.float32)[qual]; g = ruido(N, N, [24, 9, 4], 9); g[:] = (g + g[::-1] + g[:, ::-1] + g[::-1, ::-1]) / 4
    cor *= (.72 + .55 * g)[..., None]; cor = cor * pedra[..., None] + np.array([.24, .215, .18]) * (1 - pedra[..., None])
    alt = pedra * (.8 + .35 * r[:, 2][qual]) + g * .35; gx_ = np.roll(alt, -1, 1) - np.roll(alt, 1, 1); gy_ = np.roll(alt, -1, 0) - np.roll(alt, 1, 0)
    nn = np.dstack([-gx_ * 2.2, gy_ * 2.2, np.ones_like(alt)]); nn /= np.linalg.norm(nn, axis=2, keepdims=True)
    Image.fromarray((np.clip(cor, 0, 1) * 255).astype(np.uint8)).save(f'{SAIDA}/ondas_diff.jpg', quality=93)
    Image.fromarray(((nn * .5 + .5) * 255).astype(np.uint8)).save(f'{SAIDA}/ondas_nor_gl.jpg', quality=94)
    Image.fromarray((np.dstack([.45 + .55 * pedra, .92 - .42 * pedra * (.6 + .8 * g), pedra * 0]).clip(0, 1) * 255).astype(np.uint8)).save(f'{SAIDA}/ondas_arm.jpg', quality=92)

pintar('chao_a', False, '123a86', '6f97cf', 'd99a2b'); pintar('chao_b', True, 'a8430f', 'e39a4e', '2a5aa0'); calcada()
