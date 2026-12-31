"""Junta ao jogo já exportado os efeitos que uma placa em DirectX 12 já compilou.

Sem isto, a primeira abertura de cada versão compila-os todos. Só se conseguem numa máquina com Windows:
abrir lá a versão uma vez e trazer a pasta shader_cache dos dados do jogo (só interessam os *.d3d12.cache).

Uso: python3 juntar_efeitos.py JOGO.exe SAIDA.exe PASTA=.godot/shader_cache [OUTRA_PASTA=scripts ...]

Cada PASTA=DESTINO põe os ficheiros da pasta nesse sítio do pacote, por cima dos que lá houver.
Um efeito cujo código mude deixa de servir (o jogo volta a compilá-lo, sem erro): refazer quando mudarem os .gdshader.
"""
import hashlib
import os
import shutil
import struct
import sys


def ler(f):
    """Início do pacote, posição dos dados e ficheiros: nome, onde, tamanho, md5, marcas."""
    f.seek(-12, 2)
    fim = f.tell() + 12
    tamanho, marca = struct.unpack("<Q4s", f.read(12))
    if marca != b"GDPC":
        raise SystemExit("O .exe não traz o pacote do Godot lá dentro.")
    inicio = fim - 12 - tamanho
    f.seek(inicio)
    cabeca = f.read(40)
    if struct.unpack("<I", cabeca[4:8])[0] != 4:
        raise SystemExit("Formato de pacote desconhecido: rever este ficheiro.")
    base, indice = struct.unpack("<QQ", cabeca[24:40])
    f.seek(inicio + indice)
    lista = {}
    for _ in range(struct.unpack("<I", f.read(4))[0]):
        nome = f.read(struct.unpack("<I", f.read(4))[0]).rstrip(b"\0").decode()
        onde, tam = struct.unpack("<QQ", f.read(16))
        md5 = f.read(16)
        lista[nome] = (onde, tam, md5, struct.unpack("<I", f.read(4))[0])
    return inicio, base, indice, lista


def pares(pedidos):
    for pedido in pedidos:
        pasta, destino = pedido.rsplit("=", 1)
        for raiz, _, nomes in os.walk(pasta):
            for n in sorted(nomes):
                if destino == ".godot/shader_cache" and not n.endswith(".d3d12.cache"):
                    continue
                c = os.path.join(raiz, n)
                yield destino + "/" + os.path.relpath(c, pasta).replace(os.sep, "/"), c


def main(jogo, saida, *pedidos):
    shutil.copyfile(jogo, saida)
    with open(saida, "r+b") as f:
        inicio, base, indice, lista = ler(f)
        f.seek(inicio + indice)
        f.truncate()
        quantos = 0
        for nome, caminho in pares(pedidos):
            with open(caminho, "rb") as g:
                dados = g.read()
            f.write(b"\0" * (-(f.tell() - inicio - base) % 32))
            lista[nome] = (f.tell() - inicio - base, len(dados), hashlib.md5(dados).digest(), 0)
            if nome.endswith(".gd"):  # o texto passa à frente do que foi exportado
                lista.pop(nome + ".remap", None)
            f.write(dados)
            quantos += 1
        f.write(b"\0" * (-(f.tell() - inicio) % 32))
        novo = f.tell() - inicio
        f.write(struct.pack("<I", len(lista)))
        for nome, (onde, tam, md5, marcas) in lista.items():
            n = nome.encode()
            n += b"\0" * (-len(n) % 4)
            f.write(struct.pack("<I", len(n)) + n + struct.pack("<QQ", onde, tam) + md5 + struct.pack("<I", marcas))
        f.write(b"\0" * (-(f.tell() + 12) % 8))
        f.write(struct.pack("<Q4s", f.tell() - inicio, b"GDPC"))
        f.seek(inicio + 32)
        f.write(struct.pack("<Q", novo))
        # o Windows também sabe o tamanho do pacote, no cabeçalho do .exe
        f.seek(0, 2)
        tudo = f.tell() - inicio
        f.seek(0x3C)
        pe = struct.unpack("<I", f.read(4))[0]
        f.seek(pe + 6)
        seccoes = struct.unpack("<H", f.read(2))[0]
        f.seek(pe + 20)
        tabela = pe + 24 + struct.unpack("<H", f.read(2))[0]
        for i in range(seccoes):
            f.seek(tabela + i * 40)
            if f.read(8).rstrip(b"\0") == b"pck":
                f.seek(tabela + i * 40 + 16)
                f.write(struct.pack("<I", tudo))
    print(f"{quantos} ficheiros juntos; {os.path.getsize(saida) / 1e6:.0f} MB")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
