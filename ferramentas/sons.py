"""Cria todos os sons e músicas do jogo por síntese. Não usa gravações nem músicas de terceiros.
Uso: python3 ferramentas/sons.py   (precisa de numpy e ffmpeg)"""
import os, subprocess, wave
import numpy as np

SR = 44100
PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sons')
rng = np.random.default_rng(7)

def tempo(d): return np.arange(int(SR * d)) / SR
def cai(d, k): return np.exp(-tempo(d) * k)
def ruido(d, baixo=0, alto=20000):
    n = int(SR * d); f = np.fft.rfft(rng.standard_normal(n)); q = np.fft.rfftfreq(n, 1 / SR)
    f *= 1 / (1 + (q / alto) ** 6) * (1 - 1 / (1 + (q / max(baixo, 1)) ** 4))
    x = np.fft.irfft(f, n); return x / np.max(np.abs(x))
def tom(f, d, k=8.0):
    f = np.broadcast_to(f, (int(SR * d),)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * cai(d, k)
def desce(a, b, d, v=18): return b + (a - b) * np.exp(-tempo(d) * v)
def juntar(*partes):  # (início em segundos, volume, som)
    n = max(int(i * SR) + len(x) for i, _, x in partes); y = np.zeros(n)
    for i, v, x in partes: a = int(i * SR); y[a:a + len(x)] += v * x
    return y
def corda(f, d, brilho=0.5, abafo=0.996):
    """Corda dedilhada (Karplus-Strong), calculada período a período."""
    N = max(2, int(SR / f)); n = int(SR * d)
    p = rng.uniform(-1, 1, N); p = brilho * p + (1 - brilho) * (p + np.roll(p, 1) + np.roll(p, 2)) / 3
    y = np.empty(n + N); y[:N] = p; i = N
    while i < n:
        q = abafo * 0.5 * (y[i - N:i] + np.concatenate(([y[i - N - 1] if i > N else y[i - 1]], y[i - N:i - 1])))
        y[i:i + N] = q[:len(y[i:i + N])]; i += N
    y = y[:n] - np.mean(y[:n]); sai = min(n, int(.03 * SR)); y[-sai:] *= np.linspace(1, 0, sai)
    return y
def loica(f, d=.25, k=26): return sum(a * tom(f * m, d, k * (1 + i * .4)) for i, (m, a) in enumerate([(1, 1), (2.76, .6), (5.4, .35), (8.9, .18)]))
def cacos(n, d, a=1500, b=5200):
    return juntar(*[(rng.uniform(0, d) ** 1.4 * d ** -.4, rng.uniform(.2, 1), loica(rng.uniform(a, b), .16, 45)) for _ in range(n)])
def tambor(v=1.0): return v * juntar((0, 1, tom(desce(150, 72, .35), .35, 11)), (0, .25, ruido(.08, 300, 3000) * cai(.08, 60)))
def aro(v=1.0): return v * ruido(.07, 1500, 6000) * cai(.07, 70)
def sino(f, d=1.8): return sum(a * tom(f * m, d, k) for m, a, k in [(.5, .5, 2), (1, 1, 2.5), (1.19, .5, 3.5), (1.5, .35, 4), (2, .5, 5), (2.74, .25, 7), (4.1, .12, 10)])

def gravar(nome, x, pico=.8):
    x = x / np.max(np.abs(x)) * pico; b = min(len(x), 200)
    x[:b // 4] *= np.linspace(0, 1, b // 4); x[-b:] *= np.linspace(1, 0, b)
    with wave.open(os.path.join(PASTA, nome + '.wav'), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())

def efeitos():
    gravar('remate', juntar((0, 1, tom(desce(230, 62, .28), .28, 14)), (0, .5, ruido(.05, 500, 5000) * cai(.05, 80))))
    gravar('remate_forte', juntar((0, 1, tom(desce(300, 48, .45), .45, 9)), (0, .7, ruido(.08, 300, 6000) * cai(.08, 45)), (.02, .3, ruido(.35, 700, 3000) * cai(.35, 9))))
    for i, f in enumerate([1900, 2350, 2800]): gravar(f'toque{i + 1}', loica(f, .2, 34), .55)
    gravar('partir', juntar((0, .7, ruido(.09, 900, 9000) * cai(.09, 40)), (0, 1, cacos(16, .3))), .7)
    gravar('torre_cai', juntar((0, 1.6, ruido(1.3, 25, 220) * cai(1.3, 3)), (0, .8, tom(desce(110, 35, 1.0, 5), 1.0, 4)), (.03, .8, cacos(60, 1.0, 900, 4200))), .9)
    gravar('canhao', juntar((0, 1, tom(desce(190, 55, .3), .3, 13)), (0, .5, ruido(.16, 120, 1400) * cai(.16, 24))), .6)
    gravar('pa', juntar((0, .5, ruido(.2, 300, 1600) * np.sin(np.pi * np.linspace(0, 1, int(SR * .2)))), (.13, 1, tom(desce(320, 130, .16), .16, 26)), (.13, .4, aro())))
    gravar('espada', juntar((0, .35, ruido(.14, 2500, 9000) * np.sin(np.pi * np.linspace(0, 1, int(SR * .14)))), (.09, 1, loica(1250, .4, 11)), (.09, .4, loica(1710, .3, 15))), .6)
    gravar('pau', juntar((0, 1, tom(desce(620, 380, .1), .1, 45)), (0, .5, aro())), .5)
    gravar('gigante', juntar((0, 1.2, tom(desce(95, 34, .7, 8), .7, 6)), (0, .7, ruido(.5, 30, 350) * cai(.5, 8)), (.05, .25, cacos(9, .3, 500, 1500))), .9)
    gravar('fado', juntar(*[(i * .035, .8, corda(f, .9, .7)) for i, f in enumerate([293.7, 349.2, 440, 587.3])]), .55)
    v = 1 + .02 * np.sign(np.sin(2 * np.pi * 28 * tempo(.42))); e = np.minimum(1, np.minimum(tempo(.42) * 60, (.42 - tempo(.42)) * 30))
    gravar('apito', (np.sin(2 * np.pi * np.cumsum(2350 * v) / SR) + .4 * np.sin(2 * np.pi * np.cumsum(2480 * v) / SR) + .15 * ruido(.42, 1500, 7000)) * e, .4)
    def canto(d, f0, f1, f2):
        t = np.linspace(0, 1, int(SR * d)); f = np.interp(t, [0, .3, 1], [f0, f1, f2]); fase = np.cumsum(f) / SR
        x = sum(np.sin(2 * np.pi * h * fase) * np.exp(-((h * f - 1500) / 900) ** 2) for h in range(1, 9)); return x * np.sin(np.pi * t) ** .5
    gravar('galo', juntar((0, .7, canto(.13, 520, 640, 560)), (.17, .7, canto(.12, 560, 700, 600)), (.32, .9, canto(.2, 640, 860, 760)), (.55, 1, canto(.62, 760, 900, 480))), .5)
    gravar('eletrico', juntar((0, 1, sino(1180, .7)), (.24, 1, sino(1180, .9)), (0, .7, ruido(1.4, 60, 420) * np.sin(np.pi * np.linspace(0, 1, int(SR * 1.4))) * (1 + .5 * np.sin(2 * np.pi * 13 * tempo(1.4))))), .6)
    gravar('cura', juntar(*[(i * .07, .8, tom(f, .7, 6) + .3 * tom(f * 2, .7, 9)) for i, f in enumerate([587, 740, 880, 1175, 1480])]), .5)
    gravar('carta', juntar((0, 1, loica(880, .16, 40)), (0, .8, tom(desce(240, 120, .12), .12, 32))), .55)
    gravar('erro', juntar((0, 1, tom(196, .12, 14)), (.11, 1, tom(147, .2, 12))), .45)
    gravar('clique', loica(1400, .08, 70), .35)
    onda = ruido(2.2, 150, 1500)
    t = np.linspace(0, 1, len(onda)); gravar('mare_sobe', onda * t ** 1.5 * (1 - t) ** .5, .5); gravar('mare_desce', onda * (1 - t) ** 1.7 * np.minimum(1, t * 12), .5)
    gravar('sino', juntar((0, 1, sino(392)), (.55, 1, sino(392)), (1.1, 1, sino(523, 2.2))), .75)
    gravar('acordar', juntar((0, 1, tambor()), (.18, 1, tambor()), (.36, 1.2, tambor()), (.36, .5, corda(146.8, 1.0, .8)), (.36, .5, corda(220, 1.0, .8))), .8)
    gravar('vitoria', juntar(*[(i * .13, .8, corda(f, 1.4, .8, .998)) for i, f in enumerate([293.7, 370, 440, 587.3, 740, 880])], *[(.8 + i * .02, .7, corda(f, 1.8, .7, .998)) for i, f in enumerate([293.7, 440, 587.3, 740])], (.8, .8, tambor())), .7)
    gravar('derrota', juntar(*[(i * .28, .8, corda(f, 1.6, .4, .997)) for i, f in enumerate([440, 392, 349.2, 293.7])], (1.12, .7, corda(146.8, 2, .4))), .6)

# ---- Música. Melodia e acompanhamento escritos de raiz para este jogo.
NOTAS = {n: i for i, n in enumerate(['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B'])}
def hz(n, sobe=0): return 440 * 2 ** ((NOTAS[n[:-1]] + 12 * int(n[-1]) + sobe - 57) / 12)
ACORDES = {'Dm': ['D3', 'A3', 'D4', 'F4'], 'Gm': ['G2', 'G3', 'Bb3', 'D4'], 'A7': ['A2', 'G3', 'C#4', 'E4'], 'F': ['F2', 'A3', 'C4', 'F4'], 'C7': ['C3', 'G3', 'Bb3', 'E4'], 'Bb': ['Bb2', 'F3', 'Bb3', 'D4']}
# cada compasso 6/8: acorde e notas com a duração em colcheias
A = [('Dm', 'A4 1 D5 2 E5 1 F5 2'), ('Dm', 'E5 1 F5 1 D5 1 A4 3'), ('Gm', 'Bb4 1 D5 2 G5 1 F5 2'), ('A7', 'E5 2 C#5 1 A4 3'),
     ('Dm', 'A4 1 D5 2 F5 1 A5 2'), ('Bb', 'Bb5 2 A5 1 F5 2 D5 1'), ('A7', 'E5 1 G5 1 E5 1 C#5 2 E5 1'), ('Dm', 'D5 5 - 1')]
B = [('F', 'C5 2 F5 1 A5 3'), ('C7', 'G5 1 A5 1 G5 1 E5 3'), ('F', 'F5 2 C5 1 A4 2 C5 1'), ('C7', 'E5 1 D5 1 C5 1 Bb4 3'),
     ('Gm', 'D5 2 Bb4 1 G4 2 Bb4 1'), ('Dm', 'A4 1 F5 2 E5 1 D5 2'), ('A7', 'C#5 1 E5 1 G5 1 Bb5 2 A5 1'), ('A7', 'G5 1 E5 1 C#5 1 A4 3')]

def musica(nome, forma, colcheia, sobe=0, bateria=1, terceiras=False, calmo=False):
    total = len(forma) * 8 * 6 * colcheia; n = int(total * SR); y = np.zeros((n + SR * 3, 2))
    def por(i, v, x, lado):  # lado: 0 esquerda, 1 direita
        a = int(i * SR) + int(rng.uniform(0, .006) * SR); y[a:a + len(x), 0] += v * x * (1 - lado) ** .5; y[a:a + len(x), 1] += v * x * lado ** .5
    c = 0
    for volta, parte in enumerate(forma):
        for acorde, linha in {'A': A, 'B': B}[parte]:
            ini = c * 6 * colcheia; ac = [hz(k, sobe) for k in ACORDES[acorde]]
            por(ini, .75, corda(ac[0], 6 * colcheia, .25, .997), .5)
            if calmo:
                for i, k in enumerate([1, 2, 3, 2, 1]): por(ini + (i + 1) * colcheia, .32, corda(ac[k], 1.1, .3, .996), .35)
            else:
                por(ini + 3 * colcheia, .5, corda(ac[1], 3 * colcheia, .25, .996), .5)
                for q in (1, 2, 4, 5):
                    for k in (1, 2, 3): por(ini + q * colcheia + k * .006, .2, corda(ac[k], .35, .5, .99), .3)
            t = 0; w = linha.split()
            for nota, dur in zip(w[::2], map(int, w[1::2])):
                if nota != '-':
                    d = min(2.0, dur * colcheia + .5); f = hz(nota, sobe)
                    # pares de cordas quase afinadas, com oitava, como na guitarra portuguesa
                    por(ini + t * colcheia, .5, corda(f, d, .85, .997), .62); por(ini + t * colcheia + .008, .4, corda(f * 1.0025, d, .85, .997), .75)
                    if not calmo: por(ini + t * colcheia + .004, .16, corda(f * 2, d * .7, .8, .995), .7)
                    if terceiras and volta >= len(forma) // 2: por(ini + t * colcheia + .01, .28, corda(f / 2, d, .7, .996), .25)
                t += dur
            if bateria:
                por(ini, .55, tambor(), .5); por(ini + 3 * colcheia, .38, tambor(), .5)
                for q in ((2, 5) if bateria == 1 else (1, 2, 4, 5)): por(ini + q * colcheia, .16, aro(), .55)
                if bateria == 2: por(ini + 4.5 * colcheia, .3, tambor(), .45)
            c += 1
    y[:SR * 3] += y[n:n + SR * 3]; y = y[:n]  # a cauda passa para o início, para o ciclo não se notar
    seco = y.copy()
    for atraso, v in ((.031, .22), (.053, .16), (.089, .1)): y += v * np.roll(seco[:, ::-1], int(atraso * SR), axis=0)
    y = np.tanh(y / np.max(np.abs(y)) * 1.5); y *= .75 / np.max(np.abs(y))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libvorbis', '-q:a', '4', os.path.join(PASTA, nome + '.ogg')], input=(y * 32767).astype('<i2').tobytes(), check=True)
    print(nome, round(total, 1), 's')

if __name__ == '__main__':
    os.makedirs(PASTA, exist_ok=True); efeitos()
    musica('musica_menu', 'AB', .27, bateria=0, calmo=True)
    musica('musica_partida', 'AABA', .172, terceiras=True)
    musica('musica_final', 'ABAB', .145, sobe=2, bateria=2, terceiras=True)
