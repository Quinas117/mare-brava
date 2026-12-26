"""Pinta o chão da arena do Douro: terreiro de xisto com a risca de cada equipa e um cacho de uvas a cal. Faz também o xisto dos muros e as lajes das pontes.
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
    """lajes de granito das pontes; repete a cada 4 m"""
    N = 1024; f, q = pedras(6, 6, N, .055, 5.0, 8, (.22, .78)); g = np.random.default_rng(9); r = g.random((36, 3)).astype(np.float32); n1 = sem_costura(N, [40, 16, 6, 3], 21); n2 = sem_costura(N, [260, 120], 22)
    tons = np.array([[.84, .77, .64], [.80, .745, .645], [.86, .78, .62], [.775, .735, .655], [.82, .735, .60]], np.float32); cor = tons[(r[:, 0] * 5).astype(int)][q] * (.90 + .16 * r[:, 1][q])[..., None]
    cor *= (.82 + .34 * n1)[..., None]; cor *= 1 - np.clip(n2 - .5, 0, 1)[..., None] * np.array([.2, .26, .36]); cor = cor * f[..., None] + np.array([.33, .27, .19]) * (1 - f[..., None])
    alt = f * (.8 + .25 * r[:, 2][q]) + n1 * .35; guardar('lajes', cor, relevo(alt, 1.8), .5 + .5 * f, .86 - .22 * f * (.6 + .6 * n1))

def parra(t, x, y, a, s, cor=190, nervo=20):
    """folha de videira de cinco pontas; (x, y) é o pé"""
    p = []
    for i in range(61):
        f = -math.pi + tau * i / 60; k = abs(math.cos(f * 2.5)) ** .55; r = s * (.36 + .30 * k + .10 * math.cos(f)) * (1 if abs(f) < 2.75 else .45) * (1 + .05 * math.cos(f * 21)); p.append((r * math.cos(f), r * math.sin(f)))
    c, q = math.cos(a), math.sin(a); T = lambda u, v: (x + (u + s * .32) * c - v * q, y + (u + s * .32) * q + v * c)
    t.o.polygon(px([T(*v) for v in p]), fill=0); t.d.polygon(px([T(*v) for v in p]), fill=cor); linha(t.d, [T(*v) for v in p], min(255, cor + 45), .012)
    for f, r in ((0, .62), (1.22, .50), (-1.22, .50), (2.35, .36), (-2.35, .36)): linha(t.d, [T(-s * .30, 0), T(r * s * math.cos(f), r * s * math.sin(f))], nervo, .016)
def cacho(t, x, y, a, s):
    """cacho de uvas a cair na direção a"""
    c, q = math.cos(a), math.sin(a)
    for i, n in enumerate((3, 4, 4, 3, 2, 1)):
        for k in range(n):
            u = s * (.10 + i * .155); v = s * .19 * (k - (n - 1) / 2); X, Y = x + u * c - v * q, y + u * q + v * c; r = s * .105
            disco(t.d, X, Y, r * 1.12, 255); disco(t.d, X, Y, r * .92, 205); disco(t.d, X - r * .3, Y - r * .3, r * .28, 10)
def terreiro():
    """lajeado grande de xisto do terreiro; repete a cada 7,5 x 7 m"""
    N = 2048; f, q = pedras(9, 14, N, .07, 4.0, 31, (.2, .8)); r = np.random.default_rng(4).random((126, 3)).astype(np.float32); n1 = sem_costura(N, [60, 24, 9, 4], 41)
    tons = np.array([[.37, .36, .36], [.45, .42, .39], [.33, .33, .34], [.50, .42, .33], [.42, .37, .32]], np.float32); cor = tons[(r[:, 0] * 5).astype(int)][q] * (.88 + .3 * r[:, 1][q])[..., None]
    cor *= (.72 + .55 * n1)[..., None]; cor = cor * f[..., None] + np.array([.16, .14, .11]) * (1 - f[..., None]); n = relevo(f * (.8 + .4 * r[:, 2][q]) + n1 * .5, 3.0)
    Image.fromarray(((n * .5 + .5) * 255).astype(np.uint8)).resize((1024, 1024)).save(f'{SAIDA}/terreiro_nor_gl.jpg', quality=93); return cor.astype(np.float32)

def pintar(nome, espelho, equipa, laje):
    """um lado do terreiro: xisto, risca da equipa a toda a volta, roda e cacho de uvas a cal"""
    w, h = W // 2, H // 2; e = S / 2; N = laje.shape[0]; ty, tx = np.mgrid[0:h, 0:w]; X, Y = (tx + .5) / e, (ty + .5) / e; n1 = ruido(w, h, [70, 30, 12, 5], 1)[..., None]; n2 = ruido(w, h, [420, 180, 70], 2)[..., None]
    lin = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255; mx = np.minimum(np.minimum(X, 15 - X), np.minimum(Y, 14 - Y)); roda = np.hypot(X - 10.35, Y - 7)
    f = laje[((Y / 7) % 1 * N).astype(int), ((X / 7.5) % 1 * N).astype(int)] * (1 - np.clip(n2 - .5, 0, 1) * .5)
    def risca(f, dist, a, b, cor, gasto=.35):
        k = np.clip(np.minimum(dist - a, b - dist) * e, 0, 1)[..., None]; return f * (1 - k) + lin(cor) * (1.15 - gasto + gasto * n1) * k
    for a, b, cor in ((.30, .50, equipa), (.24, .29, 'd8c8a0'), (.51, .56, 'd8c8a0')): f = risca(f, mx, a, b, cor)
    f = risca(f, roda, 2.62, 2.75, equipa, .4)
    t = Tinta(); s = 1.705; linha(t.d, [(10.35, 7 - s * .95), (10.4, 7 - s * .6)], 240, .08); parra(t, 10.33, 7 - s * .62, -2.6, s * .85, 215, 40); parra(t, 10.41, 7 - s * .62, -.5, s * .85, 200, 40); cacho(t, 10.35, 7 - s * .58, math.pi / 2, s * 1.6)
    c = np.asarray(t.cor.filter(ImageFilter.GaussianBlur(1.6)).resize((w, h), Image.BOX), np.float32)[..., None] / 255; c = np.clip(c * .5 * (.7 + .6 * n1), 0, 1); f = f * (1 - c) + lin('d9c9a2') * c
    im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)); im = im.transpose(Image.FLIP_LEFT_RIGHT) if espelho else im; im.save(f'{SAIDA}/{nome}.jpg', quality=92); print(nome, im.size)

if __name__ == '__main__':
    xisto(); lajes(); L = terreiro()
    pintar('chao_douro_a', False, '1f4f9e', L); pintar('chao_douro_b', True, 'c2551a', L)
