"""Grava as falas das cartas com vozes inventadas por computador, em português de Portugal.

    python gerar.py desenhar [cartas]   inventa o timbre a partir de VOZES (sai com sotaque do Brasil)
    python gerar.py sotaque [cartas]    põe esse timbre numa leitura com sotaque de Lisboa -> referencias/<carta>.flac
    python gerar.py falar [cartas]      diz as FALAS com a voz de cada referência, várias vezes, para escolher a melhor

Para mudar ou juntar uma fala a uma carta que já existe basta o último passo: escolhe-se uma tentativa, guarda-se em
tomadas/<carta><número>.flac e corre-se acabar.py. Se mudar a quantidade, mudar também FALAS em scripts/sons.gd.

Os passos "desenhar" e "falar" precisam do pacote qwen-tts; o "sotaque" precisa do chatterbox-tts, num ambiente à parte.
Pasta dos modelos: MB_MODELOS (Qwen3-TTS-12Hz-1.7B-VoiceDesign em VoiceDesign, -Base em Base, ResembleAI/chatterbox em cb, e as amostras
F07-1-jardim.wav e M02-1-jardim.wav de joserui/tiny-voca-pt-pt). Pasta de trabalho: MB_TRABALHO. Sem placa gráfica, cada segundo de voz leva cerca de dez.
"""
import os
import sys
from pathlib import Path

import soundfile as sf
import torch

AQUI = Path(__file__).parent
MODELOS = Path(os.environ.get("MB_MODELOS", "modelos"))
TRABALHO = Path(os.environ.get("MB_TRABALHO", "trabalho"))
TENTATIVAS = 2
LOTE = 2  # frases de cada vez: com mais, 15 GB de memória não chegam
LEITURA = "Bom dia. Hoje vamos ao jardim ver as roseiras e podar as macieiras, antes que chegue o Inverno."
SOTAQUE = "Native European Portuguese speaker from Lisbon, Portugal, with closed reduced vowels. Not Brazilian. "
FEMININAS = ("padeira", "fadista", "sardinhas", "varina", "teresa")

# carta: (frase de ensaio, descrição da voz)
VOZES = {
    "padeira": ("Quem quer levar com a pá? Já despachei sete, venha o oitavo!", "A stout middle-aged woman baker, loud, brash, cheerful and threatening, rough hearty chest voice, shouting across a market."),
    "adamastor": ("Quem ousa passar o meu cabo? Eu sou a tormenta!", "A colossal sea giant, extremely deep cavernous male bass voice, slow, booming, menacing, furious."),
    "viriato": ("Comigo, lusitanos! Roma não passa aqui!", "A battle-hardened warrior chief, man in his forties, powerful raspy voice, shouting a war cry."),
    "fadista": ("Silêncio, que se vai cantar o fado.", "A mature female fado singer, dark velvety low voice, melancholic, dramatic, slow and intimate."),
    "craque": ("Passa a bola, que eu resolvo!", "A cocky young male footballer in his twenties, bright confident playful voice, excited, calling to teammates."),
    "mister": ("Linhas juntas, rapazes! Está tudo estudado.", "A stern older male football coach, dry gravelly authoritative voice, barking orders from the touchline."),
    "sebastiao": ("Disseram que eu não vinha? Voltei, com o nevoeiro.", "A noble young king, clear solemn proud male voice, elegant, distant, dramatic, slow."),
    "caretos": ("Fujam, que vêm os caretos! Hoje ninguém dorme!", "A mischievous masked trickster, young man, raspy manic voice, cackling, shouting excitedly."),
    "galo": ("Acordem, preguiçosos! Quem canta aqui sou eu!", "A vain cocky cartoon rooster, high pitched nasal male voice, piercing, bossy, comedic."),
    "sardinhas": ("Todas ao molho! Cuidado com as espinhas!", "A tiny cartoon fish, very high squeaky cheerful adult female voice, fast, energetic, shouting."),
    "eletrico": ("Próxima paragem: vocês! Saiam da linha!", "An old tram conductor, grumpy but funny older man, nasal hoarse voice, loud announcing."),
    "caravela": ("Terra à vista! Daqui ninguém passa!", "A weathered sea captain, big hoarse salty male voice, shouting from the deck over the wind."),
    "pastel": ("Sai um pastel quentinho! Com canela, faz milagres!", "A jolly chubby pastry cook, warm round friendly male voice, smiling, calling out orders."),
    "francesinha": ("Sai uma francesinha! Cuidado, que o molho queima!", "A quick busy young waiter in a noisy tavern, bright energetic male voice, shouting orders."),
    "zepovinho": ("Queres fiado? Toma! Eu pago, mas não me calo!", "A stout cheeky peasant man in his fifties, rough warm rustic voice, mocking, laughing, defiant, very expressive."),
    "forcados": ("Eh, toiro! Anda cá! Esta é de caras, rapazes!", "A brave proud young man in his twenties, strong ringing chest voice, shouting a challenge across an arena."),
    "varina": ("Sardinha fresquinha! Ó freguês, venha à canastra!", "A Lisbon fishwife in her thirties, loud bright singing street-seller female voice, cheeky, proud, calling across the street."),
    "queijo": ("Cuidado lá em baixo, que eu venho a rolar!", "A plump jolly old mountain shepherd, deep creamy warm male voice, slow, amused, shouting a warning downhill."),
    "baleeiro": ("Baleia à vista! Anda cá, que não me foges!", "A tough old whaler in his sixties, deep gravelly weather-beaten male voice, shouting from a small boat."),
    "afonso": ("Isto ainda não é um reino, mas há de ser. Anda, eu ensino-te.", "A young medieval prince, about twenty, warm bright confident male voice, friendly and witty, storyteller, clear diction, lively."),
    "teresa": ("Afonso! Já para casa! Quem manda aqui sou eu!", "A proud medieval queen in her forties, offended mother, strong theatrical commanding female voice, scolding loudly."),
}

# Cuidado com o sotaque: frases curtas com poucas vogais fechadas ("Terra à vista!", "Já para casa!") saem com sotaque do Brasil,
# mesmo com a referência certa. Ajuda juntar uma palavra que só se diz à nossa maneira ("depressa", "meninas") e gravar mais
# tentativas. Confere-se com o modelo lgris/portuguese-accent-classifier, também no som já acabado (nos coros, só na primeira voz).
# Algumas palavras vão escritas como se dizem, para a voz as ler bem ("moulho", "nevueiro": com ê saía "nê-voeiro"). No jogo não aparecem escritas.
# Na primeira do Dom Sebastião cortou-se o "Então": serve só para a pergunta subir no fim.
FALAS = {
    "craque": ["Passa-me a bola, que eu resolvo!", "Esta vai ao ângulo!"],
    "padeira": ["Quem quer levar com a pá?", "Já despachei sete. Venha o oitavo!"],
    "adamastor": ["Quem ousa passar o meu cabo?", "Eu sou a tormenta!"],
    "viriato": ["Roma não passa aqui!", "Comigo, lusitanos!"],
    "fadista": ["Silêncio, que se vai cantar o fado.", "Chorem, que eu canto."],
    "mister": ["Linhas juntas, rapazes!", "Está tudo estudado."],
    "sebastiao": ["Então disseram que eu não vinha?", "Voltei, com o nevueiro."],
    "caretos": ["Fujam, que vêm os caretos!", "Hoje ninguém dorme!"],
    "galo": ["Acordem, preguiçosos!", "Quem canta aqui sou eu!"],
    "sardinhas": ["Meninas, todas ao moulho!", "Cuidado c'as espinhas!"],
    "eletrico": ["Próxima paragem: vocês!", "Saiam da linha!"],
    "caravela": ["Terra à vista, rapazes! Depressa!", "Daqui ninguém passa!"],
    "pastel": ["Sai um pastel quentinho!", "Com canela, faz milagres!"],
    "francesinha": ["Sai uma francesinha!", "Cuidado, que o moulho queima!"],
    "zepovinho": ["Queres fiado? Toma!", "Quem paga é sempre o mesmo!"],
    "forcados": ["Eh, toiro! Anda cá!", "Esta é de caras, rapazes!"],
    "varina": ["Sardinha fresquinha!", "Venha à canastra, freguês!"],
    "queijo": ["Cuidado! Eu venho a rolar!", "Provem lá este queijo!"],
    "baleeiro": ["Baleia! Baleia à vista!", "Anda cá, que não me foges!"],
    # apresentação e lição: o texto que se lê no ecrã está em scripts/guiao.gd, pela mesma ordem
    "afonso": ["Mil cento e vinte e oito. Isto ainda não é um reino. É um condado, e quem manda é a minha mãe.",
               "Ela tem um castelo. Eu tenho amigos, e vieram de todos os séculos.",
               "Só me falta quem os comande. Tu serves. Anda, eu ensino-te.",
               "Escolhe o Craque cá em baixo e larga-o do nosso lado. Para lá do rio manda a minha mãe.",
               "Cada carta gasta energia, o número está no canto. Ela volta sozinha. Espera um bocadinho.",
               "Vêm aí três Caretos! Larga a Padeira em cima deles.",
               "Vês? A pá da Padeira acerta em todos à volta. Contra um grupo, não há melhor.",
               "A Padeira ficou ferida. Dá-lhe um Pastel de nata. Os feitiços largam-se em qualquer lado.",
               "Agora nós. O Adamastor à frente, que aguenta, e o Craque atrás, que remata de longe.",
               "Uma já está! Cuidado: agora o castelo da minha mãe também dispara.",
               "Falta o castelo. Quem o deitar abaixo ganha logo.",
               "Acontece. Outra vez.",
               "E foi mesmo. Obrigado. Agora já sabes: o cais é teu."],
    "teresa": ["Afonso, já para casa, e depressa!", "Fica lá com o condado! Eu vou para a Galiza."],
}


def qwen(qual):
    from qwen_tts import Qwen3TTSModel
    return Qwen3TTSModel.from_pretrained(str(MODELOS / qual), device_map="cpu", dtype=torch.float32, attn_implementation="sdpa")


def desenhar(cartas):
    m = qwen("VoiceDesign")
    for c in cartas:
        frase, voz = VOZES[c]
        torch.manual_seed(7)
        w, r = m.generate_voice_design(text=frase, language="Portuguese", instruct=SOTAQUE + voz, max_new_tokens=150)
        sf.write(TRABALHO / f"timbre_{c}.wav", w[0], r)


def sotaque(cartas):
    from chatterbox.vc import ChatterboxVC
    m = ChatterboxVC.from_local(str(MODELOS / "cb"), "cpu")
    for c in cartas:
        leitor = "F07" if c in FEMININAS else "M02"
        w = m.generate(str(MODELOS / f"{leitor}-1-jardim.wav"), target_voice_path=str(TRABALHO / f"timbre_{c}.wav"))
        sf.write(AQUI / "referencias" / f"{c}.flac", w[0].numpy(), m.sr)


def falar(cartas):
    m = qwen("Base")
    for c in cartas:
        voz = m.create_voice_clone_prompt(ref_audio=str(AQUI / "referencias" / f"{c}.flac"), ref_text=LEITURA, x_vector_only_mode=False)[0]
        for t in range(1, TENTATIVAS + 1):
            for de in range(0, len(FALAS[c]), LOTE):
                frases = FALAS[c][de:de + LOTE]
                if all((TRABALHO / f"{c}{de + i}_{t}.wav").exists() for i in range(1, len(frases) + 1)):
                    continue  # já feitas, se tiver parado a meio
                torch.manual_seed(t)
                w, r = m.generate_voice_clone(text=frases, language=["Portuguese"] * len(frases), voice_clone_prompt=[voz] * len(frases), max_new_tokens=130)
                for i, x in enumerate(w, 1):
                    sf.write(TRABALHO / f"{c}{de + i}_{t}.wav", x, r)


if __name__ == "__main__":
    TRABALHO.mkdir(parents=True, exist_ok=True)
    {"desenhar": desenhar, "sotaque": sotaque, "falar": falar}[sys.argv[1]](sys.argv[2:] or list(VOZES))
