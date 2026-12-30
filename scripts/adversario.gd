class_name Adversario
extends RefCounted
## Joga pelas mesmas regras que tu: vê a própria mão e só usa Partida.jogar().

const CARA := 5  # a partir deste custo é preciso guardar energia de propósito, senão a carta nunca sai da mão

## poupa: probabilidade de guardar a energia para uma carta cara, sorteada depois de cada ataque.
const NIVEIS := {
	"calmo": {"nome": "Mar calmo", "reacao": 2.0, "ganho": 0.85, "ataque": 8.5, "juizo": 0.5, "poupa": 0.5},
	"vivo": {"nome": "Mar vivo", "reacao": 1.2, "ganho": 1.0, "ataque": 7.5, "juizo": 0.75, "poupa": 0.5},
	"bravo": {"nome": "Mar bravo", "reacao": 0.5, "ganho": 1.12, "ataque": 6.5, "juizo": 1.0, "poupa": 0.5},
}

var p: Partida
var lado := 1
var nivel: Dictionary
var espera := 2.0
var a_poupar := false

func _init(partida: Partida, meu_lado: int, qual: String) -> void:
	p = partida
	lado = meu_lado
	nivel = NIVEIS[qual]
	a_poupar = p.rng.randf() < nivel.poupa

## Baralho ao acaso, mas jogável: tem cerco, defesa contra o ar e tropas de chão.
static func baralho(rng: RandomNumberGenerator, cartas: Array = Cartas.CARTAS.keys()) -> Array:
	while true:
		var b := cartas.duplicate()
		for i in range(b.size() - 1, 0, -1):
			var j := rng.randi_range(0, i)
			var x = b[i]
			b[i] = b[j]
			b[j] = x
		b = b.slice(0, Cartas.TAMANHO_BARALHO)
		var cerco := b.filter(func(c): return Cartas.CARTAS[c].get("cerco", false)).size()
		var ar := b.filter(func(c): return Cartas.CARTAS[c].get("ar", false)).size()
		if cerco >= 1 and ar >= 2:
			return b
	return Cartas.BARALHO

func passo() -> void:
	espera -= Partida.PASSO
	if espera > 0 or p.acabou:
		return
	espera = nivel.reacao * p.rng.randf_range(0.7, 1.3)
	_pensar()

func _x(u: Tropa) -> float:  # distância ao meu fundo do campo
	return Partida.espelho(lado, u.pos).x

func _peso(u: Tropa) -> float:
	return float(u.d.custo) / u.d.quantos * (0.5 + 0.5 * u.vida / u.d.vida)

func _defende(d: Dictionary) -> bool:
	return d.get("tipo", "tropa") in ["tropa", "edificio"] and d.alvo != "torres"

func _por(casa: int, x: float, y: float) -> bool:
	for i in 12:
		var q := Vector2(x, y) + Vector2(p.rng.randf_range(-0.25, 0.25), p.rng.randf_range(-0.25, 0.25)) * i
		q = q.clamp(Vector2(0.6, 0.6), Vector2(Partida.L - 0.6, Partida.A - 0.6))
		if p.jogar(lado, casa, Partida.espelho(lado, q)):
			return true
	return false

func _pensar() -> void:
	var opcoes := []
	for i in p.mao[lado].size():
		var d: Dictionary = Cartas.CARTAS[p.mao[lado][i]]
		if d.custo <= p.energia[lado]:
			opcoes.append({"casa": i, "d": d})
	if opcoes.is_empty():
		return
	var atento: bool = p.rng.randf() < nivel.juizo
	if atento and _truques(opcoes):
		return
	if not _defender(opcoes, atento):
		_atacar(opcoes, atento)

## Elétrico, Queijo e Francesinha contra grupos, e pastel de nata para tropas feridas.
func _truques(opcoes: Array) -> bool:
	for o in opcoes:
		var tipo: String = o.d.get("tipo", "tropa")
		if not tipo in ["linha", "cura", "molho"]:
			continue
		var melhor: Tropa = null
		var mv := 0.0
		for c in p.tropas:
			if c.edificio or c.chegada > 0.5 or (c.lado == lado) != (tipo == "cura"):
				continue
			var v := 0.0
			for u in p.tropas:
				if u.edificio or u.lado != c.lado:
					continue
				var parte: float = float(u.d.custo) / u.d.quantos
				if tipo == "cura":
					if u.pos.distance_to(c.pos) < o.d.raio:
						v += parte * minf(o.d.cura, u.d.vida - u.vida) / u.d.vida
				elif tipo == "molho":
					if u.pos.distance_to(c.pos) < o.d.raio:
						v += parte * minf(1.0, (o.d.dano + o.d.queima * o.d.dura * 0.6) / u.vida)
				else:
					var frente := _x(u) - _x(c)
					if not u.voa() and frente > -0.8 and frente < o.d.comprimento - 3.0 and absf(u.pos.y - c.pos.y) < o.d.raio:
						v += parte * minf(1.0, o.d.dano / u.vida)
			if v > mv:
				mv = v
				melhor = c
		if melhor != null and mv >= o.d.custo * 0.85:
			return _por(o.casa, _x(melhor) - (2.0 if tipo == "linha" else 0.0), melhor.pos.y)
	return false

func _defender(opcoes: Array, atento: bool) -> bool:
	var frente: Tropa = null
	for u in p.tropas:
		if u.lado != lado and not u.edificio and u.nevoa <= 0 and _x(u) < 15.5 and (frente == null or _x(u) < _x(frente)):
			frente = u
	if frente == null:
		return false
	var ameaca := 0.0
	var guarda := 0.0
	var quantos := 0
	var gigante := false
	var voam := 0
	for u in p.tropas:
		if u.torre or absf(u.pos.y - frente.pos.y) > 4 or _x(u) > 18:
			continue
		if u.lado != lado:
			ameaca += _peso(u)
			quantos += 1
			gigante = gigante or u.vida > 900
			voam += int(u.voa())
		elif _defende(u.d) and (not frente.voa() or u.d.get("ar", false)):
			guarda += _peso(u)
	if ameaca < 1.5 or guarda >= ameaca * 0.7:  # ameaças pequenas ficam para as torres
		return false
	var melhor = null
	var mv := 0.0
	for o in opcoes:
		if not _defende(o.d):
			continue
		var v: float = 3.0 - o.d.custo * 0.25 + p.rng.randf() * (0.5 if atento else 4.0)
		if quantos >= 3:
			v += 3.0 if o.d.has("area") else -1.0
		if gigante:
			v += o.d.dano * o.d.quantos / o.d.ritmo / 40.0
		if voam > 0:
			v += 2.0 if o.d.get("ar", false) else (-9.0 if voam == quantos else -1.0)
		if v > mv:
			mv = v
			melhor = o
	if melhor == null:
		return false
	var y := frente.pos.y
	if melhor.d.get("tipo", "tropa") == "edificio":
		y = (y + Partida.A / 2) / 2
	return _por(melhor.casa, clampf(_x(frente) - (4.0 if melhor.d.alcance > 2 else 1.5), 2.5, 14.0), y)

func _atacar(opcoes: Array, atento: bool) -> void:
	if p.energia[lado] >= 9.5 and not p.mao[lado].any(func(c): return Cartas.CARTAS[c].get("tipo", "tropa") == "tropa"):
		_desencravar(opcoes)
		return
	var tropas := opcoes.filter(func(o): return o.d.get("tipo", "tropa") == "tropa")
	if a_poupar and p.mao[lado].any(func(c): return _cara(Cartas.CARTAS[c])):
		tropas = tropas.filter(func(o): return _cara(o.d))  # se ainda não chega para nenhuma, espera
	if tropas.is_empty():
		return
	var frente: Tropa = null
	for u in p.tropas:
		if u.lado == lado and u.d.get("cerco", false) and _x(u) > 8 and (frente == null or u.vida > frente.vida):
			frente = u
	if frente != null and p.energia[lado] >= 4 and atento:  # apoia quem já avança
		var apoio := tropas.filter(func(o): return o.d.alvo != "torres")
		apoio.sort_custom(func(a, b): return a.d.custo > b.d.custo)
		for o in apoio:
			if _por(o.casa, minf(14.0, _x(frente) - 2.0), frente.pos.y):
				_atacou()
				return
	if p.energia[lado] < nivel.ataque:
		return
	var cerco := tropas.filter(func(o): return o.d.get("cerco", false))
	if cerco.is_empty() and not a_poupar and atento and p.energia[lado] < 9.5:
		return  # poupa para uma carta de cerco
	var lista := cerco if not cerco.is_empty() and p.rng.randf() < 0.8 else tropas
	var o: Dictionary = lista[p.rng.randi_range(0, lista.size() - 1)]
	var y := 2.5 if p.rng.randf() < 0.5 else 11.5
	if atento:
		var fraca := _torre_fraca()
		if fraca.tipo == "guarita" and fraca.vida < fraca.d.vida:
			y = fraca.pos.y
		var m := p.mare()
		if m.baixa and m.falta > 9 and o.d.vel > 1 and p.rng.randf() < 0.4:
			y = 7.0
	if _por(o.casa, 9.0 if o.d.vel < 1 else 13.5, y):
		_atacou()

## Sem nenhuma tropa na mão ficava parado até ser atacado: gasta uma das outras cartas para vir uma nova.
func _desencravar(opcoes: Array) -> void:
	var uteis := opcoes.filter(func(o): return o.d.get("tipo", "tropa") != "cura")  # só há uma carta de cura
	if uteis.is_empty():
		return
	var o: Dictionary = uteis[p.rng.randi_range(0, uteis.size() - 1)]
	if o.d.tipo == "edificio":
		_por(o.casa, 10.0, Partida.A / 2)
		return
	var fraca := _torre_fraca()
	_por(o.casa, _x(fraca) - (o.d.comprimento * 0.7 if o.d.tipo == "linha" else 0.0), fraca.pos.y)

## A guarita inimiga com menos vida ou, se já não houver nenhuma, o castelo.
func _torre_fraca() -> Tropa:
	var fraca: Tropa = null
	for u in p.torres(1 - lado):
		if fraca == null or (u.tipo == "guarita" and (fraca.tipo != "guarita" or u.vida < fraca.vida)):
			fraca = u
	return fraca

func _cara(d: Dictionary) -> bool:
	return d.custo >= CARA and d.get("tipo", "tropa") == "tropa"

func _atacou() -> void:
	a_poupar = p.rng.randf() < nivel.poupa
