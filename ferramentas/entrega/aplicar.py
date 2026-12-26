"""Monta a versão nova na pasta fixa do jogo, a partir do que o preparar.py criou.

Uso: python3 aplicar.py PASTA_DO_JOGO PASTA_DO_ENVIO

Só troca o MareBrava.exe depois de confirmar que o novo ficou igual ao original.
A versão que lá estava fica guardada em MareBrava-anterior.exe.
"""
import hashlib
import json
import os
import sys
import zlib

PEDACO = 4 * 1024 * 1024


def resumo(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        while pedaco := f.read(PEDACO):
            h.update(pedaco)
    return h.hexdigest()


class Novidades:
    """Lê seguidas as partes comprimidas, como se fossem um só ficheiro."""

    def __init__(self, caminhos):
        self.caminhos = list(caminhos)
        self.zlib = zlib.decompressobj()
        self.resto = b""

    def ler(self, tamanho):
        while not self.resto:
            if self.zlib.unconsumed_tail:
                entrada = self.zlib.unconsumed_tail
            elif self.caminhos:
                with open(self.caminhos.pop(0), "rb") as f:
                    entrada = f.read()
            else:
                raise SystemExit("O envio está incompleto. O jogo não foi alterado.")
            self.resto = self.zlib.decompress(entrada, PEDACO)
        dados, self.resto = self.resto[:tamanho], self.resto[tamanho:]
        return dados


def principal(pasta, envio):
    with open(os.path.join(envio, "receita.json")) as f:
        receita = json.load(f)
    jogo = os.path.join(pasta, "MareBrava.exe")
    anterior = os.path.join(pasta, "MareBrava-anterior.exe")
    novo = os.path.join(pasta, "MareBrava-a-chegar.exe")
    partes = [os.path.join(envio, p) for p in receita["partes"]]
    if not all(os.path.exists(p) and os.path.getsize(p) for p in partes):
        raise SystemExit("Faltam partes do envio. O jogo não foi alterado.")
    if receita["antigo"] and (not os.path.exists(jogo) or resumo(jogo) != receita["antigo"]):
        raise SystemExit("A versão na pasta não é a esperada: fazer um envio completo. O jogo não foi alterado.")
    novidades = Novidades(partes)
    antigo = open(jogo, "rb") if receita["antigo"] else None
    h = hashlib.sha256()
    with open(novo, "wb") as saida:
        for passo in receita["passos"]:
            falta = passo[-1]
            if passo[0] == "c":
                antigo.seek(passo[1])
            while falta:
                if passo[0] == "c":
                    dados = antigo.read(min(falta, PEDACO))
                else:
                    dados = novidades.ler(falta)
                if not dados:
                    raise SystemExit("A versão antiga acabou antes do tempo. O jogo não foi alterado.")
                saida.write(dados)
                h.update(dados)
                falta -= len(dados)
    if antigo:
        antigo.close()
    if h.hexdigest() != receita["novo"] or resumo(novo) != receita["novo"]:
        raise SystemExit("O jogo montado não ficou igual ao original. O MareBrava.exe não foi alterado.")
    # Trocar nomes em vez de apagar: na pasta do PC não se pode apagar ficheiros.
    if os.path.exists(jogo):
        os.replace(jogo, anterior)
    os.replace(novo, jogo)
    # Pela mesma razão, as partes já usadas ficam vazias, para não ocuparem o disco.
    for p in partes:
        open(p, "wb").close()
    print("Pronto:", jogo, receita["novo"][:12])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    principal(*sys.argv[1:])
