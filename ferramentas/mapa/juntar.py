# Junta tudo o que o jogo usa: o fundo, a folha com os recortes já à luz da cena, e as posições.
# Corre na pasta de trabalho: python3 juntar.py <pasta do jogo>
import cv2, json, sys, os
import numpy as np
JOGO = sys.argv[1]
m = json.load(open('mapa.json')); e = json.load(open('ecra.json'))
p = np.array(e['pontos'], np.float64); K = 2560 / e['larg']          # píxeis da imagem por ponto do ecrã de 1280
E = 1280 / e['larg']
H, _ = cv2.findHomography(p[:, :2], p[:, 2:] * K)
def onde(q):
    r = cv2.perspectiveTransform(np.float64([q]), H)[0]
    return r
erro = np.abs(onde(p[:, :2]) - p[:, 2:] * K).max()
cena = cv2.imread('cena.png').astype(np.float32) / 255
base = cv2.imread('base.png', -1).astype(np.float32) / 255
plano = cv2.warpPerspective(base, H, (2560, 1440), flags=cv2.INTER_AREA)
# a luz da cena, aprendida do próprio fundo: cor pintada + sítio -> cor no ecrã
def termos(cor, x, y):
    b, g, r = cor.T; x = x / 1280 - 1; y = y / 720 - 1; u = np.ones_like(b)
    c = [u, b, g, r, b*b, g*g, r*r, b*g, b*r, g*r, b**3, g**3, r**3]
    l = [u, x, y, x*x, y*y, x*y]
    return np.stack([a * d for a in c for d in l], 1)
sub = lambda a: cv2.GaussianBlur(a, (0, 0), 3)[::7, ::7]
Y, X = np.mgrid[0:1440:7, 0:2560:7].astype(np.float32)
pl, ce = sub(plano), sub(cena); ok = (pl[..., 3] > .999) & (X > 200) & (X < 2360) & (Y > 120) & (Y < 1340)
A = termos(pl[ok][:, :3], X[ok], Y[ok]); luz, *_ = np.linalg.lstsq(A, ce[ok], rcond=None)
res = np.abs(A @ luz - ce[ok])
print('desvio da folha %.2f px; da luz: média %.4f, 99 %% %.4f' % (erro, res.mean(), np.percentile(res, 99)))
def iluminar(im, x0, y0):
    h, w = im.shape[:2]; y, x = np.mgrid[y0:y0 + h, x0:x0 + w].astype(np.float32)
    im[..., :3] = (termos(im[..., :3].reshape(-1, 3), x.ravel(), y.ravel()) @ luz).reshape(h, w, 3).clip(0, 1)
    return im
pecas = {}
for r in m['recortes']:
    f = cv2.imread('rec/%s.png' % r['nome'], -1).astype(np.float32) / 255; h, w = f.shape[:2]
    q = onde([[r['x'] + a, r['y'] + b] for a, b in [(0, 0), (w, 0), (w, h), (0, h)]])
    x0, y0 = np.floor(q.min(0)).astype(int) - 2; x1, y1 = np.ceil(q.max(0)).astype(int) + 2
    f[..., :3] *= f[..., 3:]                                               # as bordas misturam-se sem halo escuro
    T = np.float64([[1, 0, -x0], [0, 1, -y0], [0, 0, 1]]) @ H @ np.float64([[1, 0, r['x']], [0, 1, r['y']], [0, 0, 1]])
    f = cv2.GaussianBlur(f, (0, 0), .45); g = cv2.warpPerspective(f, T, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR)
    a = g[..., 3:]; g[..., :3] = np.where(a > .004, g[..., :3] / np.maximum(a, .004), 0)
    pecas[r['nome']] = (iluminar(g, x0, y0), x0, y0)
# a caravela vem da cena, sobre preto e sobre branco
n, b = [cv2.imread('nau_%s.png' % k).astype(np.float32) / 255 for k in ('preto', 'branco')]
a = (1 - (b - n).mean(2) / (b - n).mean(2).max()).clip(0, 1); a[a < .02] = 0
ys, xs = np.where(a > .1); y0, y1, x0, x1 = ys.min() - 2, ys.max() + 3, xs.min() - 2, xs.max() + 3
a = a[y0:y1, x0:x1, None]; pecas['caravela'] = (np.dstack([np.where(a > .02, n[y0:y1, x0:x1] / np.maximum(a, .02), 0).clip(0, 1), a]), 0, 0)
# arrumação em prateleiras
L = 2048; x = y = alto = 0; lugar = {}
for nome, (im, _, _) in sorted(pecas.items(), key=lambda k: -k[1][0].shape[0]):
    h, w = im.shape[:2]
    if x + w + 4 > L: x = 0; y += alto + 4; alto = 0
    lugar[nome] = (x, y, w, h); x += w + 4; alto = max(alto, h)
T = (y + alto + 3) // 4 * 4; folha = np.zeros((T, L, 4), np.float32)
for nome, (x, y, w, h) in lugar.items(): folha[y:y + h, x:x + w] = pecas[nome][0]
cv2.imwrite(JOGO + '/realista/mapa_recortes.webp', (folha * 255).round().astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 101])
cv2.imwrite(JOGO + '/realista/mapa_fundo.webp', (cena * 255).round().astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 95])
# posições, em pontos do ecrã de 1280 por 720
v = lambda q: 'Vector2(%.1f, %.1f)' % tuple(np.array(q) * .5)
def peca(nome):
    if nome not in lugar: return None
    x, y, w, h = lugar[nome]; return '[Rect2(%d, %d, %d, %d), %s]' % (x, y, w, h, v(pecas[nome][1:]))
s = ['class_name MapaDados', 'extends RefCounted', '## Onde está cada coisa no mapa da campanha. Feito por ferramentas/mapa/juntar.py: não mexer à mão.',
     '## As posições são as do ecrã de 1280 por 720; os recortes, as da folha realista/mapa_recortes.webp, que tem o dobro do tamanho.', '',
     'const CARAVELA := Rect2(%d, %d, %d, %d)' % lugar['caravela'], '', '## Da mais ao fundo para a mais à frente. Cada recorte: o seu lugar na folha e o canto onde se põe.', 'const SITIOS := [']
for t in sorted(m['itens'], key=lambda t: t['l'][1]):
    c = ['"id": "%s"' % t['id'], '"tacas": %d' % t['tacas'], '"ponto": ' + v(onde([t['ponto']])[0]), '"letreiro": ' + v(onde([t['l'][:2]])[0])]
    if t['halo']:
        a, b = onde([t['halo'][:2], [t['halo'][0] + t['halo'][2], t['halo'][1]]]); c += ['"halo": ' + v(a), '"raio": %.1f' % (np.hypot(*(b - a)) / 2)]
    for k in ('fig', 'fita'):
        if peca(t['id'] + '_' + k + '_sim'): c += ['"%s_sim": ' % k + peca(t['id'] + '_' + k + '_sim'), '"%s_nao": ' % k + peca(t['id'] + '_' + k + '_nao')]
    s.append('\t{' + ', '.join(c) + '},')
s += [']', '', '## O caminho entre cada marco de taças e o seguinte.', 'const TROCOS := [']
ps = [t for t in m['itens'] if t['id'] not in ('serra', 'vulcao')]
for i, c in enumerate(m['caminho']):
    q = onde(c)[:: 2] if len(c) > 90 else onde(c)[::3]; q = np.vstack([q, onde(c[-1:])])
    s.append('\t{"de": %d, "ate": %d, "pontos": [%s]},' % (ps[i]['tacas'], ps[i + 1]['tacas'], ', '.join(v(k) for k in q)))
s.append(']')
open(JOGO + '/scripts/mapa_dados.gd', 'w').write('\n'.join(s) + '\n')
c = np.float32([[0x1a, 0x2a, 0xc2], [0x8a, 0xe0, 0xff], [0xc0, 0xf0, 0xff], [0x10, 0x20, 0x3a], [0x70, 0xd7, 0xff], [0x9a, 0xc7, 0xd8]]) / 255
print('cores', ['%02x%02x%02x' % tuple(int(k * 255) for k in q[::-1]) for q in (termos(c, np.full(6, 1500.), np.full(6, 700.)) @ luz).clip(0, 1)])
print('painel', [v(k) for k in onde([[225, 1080], [960, 1080], [225, 1700], [960, 1700], [592, 956]])], 'folha', T)
