"""Prepara uma versão nova para a pasta fixa do jogo no PC, só com o que mudou.

Uso: python3 preparar.py ANTIGO.exe NOVO.exe PASTA_DE_SAIDA
     python3 preparar.py - NOVO.exe PASTA_DE_SAIDA     (envio completo)

Cria PASTA_DE_SAIDA/receita.json e partes de 20 MB (parte-000, parte-001, ...).
Junta também o aplicar.py, que é quem monta o jogo no PC.
"""
import hashlib
import json
import os
import shutil
import struct
import sys
import zlib

BLOCO = 64 * 1024
PARTE = 20 * 1024 * 1024


def ler_pacote(dados):
    """Onde começa o pacote do Godot dentro do .exe e que ficheiros traz."""
    tamanho, marca = struct.unpack("<Q4s", dados[-12:])
    if marca != b"GDPC":
        raise SystemExit("O .exe não traz o pacote do Godot lá dentro.")
    inicio = len(dados) - 12 - tamanho
    versao = struct.unpack("<I", dados[inicio + 4:inicio + 8])[0]
    if versao != 4:
        raise SystemExit(f"Formato de pacote {versao} desconhecido: rever o preparar.py.")
    _, base, indice = struct.unpack("<IQQ", dados[inicio + 20:inicio + 40])
    p = inicio + indice
    quantos = struct.unpack("<I", dados[p:p + 4])[0]
    p += 4
    ficheiros = []
    for _ in range(quantos):
        n = struct.unpack("<I", dados[p:p + 4])[0]
        p += 4 + n
        onde, tam = struct.unpack("<QQ", dados[p:p + 16])
        p += 16 + 16 + 4
        if tam:
            ficheiros.append((inicio + base + onde, tam))
    return inicio, sorted(ficheiros)


def resumo(dados):
    return hashlib.sha256(dados).hexdigest()


def comparar(antigo, novo):
    """Lista de passos: ["c", posição, tamanho] copia do antigo, ["n", tamanho] é novo."""
    if not antigo:
        return [["n", 0, len(novo)]]
    inicio_a, fich_a = ler_pacote(antigo)
    inicio_n, fich_n = ler_pacote(novo)
    conhecidos = {resumo(antigo[o:o + t]): o for o, t in fich_a}
    passos = []

    def juntar(tipo, onde, tam):
        if passos and passos[-1][0] == tipo and passos[-1][1] + passos[-1][2] == onde:
            passos[-1][2] += tam
        elif tam:
            passos.append([tipo, onde, tam])

    # O motor do Godot, antes do pacote, fica sempre no mesmo sítio.
    for p in range(0, inicio_n, BLOCO):
        fim = min(p + BLOCO, inicio_n)
        igual = fim <= inicio_a and antigo[p:fim] == novo[p:fim]
        juntar("c" if igual else "n", p, fim - p)
    p = inicio_n
    for onde, tam in fich_n:
        if onde < p:
            continue
        juntar("n", p, onde - p)
        velho = conhecidos.get(resumo(novo[onde:onde + tam]))
        if velho is None:
            juntar("n", onde, tam)
        else:
            juntar("c", velho, tam)
        p = onde + tam
    juntar("n", p, len(novo) - p)
    return passos


def principal(caminho_antigo, caminho_novo, saida):
    antigo = b"" if caminho_antigo == "-" else open(caminho_antigo, "rb").read()
    novo = open(caminho_novo, "rb").read()
    passos = comparar(antigo, novo)
    os.makedirs(saida, exist_ok=True)
    if os.listdir(saida):
        raise SystemExit("A pasta de saída tem de estar vazia.")
    compressor = zlib.compressobj(6)
    junto = bytearray()
    for tipo, onde, tam in passos:
        if tipo == "n":
            junto += compressor.compress(novo[onde:onde + tam])
    junto += compressor.flush()
    partes = []
    for i in range(0, len(junto), PARTE):
        nome = f"parte-{len(partes):03d}"
        with open(os.path.join(saida, nome), "wb") as f:
            f.write(junto[i:i + PARTE])
        partes.append(nome)
    receita = {
        "antigo": resumo(antigo) if antigo else None,
        "novo": resumo(novo),
        "tamanho": len(novo),
        "passos": [[t, o, n] if t == "c" else [t, n] for t, o, n in passos],
        "partes": partes,
    }
    with open(os.path.join(saida, "receita.json"), "w") as f:
        json.dump(receita, f)
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "aplicar.py"), saida)
    print(f"{len(junto) / 1e6:.1f} MB em {len(partes)} partes; o jogo inteiro tem {len(novo) / 1e6:.0f} MB")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    principal(*sys.argv[1:])
