"""Acaba as falas: tomadas/<carta><n>.flac -> sons/falas/<carta><n>.ogg.

Aqui afina-se a personagem de cada voz (altura, entoação, corpo e vagar) e o volume.
Precisa de numpy, scipy, soundfile, pyworld (com setuptools < 81) e ffmpeg. Corre-se de qualquer pasta.
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
import pyworld as pw
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

AQUI = Path(__file__).parent
SAIDA = Path(__import__("os").environ.get("MB_FALAS", AQUI.parent.parent / "sons" / "falas"))
PAUSA = 0.32  # segundos: o máximo que uma fala pára entre duas frases
VOLUME = 0.19  # força média da voz; maior fala mais alto

# altura (1 = como foi gravada), entoação (mais de 1 exagera), corpo (menos de 1 = maior), vagar (mais de 1 = mais lento)
VOZ = {
    "craque": (1.10, 1.25, 1.03, 0.95),
    "padeira": (0.95, 1.20, 1.00, 1.00),
    "adamastor": (0.62, 1.00, 0.87, 1.00),
    "viriato": (0.90, 1.10, 0.98, 1.03),
    "fadista": (0.95, 1.15, 0.98, 0.97),
    "mister": (0.85, 1.15, 0.97, 0.95),
    "sebastiao": (1.05, 1.15, 1.00, 0.93),
    "caretos": (1.05, 1.20, 1.02, 1.00),
    "galo": (1.35, 1.35, 1.14, 0.98),
    "sardinhas": (1.12, 1.10, 1.10, 1.00),
    "eletrico": (0.95, 1.20, 1.00, 0.92),
    "caravela": (0.88, 1.20, 0.96, 0.95),
    "pastel": (0.98, 1.25, 0.96, 0.92),
    "francesinha": (0.92, 1.05, 0.98, 0.96),
    "zepovinho": (0.90, 1.30, 0.96, 1.00),
    "forcados": (0.98, 1.20, 1.00, 0.92),
    "varina": (1.02, 1.20, 1.02, 0.95),
    "queijo": (0.80, 1.20, 0.92, 0.97),
    "baleeiro": (0.85, 1.15, 0.96, 0.95),
    "afonso": (1.00, 1.15, 1.00, 1.00),
    "teresa": (1.00, 1.20, 1.00, 1.00),
}
ECO = {"adamastor": (0.20, 0.7, 5.0), "sebastiao": (0.10, 0.5, 8.0)}  # força, cauda em segundos, rapidez a morrer
CORO = {"sardinhas": [(1.0, 1.0, 0.0), (1.12, 1.03, 0.020), (0.90, 0.97, 0.035), (1.22, 1.05, 0.050)],
        "caretos": [(1.0, 1.0, 0.0), (0.86, 0.96, 0.025), (1.12, 1.03, 0.045)]}  # altura, corpo e atraso de cada um


def moldar(x, r, altura, entoacao, corpo, vagar):
    f, t = pw.harvest(x, r, f0_floor=60, f0_ceil=600)
    sp, ap = pw.cheaptrick(x, f, t, r), pw.d4c(x, f, t, r)
    com_voz = f > 0
    if com_voz.any():
        meio = np.exp(np.log(f[com_voz]).mean())
        f = np.where(com_voz, meio * altura * (np.maximum(f, 1) / meio) ** entoacao, 0.0)
    n = np.arange(sp.shape[1])
    sp = np.array([np.interp(n / corpo, n, s) for s in sp])
    ap = np.array([np.interp(n / corpo, n, s) for s in ap])
    return pw.synthesize(f, sp.copy(order="C"), ap.copy(order="C"), r, 5.0 * vagar)


def ecoar(y, r, forca, cauda, morre):
    n = int(r * 1.1)
    sala = np.random.default_rng(1).normal(size=n) * np.exp(-np.arange(n) / r * morre)
    sala = sosfilt(butter(2, 1800, fs=r, output="sos"), sala)
    y = np.pad(y, (0, int(r * cauda)))
    return y + forca * fftconvolve(y, sala / np.sqrt((sala ** 2).sum()))[: len(y)]


def aparar(y, r, folga=0.03):
    """Tira o silêncio das pontas: a fala tem de começar mal a carta entra.

    No início o limite é muito mais baixo: o R de "Roma" e o F de "Fujam" são fracos e perdiam-se.
    """
    forca = np.sqrt(np.convolve(y ** 2, np.ones(int(r * 0.02)) / int(r * 0.02), "same"))
    inicio = np.flatnonzero(forca > 0.005 * forca.max())[0]
    fim = np.flatnonzero(forca > 0.025 * forca.max())[-1]
    y = y[max(0, inicio - int(folga * r)): fim + int(0.06 * r)].copy()
    n = int(0.01 * r)
    y[:n] *= np.linspace(0, 1, n)
    y[-3 * n:] *= np.linspace(1, 0, 3 * n)
    return y


def encurtar(x, r, maximo=PAUSA):
    """Encurta as paragens a meio da fala: o programa de voz deixa cerca de um segundo em cada ponto final."""
    janela = int(r * 0.02)
    forca = np.sqrt(np.convolve(x ** 2, np.ones(janela) / janela, "same"))
    calado = np.concatenate(([0], (forca < 0.03 * forca.max()).astype(int), [0]))
    de, ate = np.flatnonzero(np.diff(calado) == 1), np.flatnonzero(np.diff(calado) == -1)
    n = int(0.01 * r)
    for a, b in reversed(list(zip(de, ate))):
        if a == 0 or b >= len(x) or b - a <= maximo * r:
            continue
        fica = int(maximo * r)
        antes, depois = x[: a + fica // 2].copy(), x[b - (fica - fica // 2):].copy()
        antes[-n:] *= np.linspace(1, 0, n)
        depois[:n] *= np.linspace(0, 1, n)
        x = np.concatenate((antes, depois))
    return x


def silencio(x, r, de, ate):
    """O ponto mais calado entre dois segundos: é aí que se corta."""
    forca = np.convolve(x ** 2, np.ones(int(r * 0.03)), "same")
    return int(de * r) + int(np.argmin(forca[int(de * r): int(ate * r)]))


def acabar(ficheiro, so=None, destino=None):
    """so: intervalo em segundos onde cortar, para ficar só com o fim da fala."""
    quem = ficheiro.stem.rstrip("0123456789")
    x, r = sf.read(ficheiro)
    if so:
        x = x[silencio(x, r, *so):]
    x = encurtar(x, r)
    altura, entoacao, corpo, vagar = VOZ[quem]
    partes = []
    for a, c, atraso in CORO.get(quem, [(1.0, 1.0, 0.0)]):
        partes.append(np.pad(moldar(x, r, altura * a, entoacao, corpo * c, vagar), (int(atraso * r), 0)))
    y = np.zeros(max(map(len, partes)))
    for i, parte in enumerate(partes):  # a primeira voz vai à frente, para se perceberem as palavras
        y[: len(parte)] += parte * (0.35 if i else 1.0)
    if quem in ECO:
        y = ecoar(y, r, *ECO[quem])
    y = aparar(y, r)
    fala = y[np.abs(y) > 0.03 * np.abs(y).max()]
    y = np.tanh(y / np.sqrt((fala ** 2).mean()) * VOLUME * 1.1) / 1.1
    destino = destino or SAIDA / (ficheiro.stem + ".ogg")
    dados = (np.clip(y, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(r), "-ac", "1", "-i", "-", "-ar", "44100",
                    *(["-c:a", "libvorbis", "-q:a", "5"] if destino.suffix == ".ogg" else ["-c:a", "pcm_s16le"]), str(destino)], input=dados, check=True)
    print(f"{ficheiro.stem}: {len(y) / r:.1f} s, pico {np.abs(y).max():.2f}")


if __name__ == "__main__":
    SAIDA.mkdir(parents=True, exist_ok=True)
    for f in sorted((AQUI / "tomadas").glob("*.flac")):  # com cartas a seguir ao nome, só faz essas
        if len(sys.argv) < 2 or f.stem.rstrip("0123456789") in sys.argv[1:]:
            acabar(f)
    if len(sys.argv) < 2 or "zepovinho" in sys.argv[1:]:  # o "Toma!" que se ouve em cada manguito
        acabar(AQUI / "tomadas" / "zepovinho1.flac", so=(0.75, 1.10), destino=SAIDA.parent / "toma.wav")
