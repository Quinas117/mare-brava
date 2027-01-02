class_name Partida
extends RefCounted
## Regras da partida. Não sabe nada de ecrã, por isso também corre nos testes.

const L := 32.0
const A := 14.0
const MARGEM_E := 15.0
const MARGEM_D := 17.0
const PASSO := 1.0 / 30.0
const DURACAO := 180.0
const QUEDA_MOLHO := 0.55  # segundos entre jogar a Francesinha e o molho cair
const EM_EDIFICIOS := 0.4  # parte do dano do Elétrico e da Francesinha que passa para torres e caravelas
const NEVOA := 0.9         # segundos sumido
const ALCANCE_NEVOA := 5.5
const GESTO := 1.1         # segundos que o Zé Povinho leva a fazer o manguito
const FURIA := 3.0         # segundos que o manguito deixa os inimigos atrás dele
const LANCO := 0.4         # segundos entre o Baleeiro armar o braço e o arpão acertar
const PUXAO := 9.0         # casas por segundo de quem vem pela corda
const PASSO_RASTO := 0.7   # casas entre dois bocados de queijo no chão
const DESVIO := 0.05       # casas por passo com que quem anda contorna quem tem à frente
const ENCHENTE := 0.06     # casas por passo com que a maré a subir leva as tropas para a margem
const EXTRA := 90.0  # minuto e meio final, com energia a dobrar
const MAX_ENERGIA := 10.0
const MARE_BAIXA := 20.0
const MARE_ALTA := 25.0
const PASSAGENS := [
	{"y": 2.5, "meia": 1.0, "mare": false},
	{"y": 11.5, "meia": 1.0, "mare": false},
	{"y": 7.0, "meia": 1.1, "mare": true},
]

var falaram: Array[Dictionary] = [{}, {}]  # cartas de cada lado que já disseram a sua fala
var licao := false  # na lição o relógio e a maré não andam, e o castelo inimigo é o de D. Teresa
var t := 0.0
var tropas: Array[Tropa] = []
var tiros: Array[Dictionary] = []
var carris: Array[Dictionary] = []  # elétricos em andamento
var pocas: Array[Dictionary] = []   # molho a ferver no chão
var rastos: Array[Dictionary] = []  # queijo derretido no chão
var eventos: Array[Dictionary] = []
var energia := [5.0, 5.0]
var ganho := [1.0, 1.0]
var mao := [[], []]
var fila := [[], []]
var acabou := false
var vencedor := -1  # -1 = empate
var prolongamento := false
var motivo := ""  # como acabou: "castelo", "torres" ou "vida"
var castelo_acordado := [false, false]
var rng := RandomNumberGenerator.new()
var _id := 0

func _init(semente: int, baralhos: Array, ganhos := [1.0, 1.0]) -> void:
	rng.seed = semente
	ganho = ganhos
	for lado in 2:
		var b: Array = baralhos[lado].duplicate()
		for i in range(b.size() - 1, 0, -1):
			var j := rng.randi_range(0, i)
			var x = b[i]
			b[i] = b[j]
			b[j] = x
		var n := mini(4, b.size() - 1)  # fica sempre pelo menos uma carta "a seguir"
		mao[lado] = b.slice(0, n)
		fila[lado] = b.slice(n)
		_torre("guarita", lado, Vector2(6, 2.5))
		_torre("guarita", lado, Vector2(6, 11.5))
		_torre("castelo", lado, Vector2(2.5, 7))

static func espelho(lado: int, p: Vector2) -> Vector2:
	return Vector2(L - p.x, p.y) if lado == 1 else p

func _nova(tipo: String, d: Dictionary, lado: int, p: Vector2) -> Tropa:
	var u := Tropa.new()
	_id += 1
	u.id = _id
	u.tipo = tipo
	u.d = d
	u.lado = lado
	u.pos = p
	u.antes = p
	u.vida = d.vida
	tropas.append(u)
	return u

func _torre(tipo: String, lado: int, p: Vector2) -> void:
	var u := _nova(tipo, Cartas.TORRES[tipo], lado, espelho(lado, p))
	u.torre = true
	u.edificio = true

func _evento(tipo: String, p := Vector2.ZERO, mais := {}) -> void:
	var e := {"tipo": tipo, "pos": p}
	e.merge(mais)
	eventos.append(e)

## Estado da maré: baixa, segundos até mudar e nível da água (0 a 1).
func mare() -> Dictionary:
	var p := fmod(t + MARE_ALTA - 12.0, MARE_ALTA + MARE_BAIXA)
	var baixa := p >= MARE_ALTA
	var falta := (MARE_ALTA + MARE_BAIXA - p) if baixa else (MARE_ALTA - p)
	var k := minf(1.0, (p - MARE_ALTA if baixa else p) / 2.0)
	return {"baixa": baixa, "falta": falta, "nivel": 1.0 - k if baixa else k}

func mare_baixa() -> bool:
	return fmod(t + MARE_ALTA - 12.0, MARE_ALTA + MARE_BAIXA) >= MARE_ALTA

func tempo_restante() -> float:
	return maxf(0.0, (DURACAO + EXTRA if prolongamento else DURACAO) - t)

func energia_dupla() -> bool:
	return prolongamento

func torres(lado: int) -> Array[Tropa]:
	return tropas.filter(func(u): return u.torre and u.lado == lado)

func pontos(lado: int) -> int:
	var n := 3
	for u in tropas:
		if u.torre and u.lado != lado:
			n -= 1
	return n

func limite(lado: int, y: float) -> float:
	for u in tropas:
		if u.tipo == "guarita" and u.lado != lado and (u.pos.y < A / 2) == (y < A / 2):
			return MARGEM_E - 0.3
	return 22.0  # terreno ganho ao derrubar a guarita desse lado

func pode_por(lado: int, p: Vector2, carta := "caretos") -> bool:
	if p.y < 0.3 or p.y > A - 0.3 or p.x < 0.3 or p.x > L - 0.3:
		return false
	var d: Dictionary = Cartas.CARTAS[carta]
	var tipo: String = d.get("tipo", "tropa")
	if tipo in ["cura", "molho", "linha"]:
		return true
	var x := espelho(lado, p).x
	if x > limite(lado, p.y) or (x > MARGEM_E - 0.3 and x < MARGEM_D + 0.3):
		return false
	var folga: float = d.raio if tipo == "edificio" else 0.1
	for u in tropas:
		if u.edificio and u.pos.distance_to(p) < u.raio + folga:
			return false
	return true

func jogar(lado: int, casa: int, p: Vector2) -> bool:
	if acabou or casa < 0 or casa >= mao[lado].size():
		return false
	var carta: String = mao[lado][casa]
	var d: Dictionary = Cartas.CARTAS[carta]
	if energia[lado] < d.custo or not pode_por(lado, p, carta):
		return false
	energia[lado] -= d.custo
	fila[lado].append(carta)
	mao[lado][casa] = fila[lado].pop_front()
	if not falaram[lado].has(carta):  # cada carta só fala da primeira vez que entra, em cada partida
		falaram[lado][carta] = true
		_evento("fala", p, {"lado": lado, "quem": carta})  # só para o som: não mexe nas regras
	match d.get("tipo", "tropa"):
		"cura":
			for u in tropas:
				if u.lado == lado and not u.edificio and u.pos.distance_to(p) < d.raio + u.raio:
					u.vida = minf(u.d.vida, u.vida + d.cura)
			_evento("cura", p, {"raio": d.raio})
			return true
		"molho":
			pocas.append({"pos": p, "lado": lado, "d": d, "falta": d.dura + QUEDA_MOLHO, "caiu": false})
			_evento("molho", p, {"lado": lado, "raio": d.raio, "dura": d.dura})
			return true
		"linha":
			carris.append({"pos": p, "antes": p, "lado": lado, "rumo": -1.0 if lado == 1 else 1.0, "falta": d.comprimento, "d": d, "feitos": {}, "quem": carta, "pingo": 0.0})
			_evento(carta, p, {"lado": lado})
			return true
		"edificio":
			var u := _nova(carta, d, lado, p)
			u.edificio = true
			u.chegada = 1.0
		_:
			var grupo := {}
			for i in d.quantos:
				var desvio := Vector2.ZERO
				if d.quantos > 1:
					desvio = Vector2.from_angle(TAU * i / d.quantos) * (0.3 + d.quantos * 0.09)
				var q := p + desvio
				q.y = clampf(q.y, 0.3, A - 0.3)
				var u := _nova(carta, d, lado, q)
				u.chegada = 1.0
				u.grupo = grupo
	_evento("entrada", p, {"lado": lado})
	return true

func passo() -> void:
	if acabou:
		return
	var antes_baixa := mare_baixa()
	if not licao:
		t += PASSO
	if mare_baixa() != antes_baixa:
		_evento("mare", Vector2.ZERO, {"baixa": not antes_baixa})
	for lado in 2:
		energia[lado] = minf(MAX_ENERGIA, energia[lado] + PASSO / 2.6 * ganho[lado] * (2.0 if energia_dupla() else 1.0))
	for u in tropas:
		u.antes = u.pos
	for u in tropas:
		_agir(u)
	_afastar()
	_mover_tiros()
	_mover_carris()
	_ferver()
	_colar()
	for u in tropas:
		if u.vida <= 0 and u.d.has("renasce") and not u.renasceu:
			u.renasceu = true
			u.a_renascer = true
			u.puxado = false
			u.vida = u.d.vida * u.d.renasce
			u.chegada = 1.2
			_evento("renascer", u.pos, {"lado": u.lado})
		elif u.vida <= 0:
			_evento("torre" if u.torre else "queda", u.pos, {"lado": u.lado, "quem": u.tipo})
			if u.tipo == "guarita" and not castelo_acordado[u.lado]:
				castelo_acordado[u.lado] = true
				_evento("acordar", espelho(u.lado, Vector2(2.5, 7)), {"lado": u.lado})
		elif u.torre and u.fase() > u.estrago:
			u.estrago = u.fase()
			_evento("estrago", u.pos, {"lado": u.lado, "quem": u.tipo, "fase": u.estrago})  # só para o aspeto e o som: não mexe nas regras
	tropas = tropas.filter(func(u): return u.vida > 0)
	_arbitrar()

func _agir(u: Tropa) -> void:
	u.anda = false
	u.golpe = maxf(0, u.golpe - PASSO)
	u.dor = maxf(0, u.dor - PASSO)
	u.queima = maxf(0, u.queima - PASSO)
	u.rodeio = maxf(0, u.rodeio - PASSO)
	if u.vida <= 0:
		return
	if u.tipo == "castelo" and not castelo_acordado[u.lado]:
		return  # só defende depois de cair uma das guaritas
	if _na_enchente(u):
		return
	if u.chegada > 0:
		u.chegada -= PASSO
		return
	u.a_renascer = false
	if u.d.has("dura"):
		u.vida -= u.d.vida / u.d.dura * PASSO
	if u.d.has("incentivo"):
		for a in tropas:
			if a.lado == u.lado and a != u and not a.edificio and a.pos.distance_to(u.pos) < u.d.incentivo:
				a.pressa = 0.2
	u.lento = maxf(0, u.lento - PASSO)
	u.pressa = maxf(0, u.pressa - PASSO)
	if u.puxado:
		_vir_na_corda(u)
		return
	if _preso(u) or _a_segurar(u) or u.d.has("manguito") and _no_manguito(u):
		return
	_acalmar(u)
	if u.d.has("canastra"):
		_da_canastra(u)
	if u.d.has("arpao") and _no_arpao(u):
		return
	if u.d.has("nevoeiro") and u.provocado <= 0 and _no_nevoeiro(u):
		return
	var ritmo := u.ritmo()
	u.espera -= PASSO * ritmo
	u.procura -= PASSO
	if u.provocado > 0:
		u.alvo = u.provocador
	elif u.procura <= 0 or u.alvo == null or u.alvo.vida <= 0 or u.alvo.nevoa > 0:
		u.alvo = _procurar(u)
		u.procura = 0.25
	var g := u.alvo
	if g == null:
		return
	if u.pos.distance_to(g.pos) - u.raio - g.raio <= u.d.alcance:
		if u.espera <= 0:
			u.espera = u.d.ritmo
			u.golpe = 0.3
			_bater(u, g)
		return
	if u.d.vel <= 0:
		return
	var destino := _caminho(u, g)
	if u.d.get("balanco", false):
		u.balanco = minf(1.0, u.balanco + PASSO * 0.4)
	u.rumo = u.pos.direction_to(destino)
	u.pos = u.pos.move_toward(destino, u.d.vel * u.passada() * PASSO)
	u.anda = true

## A maré subiu com a tropa a meio do banco de areia: a água leva-a para a margem mais próxima. Devolve se vai na água.
func _na_enchente(u: Tropa) -> bool:
	if u.edificio or u.voa() or u.puxado or u.nevoa > 0 or _margem(u.pos.x) != 0 or mare_baixa():
		return false
	var c := _passagem(u.pos.y)
	if not c.is_empty() and not c.mare:
		return false  # vai numa ponte
	u.rumo = Vector2(-1.0 if u.pos.x < L / 2 else 1.0, 0)
	u.pos.x = move_toward(u.pos.x, MARGEM_E if u.rumo.x < 0 else MARGEM_D, ENCHENTE)
	u.anda = true
	return true

## Agarrado por um Forcado. Solta-se quando passa o tempo ou quando cai quem o agarra.
func _preso(u: Tropa) -> bool:
	if u.preso <= 0:
		return false
	u.preso -= PASSO
	if u.preso > 0 and u.preso_por.vida > 0:
		return true
	u.preso = 0.0
	u.preso_por = null
	return false

func _a_segurar(u: Tropa) -> bool:
	if u.segura != null and (u.segura.vida <= 0 or u.segura.preso_por != u):
		u.segura = null
	return u.segura != null

## Zé Povinho: faz o manguito a quem estiver à volta, e todos largam o que faziam para irem atrás dele. Devolve se está parado a fazê-lo.
func _no_manguito(u: Tropa) -> bool:
	u.salto -= PASSO
	u.gesto = maxf(0, u.gesto - PASSO)
	if u.salto <= 0:
		for e in tropas:
			if e.lado == u.lado or e.edificio or e.vida <= 0 or e.nevoa > 0 or e.chegada > 0 or e.pos.distance_to(u.pos) > u.d.provoca + e.raio:
				continue
			e.provocado = FURIA
			e.provocador = u
			u.gesto = GESTO
		if u.gesto > 0:
			u.salto = u.d.manguito
			_evento("manguito", u.pos, {"lado": u.lado, "raio": u.d.provoca})
	return u.gesto > 0

## Varina: de tempos a tempos salta-lhe uma sardinha da canastra, para o lado da frente.
func _da_canastra(u: Tropa) -> void:
	u.salto += PASSO
	if u.salto < u.d.canastra:
		return
	u.salto = 0.0
	var rumo := 1.0 if u.lado == 0 else -1.0
	var q := _firme(u.pos + Vector2(rumo * 0.8, 0.5 if u.id % 2 else -0.5), u.pos)
	var s := _nova("sardinhas", Cartas.CARTAS.sardinhas, u.lado, q)
	s.chegada = 0.7
	s.salta_de = u.pos
	_evento("sardinha", q, {"lado": u.lado})

## O mesmo sítio, ou outro ali ao lado se este calhar na água.
func _firme(q: Vector2, perto: Vector2) -> Vector2:
	if _margem(q.x) == 0 and not PASSAGENS.any(func(c): return absf(q.y - c.y) <= c.meia and (not c.mare or mare_baixa())):
		q.x = perto.x if _margem(perto.x) == 0 else (MARGEM_E if perto.x < L / 2 else MARGEM_D)
		if _margem(perto.x) == 0:  # ele próprio vai numa ponte
			q.y = perto.y
	return q.clamp(Vector2(0.3, 0.3), Vector2(L - 0.3, A - 0.3))

## Baleeiro: arma o braço, lança o arpão ao inimigo mais afastado que alcança e puxa-o. Devolve se está ocupado com isso.
func _no_arpao(u: Tropa) -> bool:
	if u.fisga == null:
		u.salto -= PASSO
		if u.salto > 0 or u.provocado > 0:
			return false
		u.fisga = _pesca(u)
		if u.fisga == null:
			return false
		u.arpoa = 0.0
	u.arpoa += PASSO
	var e := u.fisga
	if u.arpoa < LANCO:
		return true
	if e.puxado and e.preso_por == u and e.vida > 0:
		return true
	if u.arpoa - PASSO < LANCO and _pescavel(u, e, u.d.arpao + 1.5):
		_puxar(u, e)
		return true
	u.salto = maxf(u.salto, 0.5)  # se falhou, tenta outra vez daqui a pouco
	u.arpoa = 0.0
	u.fisga = null
	u.alvo = e if e.vida > 0 and e.nevoa <= 0 else null
	u.procura = 0.25
	u.espera = minf(u.espera, 0.3)
	return false

func _pescavel(u: Tropa, e: Tropa, ate: float) -> bool:
	return e.lado != u.lado and not e.edificio and e.vida > 0 and e.nevoa <= 0 and e.chegada <= 0 and not e.puxado and e.preso <= 0 and _alcanca(u.d, e) and e.pos.distance_to(u.pos) <= ate

func _pesca(u: Tropa) -> Tropa:
	var longe: Tropa = null
	var dist := 2.0  # a quem já está ao pé bate-lhe, não precisa de o puxar
	for e in tropas:
		if _pescavel(u, e, u.d.arpao) and e.pos.distance_to(u.pos) > dist:
			dist = e.pos.distance_to(u.pos)
			longe = e
	return longe

func _puxar(u: Tropa, e: Tropa) -> void:
	u.salto = u.d.corda
	e.puxado = true
	e.preso_por = u
	e.cais = _firme(u.pos + u.pos.direction_to(e.pos) * (u.raio + e.raio + 0.25), u.pos)
	e.balanco = 0
	if e.segura != null:  # larga quem agarrava
		e.segura.preso = 0.0
		e.segura = null
	if e.fisga != null:
		e.fisga = null
		e.arpoa = 0.0
	e.magoar(u.d.dano)
	_evento("arpao", e.pos, {"lado": u.lado})

## Vem pelo ar até ao Baleeiro, mesmo por cima do rio. Se ele cair entretanto, acaba o voo na mesma, para não ficar na água.
func _vir_na_corda(u: Tropa) -> void:
	u.pos = u.pos.move_toward(u.cais, PUXAO * PASSO)
	if u.pos.distance_to(u.cais) < 0.01:
		u.puxado = false
		u.preso_por = null
		u.alvo = null
		u.procura = 0.0
		u.espera = maxf(u.espera, 0.5)  # fica um instante atordoado

func _acalmar(u: Tropa) -> void:
	if u.provocado <= 0:
		return
	u.provocado -= PASSO
	if u.provocado <= 0 or u.provocador.vida <= 0:
		u.provocado = 0.0
		u.provocador = null
		u.alvo = null

## Dom Sebastião: some, e volta atrás do inimigo mais recuado que tiver à vista. Devolve se está sumido.
func _no_nevoeiro(u: Tropa) -> bool:
	if u.nevoa > 0:
		u.nevoa = maxf(0, u.nevoa - PASSO)
		if u.nevoa > 0:
			return true
		if u.presa == null or u.presa.vida <= 0 or u.presa.nevoa > 0:
			u.presa = _presa(u)  # a primeira já caiu: vai a outra
		if u.presa != null:
			u.pos = _atras(u, u.presa)
			u.antes = u.pos
			u.alvo = u.presa
			u.procura = 0.25
			u.espera = 0.45  # tempo de o ver chegar antes do primeiro golpe
		u.presa = null
		_evento("aparece", u.pos, {"lado": u.lado})
		return false
	u.salto -= PASSO
	if u.salto > 0:
		return false
	u.presa = _presa(u)
	if u.presa == null:
		return false
	u.salto = u.d.nevoeiro
	u.nevoa = NEVOA
	_evento("some", u.pos, {"lado": u.lado})
	return true

## O inimigo mais recuado, no campo dele, que o Dom Sebastião alcança pelo nevoeiro.
func _presa(u: Tropa) -> Tropa:
	var escolhida: Tropa = null
	var melhor := -INF
	for e in tropas:
		if e.lado == u.lado or e.edificio or e.vida <= 0 or e.nevoa > 0 or e.chegada > 0 or not _alcanca(u.d, e) or e.pos.distance_to(u.pos) > ALCANCE_NEVOA:
			continue
		var fundo := e.pos.x if u.lado == 0 else -e.pos.x
		if fundo > melhor:
			melhor = fundo
			escolhida = e
	return escolhida

## Lugar nas costas de e, sempre em chão firme.
func _atras(u: Tropa, e: Tropa) -> Vector2:
	var rumo := 1.0 if u.lado == 0 else -1.0
	var q := e.pos + Vector2(rumo * (u.raio + e.raio + 0.3), 0)
	if _margem(q.x) == 0 and not PASSAGENS.any(func(c): return absf(q.y - c.y) <= c.meia and (not c.mare or mare_baixa())):
		q.x = MARGEM_D if rumo > 0 else MARGEM_E
	return q.clamp(Vector2(0.3, 0.3), Vector2(L - 0.3, A - 0.3))

func _procurar(u: Tropa) -> Tropa:
	var fixa: bool = u.d.vel <= 0
	var visao: float = u.d.alcance + u.raio if fixa else 5.5
	if u.alvo != null and u.alvo.vida > 0 and u.alvo.nevoa <= 0 and u.pos.distance_to(u.alvo.pos) - u.raio - u.alvo.raio <= u.d.alcance:
		return u.alvo
	var perto: Tropa = null
	var dp := INF
	var longe: Tropa = null
	var dl := INF
	for e in tropas:
		if e.lado == u.lado or e.vida <= 0 or e.nevoa > 0 or not _alcanca(u.d, e):
			continue
		var dist: float = u.pos.distance_to(e.pos) - e.raio
		if dist < visao and dist < dp:
			dp = dist
			perto = e
		if e.torre and dist < dl:
			dl = dist
			longe = e
	if perto != null or fixa:
		return perto
	return longe

static func _alcanca(d: Dictionary, e: Tropa) -> bool:
	return e.edificio if d.alvo == "torres" else (not e.voa() or d.get("ar", false))

static func _margem(x: float) -> int:
	return -1 if x <= MARGEM_E else (1 if x >= MARGEM_D else 0)

## A ponte ou o banco de areia que passa nesta altura do campo, ou nada se ali só houver água.
static func _passagem(y: float) -> Dictionary:
	for c in PASSAGENS:
		if absf(y - c.y) <= c.meia + 0.05:
			return c
	return {}

## O rio só se passa pelas pontes ou, na maré baixa, pelo banco de areia.
func _caminho(u: Tropa, g: Tropa) -> Vector2:
	if u.voa():
		return g.pos
	var a := _margem(u.pos.x)
	var b := _margem(g.pos.x)
	if a == 0:
		if b == 0:
			if _passagem(g.pos.y) == _passagem(u.pos.y):
				return g.pos
			b = -1 if u.pos.x < L / 2 else 1  # o alvo está noutra ponte: sai desta pelo lado mais perto
		return Vector2(MARGEM_E - 0.2 if b < 0 else MARGEM_D + 0.2, u.pos.y)
	var ca := MARGEM_E if a < 0 else MARGEM_D
	if a == b:
		if absf(g.pos.y - u.pos.y) > 0.6 and absf(g.pos.x - ca) < 0.2:
			return Vector2(ca + a * 0.2, g.pos.y)  # vai por terra, sem pisar a beira da água
		return g.pos
	var la := MARGEM_D if a < 0 else MARGEM_E
	var melhor := {}
	var baixa := mare_baixa()
	if b == 0:  # o alvo está a meio do rio: só serve a passagem dele
		melhor = _passagem(g.pos.y)
		if melhor.is_empty() or melhor.mare and not baixa:
			return Vector2(ca + a * 0.15, g.pos.y)  # espera-o na margem
	else:
		var md := INF
		for c in PASSAGENS:
			if c.mare and not baixa:
				continue
			var dist: float = u.pos.distance_to(Vector2(ca, c.y)) + g.pos.distance_to(Vector2(la, c.y))
			if dist < md:
				md = dist
				melhor = c
	var beira := absf(u.pos.x - ca)
	# quem já ia a entrar só volta a alinhar-se se o empurrarem bem para fora da entrada
	var folga: float = melhor.meia + 0.2 if u.rumo.x * -a > 0.9 else melhor.meia * 0.75
	if absf(u.pos.y - melhor.y) <= folga and beira < 0.6:
		return Vector2(la - a * 0.3, u.pos.y)
	return Vector2(ca + a * minf(beira, 0.15), melhor.y + clampf(u.pos.y - melhor.y, -melhor.meia * 0.6, melhor.meia * 0.6))

func _bater(u: Tropa, g: Tropa) -> void:
	var dano: float = u.d.dano * (2.0 if u.balanco > 0.9 else 1.0)
	u.balanco = 0
	if u.d.has("agarra") and not u.grupo.has("pega") and not g.edificio and g.preso <= 0 and not g.puxado:
		u.grupo.pega = true
		u.segura = g
		g.preso = u.d.agarra
		g.preso_por = u
		g.balanco = 0
		_evento("pega", (u.pos + g.pos) / 2, {"lado": u.lado})
		return
	_evento("golpe", u.pos, {"quem": u.tipo, "forte": dano > 100})
	if u.d.get("tiro", false):
		tiros.append({"inicio": u.pos, "pos": u.pos, "antes": u.pos, "alvo": g, "dano": dano, "lado": u.lado, "de": u.tipo, "d": u.d, "forte": dano > 100, "fim": false})
	elif u.d.has("area"):
		_rebentar(u.lado, u.pos, u.d, dano)
		_evento("varrer", u.pos, {"raio": u.d.area})
	else:
		g.magoar(dano)
		_evento("toque", (u.pos + g.pos) / 2, {"forte": dano > 100})

func _rebentar(lado: int, p: Vector2, d: Dictionary, dano: float) -> void:
	for e in tropas:
		if e.lado != lado and e.vida > 0 and e.nevoa <= 0 and _alcanca(d, e) and e.pos.distance_to(p) < d.area + e.raio:
			e.magoar(dano)
			if d.has("lento"):
				e.lento = d.lento

func _mover_carris() -> void:
	for c in carris:
		c.antes = c.pos
		var v: float = c.d.rapidez * PASSO
		c.pos.x += c.rumo * v
		c.falta -= v
		if c.d.has("rasto"):
			c.pingo -= v
			if c.pingo <= 0:
				c.pingo = PASSO_RASTO
				rastos.append({"pos": c.pos, "lado": c.lado, "raio": c.d.raio, "falta": c.d.rasto})
				_evento("rasto", c.pos, {"raio": c.d.raio, "dura": c.d.rasto})
		for u in tropas:
			if u.lado == c.lado or u.voa() or u.vida <= 0 or u.nevoa > 0 or u.puxado or absf(u.pos.y - c.pos.y) > c.d.raio + u.raio * 0.5 or absf(u.pos.x - c.pos.x) > 1.1 + u.raio:
				continue
			if not c.feitos.has(u.id):
				c.feitos[u.id] = true
				u.magoar(c.d.dano * (EM_EDIFICIOS if u.edificio else 1.0))
				u.balanco = 0
				_evento("toque", u.pos, {"forte": true})
			if not u.edificio and c.d.has("empurra"):
				u.pos.x += c.rumo * v * (0.15 if u.raio > 0.6 else 0.45)
	carris = carris.filter(func(c): return c.falta > 0 and c.pos.x > 0 and c.pos.x < L)

## O molho magoa ao cair; depois fica no chão, a queimar e a abrandar quem lá está.
func _ferver() -> void:
	for c in pocas:
		c.falta -= PASSO
		if not c.caiu:
			if c.falta > c.d.dura:
				continue
			c.caiu = true
			_evento("molho_cai", c.pos, {"raio": c.d.raio, "dura": c.d.dura})
			for u in _no_molho(c):
				u.magoar(c.d.dano * (EM_EDIFICIOS if u.edificio else 1.0))
		for u in _no_molho(c):
			u.lento = 0.3
			u.queima = 0.2
			u.vida -= c.d.queima * PASSO * (EM_EDIFICIOS if u.edificio else 1.0)
	pocas = pocas.filter(func(c): return c.falta > 0)

## O queijo derretido prende os pés a quem anda no chão.
func _colar() -> void:
	for c in rastos:
		c.falta -= PASSO
		for u in tropas:
			if u.lado != c.lado and not u.edificio and not u.voa() and u.nevoa <= 0 and not u.puxado and u.pos.distance_to(c.pos) < c.raio + u.raio * 0.5:
				u.lento = maxf(u.lento, 0.3)
	rastos = rastos.filter(func(c): return c.falta > 0)

func _no_molho(c: Dictionary) -> Array[Tropa]:
	return tropas.filter(func(u): return u.lado != c.lado and u.vida > 0 and u.nevoa <= 0 and not u.a_renascer and u.pos.distance_to(c.pos) < c.d.raio + u.raio)

func _mover_tiros() -> void:
	for s in tiros:
		s.antes = s.pos
		s.pos = s.pos.move_toward(s.alvo.pos, 11.0 * PASSO)
		if s.pos.distance_to(s.alvo.pos) < 0.05:
			s.fim = true
			if s.d.has("area"):
				_rebentar(s.lado, s.pos, s.d, s.dano)
				_evento("varrer", s.pos, {"raio": s.d.area})
			elif s.alvo.vida > 0:
				s.alvo.magoar(s.dano)
			_evento("toque", s.pos, {"forte": s.forte})
	tiros = tiros.filter(func(s): return not s.fim)

func _afastar() -> void:
	var quantas := tropas.size()
	for i in quantas:
		var a := tropas[i]
		if a.nevoa > 0 or a.puxado:
			continue
		var fixa := a.edificio
		var no_ar := a.voa()
		var raio := a.raio
		for j in range(i + 1, quantas):
			var b := tropas[j]
			var v := b.pos - a.pos
			var minimo := raio + b.raio
			if absf(v.x) > minimo or absf(v.y) > minimo:  # longe: é o caso de quase todos os pares
				continue
			if b.nevoa > 0 or b.puxado or (fixa and b.edificio) or no_ar != b.voa():
				continue
			if not fixa and not b.edificio:
				minimo *= 0.85
			if v.length_squared() >= minimo * minimo:
				continue
			if v.length() < 0.01:
				v = Vector2(0.01, 0.01 if a.id % 2 else -0.01)
			var n := v.normalized()
			var falta := minimo - v.length()
			if a.edificio or b.edificio:  # contorna a torre em vez de ficar presa
				var u := b if a.edificio else a
				var fora := n if a.edificio else -n
				var volta := signf(fora.y) if absf(fora.y) > 0.01 else (1.0 if u.id % 2 else -1.0)
				var e := a if a.edificio else b
				u.pos += fora * falta
				if u.anda and u.rodeio <= 0:
					_entalado(u, e)
				if u.rodeio > 0:
					if u.rodeia == e:
						u.pos += fora.orthogonal() * u.sentido * 0.07
				elif u.anda:
					u.pos.y += volta * 0.03
			else:
				var ma := raio * raio
				var mb := b.raio * b.raio
				var k := minf(falta, 0.12) / (ma + mb)
				a.pos -= n * k * mb
				b.pos += n * k * ma
				# de frente ninguém passava: quem anda contorna quem tem à frente, e o mais leve é o que mais se desvia
				var contra := maxf(n.dot(a.rumo) if a.anda else 0.0, -n.dot(b.rumo) if b.anda else 0.0)
				if contra > 0.3 and not (a.anda and b.anda and a.rumo.dot(b.rumo) > 0.3):  # quem segue no mesmo sentido vai em fila
					var frente := a.rumo if a.anda else -b.rumo
					var lado := n.orthogonal() * (-1.0 if frente.cross(n) >= 0 else 1.0)
					var desvio := lado * DESVIO * contra / (ma + mb)
					a.pos -= desvio * mb
					b.pos += desvio * ma
	for u in tropas:
		if u.edificio:
			continue
		u.pos = u.pos.clamp(Vector2(0.3, 0.3), Vector2(L - 0.3, A - 0.3))
		if not u.voa() and not u.puxado and _margem(u.pos.x) == 0:
			_segurar_na_passagem(u)

## Entre dois edifícios encostados não há passagem: escolhe um e dá-lhe a volta pelo lado de fora.
func _entalado(u: Tropa, e: Tropa) -> void:
	for o in tropas:
		if o.edificio and o != e and o.vida > 0 and o.pos.distance_to(u.pos) < o.raio + u.raio + 0.05 and o.pos.distance_to(e.pos) < o.raio + e.raio + u.raio * 2:
			u.rodeia = e if e.raio >= o.raio else o
			var outro := o if u.rodeia == e else e
			var fora := u.rodeia.pos.direction_to(u.pos)
			u.sentido = 1.0 if fora.orthogonal().dot(u.pos - outro.pos) > 0 else -1.0
			u.rodeio = 4.0
			return

func _segurar_na_passagem(u: Tropa) -> void:
	for c in PASSAGENS:
		var fora: float = absf(u.pos.y - c.y)
		if c.mare and fora <= c.meia + 0.4 and not mare_baixa():
			if minf(u.pos.x - MARGEM_E, MARGEM_D - u.pos.x) > ENCHENTE:
				return  # apanhado a meio: a enchente leva-o
			break  # empurrado para a beira da água: volta logo para a margem
		if fora <= c.meia:
			return
		if fora <= c.meia + 0.4:
			u.pos.y = c.y + signf(u.pos.y - c.y) * c.meia
			return
	u.pos.x = MARGEM_E if u.pos.x < L / 2 else MARGEM_D

func _arbitrar() -> void:
	var c0 := false
	var c1 := false
	for u in tropas:
		if u.torre and u.tipo == "castelo":
			if u.lado == 0:
				c0 = true
			else:
				c1 = true
	if not c0 or not c1:
		motivo = "castelo"
		_fim(0 if c0 else (1 if c1 else -1))
	elif t >= DURACAO + EXTRA:
		if pontos(0) != pontos(1):
			motivo = "torres"
			_fim(0 if pontos(0) > pontos(1) else 1)
		else:  # perde quem tiver a torre com menos vida
			motivo = "vida"
			var dif := mais_fraca(0) - mais_fraca(1)
			_fim(-1 if absf(dif) < 0.5 else (0 if dif > 0 else 1))
	elif t >= DURACAO and not prolongamento:
		prolongamento = true
		_evento("prolongamento")

## Vida da torre mais estragada.
func mais_fraca(lado: int) -> float:
	var m := INF
	for u in torres(lado):
		m = minf(m, u.vida)
	return m

func _fim(quem: int) -> void:
	acabou = true
	vencedor = quem
	_evento("fim")
