class_name Tarde
## O pôr do sol do minuto e meio final. Só aspeto: o que cada arena muda na luz, de dia (em arenas.gd) para o fim da tarde.
## Não liga nem desliga nada na placa: só mexe em cores, forças e no ângulo do sol, para o jogo não parar a meio.
##
## sol e forca: a luz do sol. rumo: o ângulo dele; mais deitado faz sombras mais compridas.
## sombra: cor da luz do céu, a que se vê nas sombras. ceu: quanto sobra da força dela. mistura: quanto sobra do azul do céu verdadeiro.
## fundo: força do céu, que se vê nos reflexos da água. manchas: cor do que fica ao sol e do que fica à sombra das nuvens.
## agua: quanto a água apanha a cor do sol. nevoeiro: cor do ar, nas arenas que o têm.

const SOBE := 80.0   # segundos até o sol ficar em baixo: quase o minuto e meio todo, para ninguém dar pela mudança
const DESCE := 4.0   # a voltar ao dia, quando a partida acaba e a câmara se aproxima
const DIA := Vector3(-46, -40, 0)
const CEU := Color("8fa6c8")

const BASE := {"sol": Color("ffbe84"), "forca": 1.45, "rumo": Vector3(-28, -62, 0), "sombra": Color("a59ad0"), "ceu": 1.15, "mistura": 0.5, "fundo": 0.75,
	"claro": Color(1.12, 1.03, 0.96), "escuro": Color(0.78, 0.72, 0.86), "agua": 1.0, "nevoeiro": Color("efc4a6")}
const CLARO := Color(1.07, 1.05, 1.01)   # as mesmas de nuvens.gdshader
const ESCURO := Color(0.66, 0.73, 0.84)

const ARENAS := [
	{},
	{"forca": 1.6, "ceu": 1.3},
	{"forca": 1.3, "ceu": 1.0},
	{"sol": Color("ffcfa0"), "forca": 1.4, "ceu": 1.7},  # basalto escuro: mais luz do céu, que o sol forte tira o azul às cúpulas
]

## Nos gráficos máximos a luz ricocheteia e enche as sombras: sem isto, parecia ainda de dia. cor mistura-se no sol; o resto multiplica.
const MAXIMOS := {"cor": Color("ff9c50"), "forca": 0.95, "ceu": 0.72, "fundo": 0.6, "agua": 1.8}

static func de(arena: int, maximos := false) -> Dictionary:
	var f := BASE.merged(ARENAS[arena], true)
	if maximos:
		f.sol = f.sol.lerp(MAXIMOS.cor, 0.4)
		for k in ["forca", "ceu", "fundo", "agua"]:
			f[k] *= MAXIMOS[k]
	return f
