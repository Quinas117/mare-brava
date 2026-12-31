class_name Cartas
## Todos os números das cartas e das torres. Para equilibrar o jogo, mexe aqui.
## alcance, vel (velocidade) e raio são em casas; ritmo é em segundos entre golpes.
## cerco: o computador usa a carta para abrir ataques.
## alvo: "chao" ataca tropas e edifícios, "torres" só edifícios.
## voa: passa por cima do rio. ar: consegue acertar em quem voa.
## tipo: "tropa" (se faltar), "edificio", "linha" (atropela em frente) ou, nos feitiços, "cura" e "molho".
## nevoeiro: segundos entre dois sumiços; some e reaparece atrás de um inimigo.
## manguito: segundos entre dois manguitos; provoca: até onde se veem. agarra: segundos que dura a pega, uma por grupo.
## canastra: segundos entre duas sardinhas que saltam da canastra. arpao: até onde o lança; corda: segundos entre dois lançamentos.
## comprimento: casas que anda quem vai em frente, à velocidade rapidez; empurra: se leva os inimigos à frente; rasto: segundos que o queijo fica no chão.

const CARTAS := {
	"craque": {"nome": "O Craque", "custo": 4, "quantos": 1, "vida": 480.0, "dano": 78.0, "ritmo": 1.55, "alcance": 4.5, "vel": 1.25, "raio": 0.42, "alvo": "chao", "balanco": true, "tiro": true, "ar": true, "cerco": true,
		"texto": "Remata de longe contra tropas e torres. Depois de ganhar balanço, o primeiro remate vale a dobrar."},
	"padeira": {"nome": "Padeira", "custo": 4, "quantos": 1, "vida": 680.0, "dano": 78.0, "ritmo": 1.3, "alcance": 0.8, "vel": 1.1, "raio": 0.46, "alvo": "chao", "area": 1.5,
		"texto": "A pá acerta em todos os inimigos à volta."},
	"caretos": {"nome": "Caretos", "custo": 2, "quantos": 3, "vida": 105.0, "dano": 40.0, "ritmo": 1.0, "alcance": 0.35, "vel": 1.7, "raio": 0.32, "alvo": "chao",
		"texto": "Três mascarados rápidos. Bons para distrair e cercar."},
	"adamastor": {"nome": "Adamastor", "custo": 6, "quantos": 1, "vida": 2500.0, "dano": 135.0, "ritmo": 1.6, "alcance": 0.4, "vel": 0.85, "raio": 0.7, "alvo": "torres", "cerco": true,
		"texto": "Gigante lento. Aguenta o fogo enquanto as outras tropas avançam."},
	"mister": {"nome": "O Mister", "custo": 3, "quantos": 1, "vida": 450.0, "dano": 34.0, "ritmo": 1.3, "alcance": 3.8, "vel": 1.1, "raio": 0.4, "alvo": "chao", "tiro": true, "ar": true, "incentivo": 3.0,
		"texto": "Dá ordens da linha: as tropas à volta andam e atacam mais depressa."},
	"viriato": {"nome": "Viriato", "custo": 5, "quantos": 1, "vida": 1150.0, "dano": 110.0, "ritmo": 1.3, "alcance": 0.7, "vel": 1.1, "raio": 0.5, "alvo": "chao",
		"texto": "Guerreiro resistente que vai à frente e abre caminho à espada."},
	"galo": {"nome": "Galo", "custo": 4, "quantos": 1, "vida": 350.0, "dano": 78.0, "ritmo": 1.1, "alcance": 0.8, "vel": 1.6, "raio": 0.42, "alvo": "chao", "voa": true, "ar": true, "renasce": 0.35, "cerco": true,
		"texto": "Voa por cima do rio. Da primeira vez que cai, levanta-se com um terço da vida."},
	"fadista": {"nome": "Fadista", "custo": 3, "quantos": 1, "vida": 310.0, "dano": 35.0, "ritmo": 1.5, "alcance": 4.0, "vel": 1.05, "raio": 0.4, "alvo": "chao", "tiro": true, "ar": true, "area": 1.3, "lento": 1.0,
		"texto": "O canto acerta em grupo, no chão e no ar, e deixa os inimigos lentos."},
	"sardinhas": {"nome": "Sardinhas", "custo": 3, "quantos": 6, "vida": 72.0, "dano": 40.0, "ritmo": 1.0, "alcance": 0.3, "vel": 1.9, "raio": 0.25, "alvo": "chao",
		"texto": "Cardume de seis. Cercam um alvo sozinho, mas caem com ataques em área."},
	"eletrico": {"nome": "Elétrico", "custo": 3, "tipo": "linha", "quantos": 1, "dano": 230.0, "raio": 1.1, "comprimento": 10.0, "rapidez": 7.0, "empurra": true, "alvo": "chao",
		"texto": "Arranca do sítio que escolheres, atropela dez casas em frente e empurra quem anda no chão."},
	"caravela": {"nome": "Caravela", "custo": 4, "tipo": "edificio", "quantos": 1, "vida": 820.0, "dano": 74.0, "ritmo": 0.9, "alcance": 5.3, "vel": 0.0, "raio": 0.75, "alvo": "chao", "tiro": true, "ar": true, "dura": 35.0,
		"texto": "Defende o teu lado durante 35 segundos, contra terra e ar."},
	"pastel": {"nome": "Pastel de nata", "custo": 2, "tipo": "cura", "quantos": 1, "cura": 320.0, "raio": 2.6, "alvo": "chao",
		"texto": "Cura logo as tuas tropas dentro do círculo."},
	"francesinha": {"nome": "Francesinha", "custo": 3, "tipo": "molho", "quantos": 1, "dano": 180.0, "queima": 35.0, "dura": 3.0, "raio": 2.5, "alvo": "chao", "ar": true,
		"texto": "O molho a ferver cai na zona que escolheres: queima os inimigos e deixa-os lentos."},
	"sebastiao": {"nome": "Dom Sebastião", "custo": 5, "quantos": 1, "vida": 900.0, "dano": 140.0, "ritmo": 1.2, "alcance": 0.8, "vel": 1.25, "raio": 0.46, "alvo": "chao", "nevoeiro": 8.0,
		"texto": "Some no nevoeiro e reaparece atrás dos inimigos, de espada na mão."},
	"zepovinho": {"nome": "Zé Povinho", "custo": 4, "quantos": 1, "vida": 1000.0, "dano": 65.0, "ritmo": 1.2, "alcance": 0.6, "vel": 1.1, "raio": 0.5, "alvo": "chao", "manguito": 7.0, "provoca": 4.0,
		"texto": "Faz um manguito e os inimigos à volta largam tudo para irem atrás dele."},
	"forcados": {"nome": "Forcados", "custo": 5, "quantos": 4, "vida": 260.0, "dano": 45.0, "ritmo": 1.1, "alcance": 0.45, "vel": 1.35, "raio": 0.36, "alvo": "chao", "agarra": 2.5,
		"texto": "Quatro homens. O primeiro a chegar agarra o inimigo e os outros batem-lhe."},
	"varina": {"nome": "Varina", "custo": 5, "quantos": 1, "vida": 900.0, "dano": 75.0, "ritmo": 1.2, "alcance": 0.7, "vel": 1.05, "raio": 0.46, "alvo": "chao", "canastra": 6.0,
		"texto": "De 6 em 6 segundos salta-lhe da canastra uma sardinha, que ataca ao lado dela."},
	"queijo": {"nome": "Queijo da Serra", "custo": 2, "tipo": "linha", "quantos": 1, "dano": 120.0, "raio": 0.8, "comprimento": 8.0, "rapidez": 6.0, "rasto": 3.0, "alvo": "chao",
		"texto": "Rola oito casas em frente e bate em quem apanha. O queijo derretido que deixa abranda os inimigos."},
	"baleeiro": {"nome": "Baleeiro", "custo": 4, "quantos": 1, "vida": 560.0, "dano": 90.0, "ritmo": 1.3, "alcance": 0.8, "vel": 1.1, "raio": 0.48, "alvo": "chao", "ar": true, "arpao": 5.5, "corda": 12.0,
		"texto": "Lança o arpão ao inimigo mais afastado que vir e puxa-o até ele. Não puxa torres."},
}

const TORRES := {
	"guarita": {"nome": "Guarita", "vida": 1200.0, "dano": 52.0, "ritmo": 0.8, "alcance": 6.3, "vel": 0.0, "raio": 0.95, "alvo": "chao", "tiro": true, "ar": true},
	"castelo": {"nome": "Castelo", "vida": 2200.0, "dano": 56.0, "ritmo": 1.0, "alcance": 6.5, "vel": 0.0, "raio": 1.3, "alvo": "chao", "tiro": true, "ar": true},
}

const BARALHO := ["craque", "padeira", "caretos", "adamastor", "galo", "fadista", "eletrico", "caravela"]
const TAMANHO_BARALHO := 8

## Os feitiços não põem ninguém em campo e têm cartas em forma de azulejo.
static func feitico(id: String) -> bool:
	return CARTAS[id].get("tipo", "tropa") in ["cura", "molho"]
