class_name Licao
extends RefCounted
## A lição a jogar, dada por D. Afonso Henriques contra o castelo da mãe. Cada passo espera que o jogador o faça.
## Usa a partida normal: aqui só se decide o que se diz, que carta é a vez e quando o campo fica parado à espera.

signal disse(nome: String)              # fala de guiao.gd
signal apontou(onde: Vector2, raio: float)  # sítio onde a carta deve cair

const PASSOS := 7
const DEMORA := 4.0       # segundos até a carta certa começar a brilhar
const PERTO := 3.5        # a que distância dos Caretos a Padeira pode cair
const FERIDA := 0.4       # vida com que a Padeira fica depois de os vencer
const GUARITA := {"vida": 900.0, "dano": 34.0}  # as torres de D. Teresa são mais fracas, para a lição durar uns dois minutos
const CASTELO := {"vida": 900.0, "dano": 26.0}

var p: Partida
var numero := 1           # passo em que se vai, de 1 a PASSOS
var parada := true        # o campo está quieto, à espera do jogador
var vez := ""             # carta que se pode jogar agora; vazio se forem todas
var brilha := ""          # carta que chama a atenção
var fala := ""
var _fase := ""
var _t := 0.0             # segundos nesta fase
var _anel := 0.0
var _faixa := 2.5         # ponte por onde vem ou vai o ataque
var _padeira: Tropa

func _init() -> void:
	p = Partida.new(1, [["craque", "padeira", "pastel", "adamastor", "fadista"], ["caretos", "caretos", "caretos", "caretos", "caretos"]])
	p.licao = true
	p.mao[0] = ["craque", "padeira", "pastel", "adamastor"]
	p.fila[0] = ["fadista"]
	for u in p.torres(1):
		u.d = u.d.merged(CASTELO if u.tipo == "castelo" else GUARITA, true)
		u.vida = u.d.vida

func comecar() -> void:
	_ir("carta", 1, "craque", true)
	_dizer("afonso4")

func _ir(fase: String, passo: int, carta := "", quieto := false) -> void:
	_fase = fase
	_t = 0.0
	_anel = 0.0
	numero = passo
	vez = carta
	brilha = ""
	parada = quieto
	if carta != "":
		_dar(carta)

func _dizer(nome: String) -> void:
	fala = nome
	disse.emit(nome)

## Garante que a carta está na mão e que há energia para ela.
func _dar(carta: String) -> void:
	if not p.mao[0].has(carta):
		var i: int = p.fila[0].find(carta)
		p.fila[0][i] = p.mao[0][0]
		p.mao[0][0] = carta
	if parada:
		p.energia[0] = maxf(p.energia[0], Cartas.CARTAS[carta].custo)

## Porque é que esta carta não pode cair aqui agora; vazio se puder.
func recusa(carta: String, onde: Vector2) -> String:
	if _fase in ["energia", "vem", "luta", "venceu", "curada"]:
		return "Espera só um bocadinho"
	if vez != "" and carta != vez:
		return "Agora é a vez: " + Cartas.CARTAS[vez].nome
	match _fase:
		"defender":
			if onde.distance_to(_meio()) > PERTO:
				return "Mais perto dos Caretos"
		"curar":
			if onde.distance_to(_padeira.pos) > Cartas.CARTAS.pastel.raio:
				return "Larga-o em cima da Padeira"
		"apoiar":
			if absf(onde.y - _faixa) > 5.0:
				return "Na mesma ponte do Adamastor"
	return ""

func jogou(carta: String, onde: Vector2) -> void:
	match _fase:
		"carta":
			_faixa = 11.5 if onde.y < Partida.A / 2 else 2.5  # os Caretos vêm pelo outro lado
			_ir("energia", 2)
			_dizer("afonso5")
		"defender":
			_padeira = p.tropas.back()
			_ir("luta", 3)
		"curar":
			_ir("curada", 4)
		"atacar":
			_faixa = onde.y
			_ir("apoiar", 5, "craque")
		"apoiar":
			_ir("cerco", 5)

func _inimigos() -> Array[Tropa]:
	return p.tropas.filter(func(u: Tropa) -> bool: return u.lado == 1 and not u.torre)

func _minhas() -> Array[Tropa]:
	return p.tropas.filter(func(u: Tropa) -> bool: return u.lado == 0 and not u.torre)

func _meio() -> Vector2:
	var soma := Vector2.ZERO
	var l := _inimigos()
	for u in l:
		soma += u.pos
	return soma / maxi(1, l.size())

func _vem() -> void:
	_ir("vem", 3)
	p.energia[1] = Partida.MAX_ENERGIA
	p.jogar(1, 0, Vector2(18.4, _faixa))

func avancar(dt: float) -> void:
	_t += dt
	if vez != "" and _t > DEMORA and p.energia[0] >= Cartas.CARTAS[vez].custo:
		brilha = vez
	match _fase:
		"energia":
			if _t > 6.5 and p.energia[0] >= Cartas.CARTAS.padeira.custo:
				_dizer("afonso6")
				_vem()
		"vem":
			if _inimigos().any(func(u: Tropa) -> bool: return u.pos.x < 13.4):
				_ir("defender", 3, "padeira", true)
		"defender":
			_apontar(dt, _meio(), 1.5)
		"luta":
			if _padeira.vida <= 0:  # os Caretos que sobrarem caem com ela
				for u in _inimigos():
					u.vida = 0.0
				_dizer("afonso12")
				p.energia[0] = maxf(p.energia[0], Cartas.CARTAS.padeira.custo)
				_ir("respirar", 3)
			elif _inimigos().is_empty():
				_padeira.vida = minf(_padeira.vida, _padeira.d.vida * FERIDA)
				_ir("venceu", 4, "", true)
				_dizer("afonso7")
		"respirar":
			if _t > 2.0:
				_vem()
		"venceu":
			if _t > 6.1:
				_ir("curar", 4, "pastel", true)
				_dizer("afonso8")
		"curar":
			_apontar(dt, _padeira.pos, 1.5)
		"curada":
			if _t > 1.6:
				_ir("atacar", 5, "adamastor")
				_dizer("afonso9")
				p.ganho[0] = 3.0  # as duas cartas juntas custam 10: não se fica meio minuto à espera
		"atacar", "apoiar", "cerco":
			if p.pontos(0) > 0:
				_ir("castelo", 6)
				_dizer("afonso10")
			elif _fase == "cerco":
				_outra_vez()
		"castelo":
			if numero == 6 and _t > 5.5:
				numero = 7
				_dizer("afonso11")
			_outra_vez()

## Se o ataque falhou, dá energia para outro.
func _outra_vez() -> void:
	if _t > 1.0 and _minhas().is_empty() and p.energia[0] < Partida.MAX_ENERGIA:
		p.energia[0] = Partida.MAX_ENERGIA
		_dizer("afonso12")

func _apontar(dt: float, onde: Vector2, raio: float) -> void:
	_anel -= dt
	if _anel <= 0:
		_anel = 1.1
		apontou.emit(onde, raio)
