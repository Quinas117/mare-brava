class_name Guiao
## O que D. Afonso Henriques e D. Teresa dizem na apresentação e na lição, e as cenas em que aparecem.
## Cada fala tem a gravação em sons/falas/<nome>.ogg: se o texto mudar, gravar outra vez com ferramentas/falas/gerar.py.

const NOMES := {"afonso": "D. Afonso Henriques", "teresa": "D. Teresa", "craque": "O Craque", "padeira": "Padeira", "adamastor": "Adamastor"}

const FALAS := {
	"afonso1": "1128. Isto ainda não é um reino. É um condado, e quem manda é a minha mãe.",
	"teresa1": "Afonso, já para casa, e depressa!",
	"afonso2": "Ela tem um castelo. Eu tenho amigos, e vieram de todos os séculos.",
	"craque1": "Passa-me a bola, que eu resolvo!",
	"padeira1": "Quem quer levar com a pá?",
	"adamastor2": "Eu sou a tormenta!",
	"afonso3": "Só me falta quem os comande. Tu serves. Anda, eu ensino-te.",
	"afonso4": "Escolhe o Craque cá em baixo e larga-o do nosso lado. Para lá do rio manda a minha mãe.",
	"afonso5": "Cada carta gasta energia, o número está no canto. Ela volta sozinha. Espera um bocadinho.",
	"afonso6": "Vêm aí três Caretos! Larga a Padeira em cima deles.",
	"afonso7": "Vês? A pá da Padeira acerta em todos à volta. Contra um grupo, não há melhor.",
	"afonso8": "A Padeira ficou ferida. Dá-lhe um Pastel de nata. Os feitiços largam-se em qualquer lado.",
	"afonso9": "Agora nós. O Adamastor à frente, que aguenta, e o Craque atrás, que remata de longe.",
	"afonso10": "Uma já está! Cuidado: agora o castelo da minha mãe também dispara.",
	"afonso11": "Falta o castelo. Quem o deitar abaixo ganha logo.",
	"afonso12": "Acontece. Outra vez.",
	"teresa2": "Fica lá com o condado! Eu vou para a Galiza.",
	"afonso13": "E foi mesmo. Obrigado. Agora já sabes: o cais é teu.",
}

const VERDADE := "A 24 de junho de 1128, na batalha de São Mamede, perto de Guimarães, o infante Afonso Henriques venceu os partidários da mãe, D. Teresa. Ela foi para a Galiza e morreu em 1130. Ele ainda não era rei: o reino só foi reconhecido em 1143. O Craque, esse, não esteve lá."

## Cada plano: de onde a câmara parte e onde chega, para onde olha, abertura, figuras e falas.
## figuras: carta, x, altura, z, rumo em graus (0 olha para a câmara dos menus) e animação.
const AMIGOS := [["craque", 9.6, 0.0, 9.6, 12.0, "parado"], ["viriato", 11.2, 0.0, 8.4, 6.0, "parado"], ["padeira", 12.7, 0.0, 9.9, 4.0, "parado"],
	["adamastor", 14.0, 0.0, 7.4, 0.0, "parado"], ["galo", 15.9, 0.0, 9.8, -14.0, "parado"], ["fadista", 17.6, 0.0, 8.6, -14.0, "parado"]]
const ABERTURA := [
	{"de": Vector3(-7.5, 9.0, 25.0), "ate": Vector3(-4.5, 7.4, 22.0), "olhar": Vector3(14.0, 2.4, 6.0), "fov": 36.0,
		"figuras": [["teresa", 29.5, 4.5, 7.0, -70.0, "parado"]], "falas": ["afonso1"]},
	{"de": Vector3(23.6, 7.6, 13.6), "ate": Vector3(24.2, 7.5, 13.0), "olhar": Vector3(29.5, 6.3, 7.0), "fov": 34.0,
		"figuras": [["teresa", 29.5, 4.5, 7.0, -42.0, "ralhar"]], "falas": ["teresa1"]},
	{"de": Vector3(12.6, 3.4, 22.5), "ate": Vector3(13.4, 3.1, 21.0), "olhar": Vector3(13.5, 2.0, 8.5), "fov": 34.0,
		"figuras": AMIGOS, "falas": ["afonso2"]},
	{"de": Vector3(10.0, 2.9, 14.6), "ate": Vector3(9.9, 2.9, 14.3), "olhar": Vector3(9.6, 2.5, 9.6), "fov": 34.0, "figuras": AMIGOS, "falas": ["craque1"]},
	{"de": Vector3(13.0, 2.9, 14.9), "ate": Vector3(12.9, 2.9, 14.6), "olhar": Vector3(12.7, 2.5, 9.9), "fov": 34.0, "figuras": AMIGOS, "falas": ["padeira1"]},
	{"de": Vector3(14.6, 1.8, 14.4), "ate": Vector3(14.5, 1.8, 14.0), "olhar": Vector3(14.0, 3.5, 7.4), "fov": 40.0, "figuras": AMIGOS, "falas": ["adamastor2"]},
	{"de": Vector3(12.2, 3.0, 14.8), "ate": Vector3(12.1, 2.95, 13.6), "olhar": Vector3(11.8, 2.6, 8.4), "fov": 34.0,
		"figuras": [["afonso", 11.8, 0.0, 8.4, 6.0, "parado"]], "falas": ["afonso3"]},
	{"de": Vector3(6.6, 4.2, 17.8), "ate": Vector3(7.4, 4.0, 16.8), "olhar": Vector3(19.0, 3.4, 6.6), "fov": 42.0, "titulo": true, "dura": 3.0,
		"figuras": [["afonso", 12.6, 0.0, 10.4, 80.0, "erguer"], ["padeira", 10.8, 0.0, 9.0, 84.0, "parado"], ["craque", 10.0, 0.0, 11.4, 80.0, "parado"], ["teresa", 29.5, 4.5, 7.0, -70.0, "ralhar"]], "falas": []},
]
const FECHO := [
	{"de": Vector3(18.5, 3.2, 17.4), "ate": Vector3(19.0, 3.1, 16.8), "olhar": Vector3(21.6, 2.4, 8.0), "fov": 36.0,
		"figuras": [["afonso", 19.6, 0.0, 8.6, 80.0, "parado"], ["teresa", 23.4, 0.0, 8.2, -60.0, "ralhar"]], "falas": ["teresa2"]},
	{"de": Vector3(18.7, 3.0, 14.6), "ate": Vector3(19.0, 2.95, 13.9), "olhar": Vector3(19.9, 2.6, 8.6), "fov": 34.0,
		"figuras": [["afonso", 19.6, 0.0, 8.6, 0.0, "parado"], ["teresa", 23.6, 0.0, 7.2, 120.0, "parado"]], "falas": ["afonso13"]},
]
