class_name Campanha
extends RefCounted
## O modo campanha: taças, cartas que se ganham e subida de arena. Não toca nas regras da partida nem na partida normal.
## Tudo o que se afina está nas constantes; o progresso guarda-se na pasta de dados do jogador.

const FICHEIRO := "user://campanha.cfg"
const VITORIA := 30
const DERROTA := 15
const ARENAS := [0, 250, 750, 1000]  # taças a que se chega a cada arena
const META := 1250           # até aqui, por agora: a arena seguinte ainda não existe
const MARES := {"calmo": 0, "vivo": 125, "bravo": 375}  # taças a partir das quais o bot joga assim
const PREMIOS := {60: "sardinhas", 120: "mister", 180: "viriato", 250: "francesinha", 300: "zepovinho", 340: "pastel", 380: "forcados", 420: "sebastiao", 550: "varina", 750: "queijo", 1000: "baleeiro"}

var tacas := 0
var recorde := 0             # o máximo a que já se chegou: é ele que abre cartas e arenas
var baralho: Array = Cartas.BARALHO.duplicate()
var ficheiro := FICHEIRO     # os testes guardam noutro sítio

func _init(onde := FICHEIRO) -> void:
	ficheiro = onde
	var f := ConfigFile.new()
	if f.load(ficheiro) != OK:
		return
	recorde = clampi(int(f.get_value("campanha", "recorde", 0)), 0, META)
	tacas = clampi(int(f.get_value("campanha", "tacas", 0)), ARENAS[arena()], recorde)
	if recorde == META:
		tacas = META
	var b: Variant = f.get_value("campanha", "baralho", [])
	if Baralhos.valido(b) and b.all(tem):
		baralho = b

func guardar() -> void:
	var f := ConfigFile.new()
	f.set_value("campanha", "tacas", tacas)
	f.set_value("campanha", "recorde", recorde)
	f.set_value("campanha", "baralho", baralho)
	var erro := f.save(ficheiro)
	if erro != OK:
		push_warning("Não foi possível guardar a campanha: %s" % error_string(erro))

## Número da arena em que se joga, a contar do zero. Depois de lá chegar já não se desce.
func arena() -> int:
	var a := 0
	for i in ARENAS.size():
		if recorde >= ARENAS[i]:
			a = i
	return a

## As taças em que acaba uma arena: onde começa a seguinte, ou a meta.
static func fim_da_arena(qual: int) -> int:
	return ARENAS[qual + 1] if qual + 1 < ARENAS.size() else META

func completa() -> bool:
	return recorde >= META

## Dificuldade do bot, conforme as taças.
func nivel() -> String:
	var n := "calmo"
	for qual in MARES:
		if tacas >= MARES[qual]:
			n = qual
	return n

## Taças a que se ganha a carta; 0 se vem de início.
static func preco(id: String) -> int:
	var t: Variant = PREMIOS.find_key(id)
	return t if t != null else 0

func tem(id: String) -> bool:
	return recorde >= preco(id)

## Cartas ainda por ganhar, com as taças de cada uma.
func trancadas() -> Dictionary:
	var d := {}
	for t in PREMIOS:
		if recorde < t:
			d[PREMIOS[t]] = t
	return d

## O bot usa as cartas que já tens e a próxima que podes ganhar.
func cartas_do_bot() -> Array:
	var falta := trancadas().keys()
	return Cartas.CARTAS.keys().filter(func(id: String) -> bool: return tem(id) or not falta.is_empty() and id == falta[0])

## Próximo marco acima do recorde: a taça a que se chega, ou 0 se já não houver.
func proximo() -> int:
	for t in PREMIOS:
		if recorde < t:
			return t
	return fim_da_arena(arena()) if recorde < META else 0

## Taças que se perdem com uma derrota. Nenhuma, se já se está no fundo da arena ou se se chegou à meta.
func perda() -> int:
	return 0 if completa() else tacas - maxi(tacas - DERROTA, ARENAS[arena()])

## Acerta as contas no fim de uma partida (0 ganhaste, 1 perdeste, -1 empate), guarda, e diz o que mudou.
func acabar(vencedor: int) -> Dictionary:
	var antes := tacas
	var topo := recorde
	var de := arena()
	if not completa():  # chegado à meta, as taças param até haver outra arena
		if vencedor == 0:
			tacas = mini(tacas + VITORIA, META)
		elif vencedor == 1:
			tacas -= perda()
	recorde = maxi(recorde, tacas)
	var cartas := []
	for t in PREMIOS:
		if t > topo and t <= recorde:
			cartas.append(PREMIOS[t])
	guardar()
	return {"antes": antes, "depois": tacas, "cartas": cartas, "arena": arena() if arena() > de else -1, "meta": topo < META and completa()}
