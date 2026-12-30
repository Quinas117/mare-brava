"""Cria todos os sons e músicas do jogo a partir de gravações reais em domínio público (CC0).
As gravações estão em ferramentas/sons_fontes/ e a origem de cada uma em sons/LICENCAS.md.
A música foi escrita de raiz para este jogo; as gravações dão só os instrumentos, nota a nota.
Uso: python3 ferramentas/sons.py [efeitos|musica|ambiente|arenas]   (precisa de numpy e ffmpeg)"""
import glob, os, subprocess, sys, wave
import numpy as np

SR = 44100
AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = os.path.join(AQUI, 'sons_fontes')
PASTA = os.path.join(AQUI, '..', 'sons')
rng = np.random.default_rng(7)
_lidos = {}

def ler(nome):
    """Uma gravação em mono, a 44100 Hz, com o pico em 1."""
    if nome not in _lidos:
        f = glob.glob(os.path.join(FONTES, nome + '.*'))[0]
        r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        x = np.frombuffer(r, np.float32).astype(float); x = x - np.mean(x); _lidos[nome] = x / np.max(np.abs(x))
    return _lidos[nome]

def tempo(d): return np.arange(int(SR * d)) / SR
def ataque(x, limiar=.12):
    """Corta o silêncio antes do som, para tocar no instante do golpe."""
    return x[max(0, int(np.argmax(np.abs(x) > limiar * np.max(np.abs(x)))) - 60):]
def afinar(x, k):
    """Mais agudo e curto com k > 1, mais grave e longo com k < 1."""
    return x if k == 1 else np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x)
def pontas(x, entra=.001, sai=.05):
    x = x.copy(); a, b = min(len(x), max(2, int(entra * SR))), min(len(x), max(2, int(sai * SR)))
    x[:a] *= np.linspace(0, 1, a); x[-b:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, b)); return x
def rec(nome, k=1.0, ini=None, d=None, sai=.05, entra=.001):
    """Um pedaço de uma gravação. Sem 'ini', começa no ataque."""
    x = ler(nome); x = ataque(x) if ini is None else x[int(ini * SR):]
    x = afinar(x, k); x = x if d is None else x[:int(d * SR)]
    return pontas(x / np.max(np.abs(x)), entra, sai)
def filtro(x, baixo=0, alto=0):
    f = np.fft.rfft(x, len(x) + SR // 10); q = np.fft.rfftfreq(len(x) + SR // 10, 1 / SR)
    if alto: f /= np.sqrt(1 + (q / alto) ** 4)
    if baixo: f *= 1 - 1 / np.sqrt(1 + (q / baixo) ** 4)
    return np.fft.irfft(f, len(x) + SR // 10)[:len(x)]
def juntar(*partes):  # (início em segundos, volume, som)
    n = max(int(i * SR) + len(x) for i, _, x in partes); y = np.zeros(n)
    for i, v, x in partes: a = int(i * SR); y[a:a + len(x)] += v * x
    return y
def praca(x, d=.9, v=.18):
    """Eco curto de praça de pedra, para os sons grandes."""
    n = int(d * SR); r = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 6 / d); r = filtro(r, 200, 3500); r /= np.sqrt(np.sum(r ** 2))
    m = len(x) + n; y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(r, m), m); y[:len(x)] += x / v; return pontas(y * v, .001, .2)

def sonoridade(x):
    """Volume sentido, em decibéis: a janela de 100 ms mais forte, com o peso do ouvido (parecido com LUFS)."""
    m = len(x) + SR // 5; f = np.fft.rfft(x, m); q = np.fft.rfftfreq(m, 1 / SR)
    f *= (1 - 1 / np.sqrt(1 + (q / 80) ** 4)) * (1 + .58 / (1 + (1700 / np.maximum(q, 1)) ** 4)); y = np.fft.irfft(f, m) ** 2
    c = np.concatenate(([0], np.cumsum(y))); j = SR // 10; return 10 * np.log10(np.max(c[j:] - c[:-j]) / j + 1e-12)

def gravar(nome, x, nivel):
    """Grava com o volume sentido pedido; os picos que não cabem são arredondados, sem estalar."""
    x = pontas(x, .0005, .02)
    for _ in range(6):
        x = x * 10 ** ((nivel - sonoridade(x)) / 20); p = np.abs(x); x = np.where(p > .7, np.sign(x) * (.7 + .24 * np.tanh((p - .7) / .24)), x)
    with wave.open(os.path.join(PASTA, nome + '.wav'), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())

# ---- Instrumentos: guitarra de cordas de aço (melodia) e viola de nylon (acompanhamento), gravadas nota a nota.
NOTAS = {n: i for i, n in enumerate(['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B'])}
FICHA = ['C', 'Cs', 'D', 'Ds', 'E', 'F', 'Fs', 'G', 'Gs', 'A', 'As', 'B']
def num(n, sobe=0): return NOTAS[n[:-1]] + 12 * (int(n[-1]) + 1) + sobe
_cordas = {}
def desvio(x, m):
    """Quantos cêntimos a gravação está fora da nota m (a viola gravada está uns 20 abaixo da guitarra)."""
    p = SR / (440 * 2 ** ((m - 69) / 12)); y = x[4000:4000 + 32768]; r = np.fft.irfft(np.abs(np.fft.rfft(y * np.hanning(len(y)), 131072)) ** 2)
    n = max(1, int(1500 / p)); a, b = int(n * p * .97), int(n * p * 1.03) + 2; k = a + int(np.argmax(r[a:b])); e, c, d = r[k - 1:k + 2]
    return float(np.clip(1200 * np.log2(n * p / (k + (e - d) / (2 * (e - 2 * c + d)))), -40, 40))
def corda(m, d, tipo='aco', k=1.0):
    if (tipo, m) not in _cordas:
        # a gravação mais próxima; se faltar a nota, afina a do lado
        for dif in (0, 1, -1, 2, -2, 3, -3, 5, -5, 12, -12):
            nome = f'{tipo}_{FICHA[(m + dif) % 12]}{(m + dif) // 12 - 1}'
            if glob.glob(os.path.join(FONTES, nome + '.*')): break
        else: raise SystemExit(f'falta a nota {tipo} {m}')
        x = ataque(ler(nome), .06); _cordas[tipo, m] = afinar(x, 2 ** (-dif / 12 - desvio(x, m + dif) / 1200))
    x = _cordas[tipo, m][:int(d * SR * 1.02) + 2]; x = afinar(x, k)
    return pontas(x, .001, min(.12, d / 3))
def rasgado(notas, d, tipo='aco', passo=.03, v=1.0):
    return juntar(*[(i * passo, v, corda(num(n), d, tipo)) for i, n in enumerate(notas)])
def adufe(v=1.0): return v * rec('adufe', 1, d=.7, sai=.4)
def bombo(v=1.0): return v * rec('bombo', 1, d=1.1, sai=.6)

def efeitos():
    for i, (a, b, k) in enumerate([('murro1', 'macio1', 1.12), ('murro2', 'macio2', 1.06), ('murro1', 'macio2', 1.2)]):
        gravar(f'remate{i + 1}', juntar((0, 1, rec(a, k, d=.3, sai=.15)), (0, .6, rec(b, 1.3, d=.25, sai=.15)), (0, .22, rec('bola', 1.1, ini=.775, d=.14)), (0, .3, rec('leve', 1, d=.1))), -17)
    for i, k in enumerate([.92, .86]):
        gravar(f'remate_forte{i + 1}', juntar((0, 1, rec('murro2', k, d=.5, sai=.3)), (0, .8, rec('baque', 1, d=.34)), (0, .3, rec('bola', .95, ini=.775, d=.16)), (.02, .3, rec('espada_ar', .7, d=.4, sai=.3))), -13)
    for i, (a, k) in enumerate([('leve', 1), ('leve', .86), ('macio1', 1.4), ('macio2', 1.5)]): gravar(f'toque{i + 1}', filtro(rec(a, k, d=.16, sai=.1), 90), -27)
    for i, (c, k, m) in enumerate([('taca1', 1, 'murro2'), ('taca2', .95, 'murro1'), ('prato1', .9, 'murro2')]):
        gravar(f'partir{i + 1}', juntar((0, .8, rec(c, k, d=.7, sai=.3)), (.03, .5, rec('garrafa', 1.05 - i * .1, d=.8, sai=.5)), (0, .4, rec(m, 1, d=.3, sai=.15)), (.12, .3, rec('chavenas', .9 + i * .1, d=.6, sai=.3))), -21)
    for i, c in enumerate(['corpo1', 'corpo2', 'corpo3']): gravar(f'cair{i + 1}', juntar((0, 1, rec(c, 1, d=1.1, sai=.5)), (.02, .25, rec('macio1', .9, d=.4, sai=.2))), -20)
    for i, k in enumerate([1, .9]):
        gravar(f'torre_cai{i + 1}', praca(juntar((0, 1, rec('canhao2', .6 * k, d=1.6, sai=1)), (0, .8, rec('baque', .7, d=.5)), (.05, .9, rec('derrocada', .75 * k, d=1.6, sai=.6)), (.2, .7, rec('pedras1', .8 * k, d=1)), (.45, .6, rec('pedras3', .75, d=.9)),
            (.75, .45, rec('pedras2', .7 * k)), (1.0, .35, rec('pedras1', .95, d=.8)), (1.35, .22, rec('pedras3', 1.05, d=.6))), 1.3, .3), -11)
    for i, (c, k) in enumerate([('canhao2', 1), ('canhao4', .95), ('canhao5', .9)]): gravar(f'canhao{i + 1}', praca(juntar((0, 1, rec(c, k, d=.8, sai=.5)), (0, .35, rec('baque', 1.1, d=.3))), .7, .3), -25)
    for i, (m, k) in enumerate([('tabua', 1), ('tabua', .9), ('madeira3', .75)]): gravar(f'pa{i + 1}', juntar((0, .8, rec(m, k, d=.45, sai=.25)), (0, .8, rec('murro1', .95 + i * .06, d=.3, sai=.15)), (0, .2, rec('tacho', 1 + i * .07, d=.35, sai=.25))), -18)
    for i, k in enumerate([1, 1.08, .93]): gravar(f'espada{i + 1}', juntar((0, .9, rec('espada', k, d=.9, sai=.6)), (0, .35, rec('espadas', k, ini=.09, d=.3, sai=.2)), (0, .3, rec('espada_ar', 1.1, d=.25, sai=.15))), -20)
    for i, m in enumerate(['madeira1', 'madeira2', 'madeira3']): gravar(f'pau{i + 1}', juntar((0, 1, rec(m, 1, d=.3, sai=.15)), (0, .35, rec('macio2', 1.2, d=.2))), -24)
    for i, m in enumerate(['madeira2', 'madeira3', 'madeira1']):  # os Caretos trazem chocalhos à cintura
        gravar(f'chocalho{i + 1}', juntar((0, .8, rec(m, .95, d=.3, sai=.15)), (.01, .4, rec('chocalho1', .72 + i * .05, d=.35, sai=.25)), (.09, .28, rec('chocalho2', .9 - i * .06, d=.35, sai=.25)), (.17, .16, rec('chocalho1', .84, d=.3, sai=.2))), -22)
    for i, k in enumerate([1, .9]): gravar(f'gigante{i + 1}', praca(juntar((0, 1, rec('baque', .55 * k, d=.7, sai=.3)), (0, .8, bombo()), (.02, .6, rec('pedras1', .7 * k, d=.9)), (0, .45, rec('rugido', .6 * k, d=1, sai=.5))), .8, .4), -14)
    for i, m in enumerate(['palmada1', 'palmada2', 'palmada3']): gravar(f'peixe{i + 1}', juntar((0, 1, rec(m, 1.15, d=.3, sai=.2)), (0, .4, rec('macio1', 1.5, d=.15))), -24)
    for i, n in enumerate([['D4', 'F4', 'A4', 'D5'], ['A3', 'E4', 'G4', 'C#5'], ['G3', 'D4', 'Bb4', 'D5']]): gravar(f'fado{i + 1}', rasgado(n, 1.0, passo=.028), -22)
    # o apito é o único som feito por síntese: não encontrámos um apito de árbitro gravado em domínio público
    t = tempo(.42); v = 1 + .02 * np.sign(np.sin(2 * np.pi * 28 * t)); e = np.minimum(1, np.minimum(t * 60, (.42 - t) * 30))
    gravar('apito', praca((np.sin(2 * np.pi * np.cumsum(2350 * v) / SR) + .4 * np.sin(2 * np.pi * np.cumsum(2480 * v) / SR) + .15 * filtro(rng.standard_normal(len(t)), 1500, 7000)) * e, .5, .4), -25)
    gravar('galo', rec('galo', 1, ini=0, d=1.95, sai=.15), -18)
    n = tempo(2.6); rodas = rec('eletrico', 1.1, ini=4.4, d=2.6, entra=.15, sai=1.1)
    gravar('eletrico', juntar((0, .8, rodas), (0, .7, rec('sino_barco', 1.9, d=.9, sai=.7)), (.22, .7, rec('sino_barco', 1.9, d=1.3, sai=1))), -16)
    gravar('cura', juntar((0, .35, rec('prato2', 1.2, d=.5, sai=.3)), *[(.04 + i * .07, .8, corda(num(x), 1.2, 'nylon')) for i, x in enumerate(['D4', 'A4', 'D5', 'F#5', 'A5'])]), -20)
    for i, (c, k) in enumerate([('carta1', 1), ('carta3', 1), ('carta1', 1.12)]): gravar(f'carta{i + 1}', juntar((0, 1, rec(c, k, d=.4, sai=.2)), (.01, .45, rec('macio2', .9, d=.35, sai=.2))), -22)
    gravar('erro', juntar((0, 1, rec('madeira1', .7, d=.2, sai=.1)), (.11, 1, rec('madeira1', .55, d=.28, sai=.15))), -25)
    for i, k in enumerate([1.5, 1.6]): gravar(f'clique{i + 1}', rec('madeira2', k, d=.09, sai=.06), -28)
    onda = rec('onda', 1, ini=13.6, d=4.2, entra=1.1, sai=2.2); lapa = rec('margem', 1, ini=6.5, d=3.6, entra=.3, sai=2.2)
    gravar('mare_sobe', juntar((0, 1, onda), (.7, .5, rec('chape1', .8, d=1.3, sai=.7))), -18)
    gravar('mare_desce', filtro(juntar((0, 1, lapa), (0, .5, rec('chape2', .7, d=1, sai=.6))), 0, 5000), -21)
    gravar('sino', juntar((0, 1, rec('sino_igreja', 1, d=2.6, sai=1.6)), (.95, 1, rec('sino_igreja', 1, d=2.9, sai=1.8))), -17)
    gravar('acordar', praca(juntar((0, .8, bombo()), (.2, .8, bombo()), (.4, 1, bombo()), (.4, .5, adufe()), (.4, .5, rasgado(['D3', 'A3', 'D4'], 1.6, passo=.015))), 1, .4), -15)
    palmas = rec('festa', 1, ini=.1, d=5.2, entra=.4, sai=2.6)
    gravar('vitoria', juntar(*[(i * .13, .7, corda(num(x), 1.6)) for i, x in enumerate(['D4', 'F#4', 'A4', 'D5', 'F#5', 'A5'])], (.82, .6, rasgado(['D3', 'A3', 'D4', 'F#4', 'D5'], 2.8, passo=.018)), (.82, .9, bombo()), (.82, .5, adufe()), (.5, .8, palmas)), -15)
    gravar('derrota', juntar(*[(i * .32, .8, corda(num(x), 2, 'nylon')) for i, x in enumerate(['A4', 'G4', 'F4', 'D4'])], (1.28, .7, rasgado(['D3', 'A3', 'F4'], 2.6, 'nylon', .05))), -19)
    gravar('gaivota1', rec('gaivota', 1, ini=3.2, d=3.6, entra=.5, sai=1.6), -27); gravar('gaivota2', rec('gaivota', .94, ini=7.2, d=3.4, entra=.4, sai=1.8), -27)
    # Francesinha: o prato bate, o molho espalha-se e fica a fritar (espuma do mar só com os agudos e muitos estalidos)
    frita = filtro(rec('margem', 1.5, ini=6.5, d=3.3, entra=.15, sai=1.6), 3200, 12000)
    gravar('molho', juntar((0, .7, rec('prato1', .8, d=.5, sai=.3)), (0, .6, rec('murro2', .8, d=.4, sai=.2)), (.02, 1, rec('chape1', .75, d=1, sai=.5)), (.05, 3, frita),
        *[(float(a), float(rng.uniform(.03, .16)) * (1 - a / 3.4), filtro(rec('leve', float(rng.uniform(2.2, 3.4)), d=.03, sai=.02), 1800, 12000)) for a in np.sort(rng.uniform(.1, 3.1, 90))]), -18)
    # nevoeiro: uma onda do mar abafada e o ar a passar
    gravar('nevoa', juntar((0, 1, filtro(rec('onda', .8, ini=13.6, d=1.5, entra=.25, sai=.9), 120, 1400)), (.05, .5, rec('espada_ar', .45, d=1.0, entra=.1, sai=.6))), -23)
    # Queijo da Serra: madeira e pedra a rolar, com um baque em cada volta e o creme a colar-se ao chão
    rola = filtro(rec('derrocada', .55, d=1.7, entra=.08, sai=.7), 0, 900)
    gravar('queijo', juntar((0, .8, rola), (0, .8, rec('baque', .8, d=.4, sai=.2)), *[(.3 + i * .3, .45 - i * .07, rec('macio1', .7 + i * .04, d=.3, sai=.2)) for i in range(4)], *[(.15 + i * .3, .16, rec('chape2', 1.3 + i * .08, d=.35, sai=.25)) for i in range(4)]), -18)
    # Baleeiro: o arpão acerta e a corda estica
    gravar('arpao', juntar((0, 1, rec('murro1', 1, d=.3, sai=.15)), (0, .5, rec('espada', .8, d=.5, sai=.35)), (0, .5, rec('espada_ar', .9, d=.4, sai=.3)), *[(.10 + i * .055, .30 - i * .02, rec('madeira1', 1.5 + i * .07, d=.06, sai=.05)) for i in range(9)], (.05, .35, filtro(rec('espada_ar', .45, d=.7, sai=.4), 0, 2500))), -18)
    # Zé Povinho: uma bofetada de mão aberta. Forcados: um encontrão de corpo, mais fundo e abafado
    for i, (m, k) in enumerate([('palmada1', .82), ('palmada3', .78), ('palmada2', .86)]): gravar(f'bofetada{i + 1}', juntar((0, 1, rec(m, k, d=.3, sai=.18)), (0, .55, rec('murro1', .95 + i * .05, d=.25, sai=.15))), -21)
    for i, (c, k) in enumerate([('corpo1', 1.25), ('corpo3', 1.2), ('corpo2', 1.3)]): gravar(f'encontrao{i + 1}', juntar((0, .8, filtro(rec(c, k, d=.32, sai=.2), 0, 2600)), (0, 1, rec('murro2', .74 + i * .05, d=.3, sai=.18)), (0, .4, rec('macio1', .8, d=.25, sai=.15))), -22)

def ogg(nome, y, q):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libvorbis', '-q:a', str(q), os.path.join(PASTA, nome + '.ogg')], input=(np.clip(y, -1, 1) * 32767).astype('<i2').tobytes(), check=True)
    print(nome, round(len(y) / SR, 1), 's')

def ambiente():
    """Mar calmo em ciclo: o fim funde-se com o princípio, e cada lado ouve um momento diferente."""
    d, f = 24, 3
    def ciclo(nome, ini, dur):
        n, m = int(dur * SR), int(f * SR); x = ler(nome); x = np.roll(x, -int(ini * SR)) if len(x) < int((ini + dur + f) * SR) else x[int(ini * SR):]
        r = np.sqrt(np.linspace(0, 1, m)); y = x[:n].copy(); y[:m] = y[:m] * r + x[n:n + m] * r[::-1]; return y / np.sqrt(np.mean(y ** 2))
    n = int(d * SR); praia = ciclo('onda', 0, d)
    perto = np.tile(ciclo('margem', 0, 16), 3)[:2 * n]  # 16 e 24 s: junta-se ao mar em 48 s
    praia = np.tile(praia, 2); y = np.stack([praia + .6 * perto, np.roll(praia, 11 * SR) + .6 * np.roll(perto, 7 * SR)], 1)
    y = np.stack([filtro(np.tile(c, 3), 150)[2 * n:4 * n] for c in y.T], 1)  # sem o ronco do vento no microfone
    p = np.sqrt(np.mean(y ** 2)); y = np.tanh(y / p * .06 * 1.6) / 1.6; ogg('ambiente', y, 2)

def _ruido_em_ciclo(d, baixo, alto):
    """Ruído que se repete sem costura: as frequências cabem todas certas no ciclo."""
    n = int(d * SR); f = np.fft.rfft(rng.standard_normal(n)); q = np.fft.rfftfreq(n, 1 / SR); f *= (1 - 1 / np.sqrt(1 + (q / baixo) ** 4)) / np.sqrt(1 + (q / alto) ** 4); y = np.fft.irfft(f, n); return y / np.sqrt(np.mean(y ** 2))
def _onda_lenta(d, voltas):
    """Sobe e desce devagar, de 0 a 1, e acaba como começou."""
    t = tempo(d) / d; y = sum(np.sin(2 * np.pi * (v * t + rng.random())) / (i + 1) ** .5 for i, v in enumerate(voltas)); return (y - y.min()) / (y.max() - y.min())
def _por_em_roda(y, i, v, x, lado):
    a = (int(i * SR) + np.arange(len(x))) % len(y); y[a, 0] += v * x * (1 - lado) ** .5; y[a, 1] += v * x * lado ** .5
def _ambiente(nome, y):
    p = np.sqrt(np.mean(y ** 2)); ogg(nome, np.tanh(y / p * .06 * 1.6) / 1.6, 2)

def serra(d=40):
    """Vento da serra, por síntese, com rajadas a assobiar, e chocalhos do rebanho ao longe."""
    y = np.zeros((int(d * SR), 2)); raj = _onda_lenta(d, (2, 3, 5, 9))
    for c in (0, 1):
        r2 = np.roll(raj, int((.0, .35)[c] * SR)); y[:, c] = _ruido_em_ciclo(d, 90, 420) * (.35 + .65 * r2) + _ruido_em_ciclo(d, 500, 900) * .30 * r2 ** 2 + _ruido_em_ciclo(d, 1100, 1300) * .10 * r2 ** 4
    for k in range(9):
        t = d * (k + rng.uniform(.1, .7)) / 9; lado = rng.uniform(.15, .85)
        for j in range(rng.integers(2, 5)): _por_em_roda(y, t + j * rng.uniform(.28, .5), rng.uniform(.25, .5), filtro(rec('chocalho%d' % rng.integers(1, 3), rng.uniform(.9, 1.25), d=.7, sai=.4), 300, 2600), lado)
    _ambiente('ambiente_serra', y)

def vulcao(d=40):
    """Lava, por síntese: ronco fundo, bolhas grossas a rebentar e o sopro das fumarolas."""
    y = np.zeros((int(d * SR), 2)); o = _onda_lenta(d, (1, 3, 4)); s = _onda_lenta(d, (2, 5, 7))
    for c in (0, 1): y[:, c] = _ruido_em_ciclo(d, 45, 130) * (.7 + .5 * o) + _ruido_em_ciclo(d, 1500, 3200) * .10 * (.3 + s)
    for k in range(int(d * 5)):  # cada bolha sobe de tom ao abrir e acaba num estalo mole
        L = rng.uniform(.09, .26); t = tempo(L); f = rng.uniform(65, 190); b = np.sin(2 * np.pi * (f * t + f * 1.1 * t ** 2 / L / 2)) * np.sin(np.pi * t / L) ** .7
        e = filtro(rng.standard_normal(int(.05 * SR)), 200, 1100) * np.exp(-tempo(.05) * 70); _por_em_roda(y, rng.uniform(0, d), rng.uniform(.4, 1.7) , juntar((0, 1, b), (L * .85, .7, e)), rng.uniform(.1, .9))
    for k in range(4): _por_em_roda(y, d * (k + rng.random()) / 4, .8, filtro(rec('derrocada', .55, d=2.6, sai=1.8, entra=.5), 40, 500), rng.uniform(.2, .8))
    _ambiente('ambiente_vulcao', y)

# ---- Música. Melodia e acompanhamento escritos de raiz para este jogo.
ACORDES = {'Dm': ['D3', 'A3', 'D4', 'F4'], 'Gm': ['G2', 'G3', 'Bb3', 'D4'], 'A7': ['A2', 'G3', 'C#4', 'E4'], 'F': ['F2', 'A3', 'C4', 'F4'], 'C7': ['C3', 'G3', 'Bb3', 'E4'], 'Bb': ['Bb2', 'F3', 'Bb3', 'D4']}
# cada compasso 6/8: acorde e notas com a duração em colcheias
A = [('Dm', 'A4 1 D5 2 E5 1 F5 2'), ('Dm', 'E5 1 F5 1 D5 1 A4 3'), ('Gm', 'Bb4 1 D5 2 G5 1 F5 2'), ('A7', 'E5 2 C#5 1 A4 3'),
     ('Dm', 'A4 1 D5 2 F5 1 A5 2'), ('Bb', 'Bb5 2 A5 1 F5 2 D5 1'), ('A7', 'E5 1 G5 1 E5 1 C#5 2 E5 1'), ('Dm', 'D5 5 - 1')]
B = [('F', 'C5 2 F5 1 A5 3'), ('C7', 'G5 1 A5 1 G5 1 E5 3'), ('F', 'F5 2 C5 1 A4 2 C5 1'), ('C7', 'E5 1 D5 1 C5 1 Bb4 3'),
     ('Gm', 'D5 2 Bb4 1 G4 2 Bb4 1'), ('Dm', 'A4 1 F5 2 E5 1 D5 2'), ('A7', 'C#5 1 E5 1 G5 1 Bb5 2 A5 1'), ('A7', 'G5 1 E5 1 C#5 1 A4 3')]

def musica(nome, forma, colcheia, sobe=0, bateria=1, terceiras=False, calmo=False):
    total = len(forma) * 8 * 6 * colcheia; n = int(total * SR); y = np.zeros((n + SR * 3, 2))
    def por(i, v, x, lado):  # lado: 0 esquerda, 1 direita; cada nota sai com tempo e força um pouco diferentes
        a = int((i + rng.uniform(0, .008)) * SR); v *= rng.uniform(.88, 1.08); y[a:a + len(x), 0] += v * x * (1 - lado) ** .5; y[a:a + len(x), 1] += v * x * lado ** .5
    c = 0
    for volta, parte in enumerate(forma):
        for acorde, linha in {'A': A, 'B': B}[parte]:
            ini = c * 6 * colcheia; ac = [num(k, sobe) for k in ACORDES[acorde]]
            por(ini, .8, corda(ac[0], min(2.8, 6 * colcheia), 'nylon'), .5)
            if calmo:
                for i, k in enumerate([1, 2, 3, 2, 1]): por(ini + (i + 1) * colcheia, .4, corda(ac[k], 1.3, 'nylon'), .35)
            else:
                por(ini + 3 * colcheia, .55, corda(ac[1], 3 * colcheia, 'nylon'), .5)
                for q in (1, 2, 4, 5):
                    for k in (1, 2, 3): por(ini + q * colcheia + k * .008, .24, corda(ac[k], .32, 'nylon'), .3)
            t = 0; w = linha.split()
            for nota, dur in zip(w[::2], map(int, w[1::2])):
                if nota != '-':
                    d = min(2.2, dur * colcheia + .5); m = num(nota, sobe)
                    # pares de cordas quase afinadas, com oitava, como na guitarra portuguesa
                    por(ini + t * colcheia, .5, corda(m, d), .6); por(ini + t * colcheia + .012, .38, corda(m, d, k=1.003), .75)
                    if not calmo and m <= 72: por(ini + t * colcheia + .006, .14, corda(m + 12, d * .7), .7)
                    if terceiras and volta >= len(forma) // 2: por(ini + t * colcheia + .01, .34, corda(m - 12, d), .25)
                t += dur
            if bateria:
                por(ini, .5, bombo(), .5); por(ini + 3 * colcheia, .36, adufe(), .5)
                for q in ((2, 5) if bateria == 1 else (1, 2, 4, 5)): por(ini + q * colcheia, .17, rec('aro', 1, d=.2, sai=.1), .58)
                if bateria == 2: por(ini + 4.5 * colcheia, .3, bombo(), .45)
            c += 1
    y[:SR * 3] += y[n:n + SR * 3]; y = y[:n]  # a cauda passa para o início, para o ciclo não se notar
    seco = y.copy()
    for atraso, v in ((.031, .16), (.053, .12), (.089, .08), (.131, .05)): y += v * np.roll(seco[:, ::-1], int(atraso * SR), axis=0)
    y = y / np.sqrt(np.mean(y ** 2)) * .13; p = np.abs(y); y = np.where(p > .6, np.sign(y) * (.6 + .3 * np.tanh((p - .6) / .3)), y)
    ogg(nome, y, 4)

if __name__ == '__main__':
    fazer = sys.argv[1:] or ['efeitos', 'ambiente', 'musica']
    if 'efeitos' in fazer: efeitos()
    if 'ambiente' in fazer: ambiente(); serra(); vulcao()
    if 'arenas' in fazer: serra(); vulcao()
    if 'musica' in fazer:
        musica('musica_menu', 'AB', .27, bateria=0, calmo=True)
        musica('musica_partida', 'AABA', .172, terceiras=True)
        musica('musica_final', 'ABAB', .145, sobe=2, bateria=2, terceiras=True)
