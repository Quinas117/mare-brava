class_name Arena
extends Node3D
## Põe em cena as tropas, os tiros e os efeitos. Lê a partida, nunca a altera.

const TAMANHO := {"craque": 1.3, "padeira": 1.3, "caretos": 1.15, "adamastor": 1.2, "mister": 1.25, "viriato": 1.3, "galo": 1.25, "fadista": 1.3, "sardinhas": 1.0, "eletrico": 1.15, "caravela": 1.2, "pastel": 1.6}

## Pó, fumo, espuma e rasto. São centenas por imagem: com campos próprios correm bem mais depressa do que em dicionários.
class Nuvem:
	var pos: Vector3
	var cor: Color
	var v: Vector3
	var tam: float
	var t: float
	var dura: float

class Caco:
	var pos: Vector3
	var rot: Vector3
	var tam: float
	var cor: Color
	var v: Vector3
	var gira: Vector3
	var t: float

var p: Partida
var t := 0.0
var fracao := 0.0
var carta := ""
var rato := Vector2.ZERO
var _tropas := {}   # id da tropa -> nó e rumo
var _bolas: Array[MeshInstance3D] = []
var _linhas: Array[MeshInstance3D] = []
var _cacos: Array[Caco] = []
var _aneis: Array[Dictionary] = []
var _monte: Enxame  # desenha os cacos
var _ar: Enxame     # desenha pó, fumo, espuma e rasto
var _argola: TorusMesh
var _nuvens: Array[Nuvem] = []
var _estrelas: Array[Dictionary] = []
var _aneis_livres: Array[MeshInstance3D] = []  # já usados, à espera de outro efeito
var _estrelas_livres: Array[MeshInstance3D] = []
var _ruinas: Array[Node3D] = []
var _caidos: Array[Dictionary] = []  # figuras realistas a cair
var _sombras := {}                    # figura transparente da carta escolhida
var _fumo := 0.0
var _zonas: Array[MeshInstance3D] = []
var _fantasma: MeshInstance3D
var _mira: MeshInstance3D
var _faixa: MeshInstance3D  # percurso do elétrico
var _clarao: StandardMaterial3D
var _clarao_leve: StandardMaterial3D
var _frio: StandardMaterial3D  # abrandada
var _brio: StandardMaterial3D  # apressada pelo Mister
var _verde: StandardMaterial3D
var _vermelho: StandardMaterial3D
@onready var cenario: Cenario = $"../Cenario"

func _ready() -> void:
	var barro := StandardMaterial3D.new()  # igual a Bonecos.mat, mas com a cor de cada caco
	barro.vertex_color_use_as_albedo = true
	barro.vertex_color_is_srgb = true
	barro.roughness = 0.22
	barro.metallic_specular = 0.5
	barro.rim_enabled = true
	barro.rim = 0.12
	var lasca := PrismMesh.new()
	lasca.size = Vector3(0.22, 0.26, 0.07)
	_monte = Enxame.new(lasca, barro, 600)
	add_child(_monte)
	var baco := _baco(Color.WHITE)
	baco.vertex_color_use_as_albedo = true
	baco.vertex_color_is_srgb = true
	_ar = Enxame.new(Bonecos.bola(1.0, 10), baco, 161)
	_ar.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_ar)
	_argola = _anel(0.86, 1.0)
	_clarao = _luz(Color(1, 0.95, 0.9, 0.22))
	_clarao_leve = _luz(Color(1, 0.85, 0.7, 0.11))
	_frio = _luz(Color(0.25, 0.45, 1, 0.24))
	_brio = _luz(Color(1, 0.75, 0.2, 0.2))
	_verde = _luz(Color(Desenho.VERDE.lightened(0.25), 0.8))
	_vermelho = _luz(Color("d2453b", 0.9))
	for i in 4:
		var z := MeshInstance3D.new()
		var m := PlaneMesh.new()
		m.size = Vector2(15 if i < 2 else 5, 7)
		z.mesh = m
		z.position = Vector3(7.5 if i < 2 else 19.5, 0.02, 3.5 + 7 * (i % 2))
		z.material_override = _luz(Color(Desenho.VERDE, 0.3))
		z.visible = false
		add_child(z)
		_zonas.append(z)
	_fantasma = MeshInstance3D.new()
	_fantasma.transparency = 0.35
	add_child(_fantasma)
	_mira = MeshInstance3D.new()
	_mira.mesh = _anel(0.72, 0.85)
	add_child(_mira)
	_faixa = MeshInstance3D.new()
	var plano := PlaneMesh.new()
	plano.size = Vector2.ONE
	_faixa.mesh = plano
	_faixa.material_override = _luz(Color(Desenho.OCRE, 0.45))
	add_child(_faixa)

func _luz(cor: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = cor
	return m

func _anel(dentro: float, fora: float) -> TorusMesh:
	var m := TorusMesh.new()
	m.inner_radius = dentro
	m.outer_radius = fora
	m.rings = 48
	m.ring_segments = 10
	return m

func ecra(q: Vector2, alto := 0.0) -> Vector2:
	return cenario.camara.unproject_position(Vector3(q.x, alto, q.y))

func casa(e: Vector2) -> Vector2:
	var de := cenario.camara.project_ray_origin(e)
	var dir := cenario.camara.project_ray_normal(e)
	var onde := de - dir * (de.y / dir.y)
	return Vector2(onde.x, onde.z)

func onde_esta(u: Tropa) -> Vector2:
	return u.antes.lerp(u.pos, fracao)

## Guarda a figura para a próxima vez em vez de a apagar.
func _arrumar(x: Dictionary) -> void:
	if x.has("anim"):
		x.no.remove_child(x.fig)
		Realista.recolher(x.fig)
	x.no.queue_free()

func limpar() -> void:
	for x in _tropas.values():
		_arrumar(x)
	_tropas.clear()
	for n in _linhas:
		n.visible = false
	for n in _ruinas:
		n.queue_free()
	_ruinas.clear()
	for c in _caidos:
		_arrumar(c)
	_caidos.clear()
	for a in _aneis:
		_guardar(a.no, _aneis_livres)
	_aneis.clear()
	for e in _estrelas:
		_guardar(e.no, _estrelas_livres)
	_estrelas.clear()
	_cacos.clear()
	_nuvens.clear()
	for e: Enxame in [_monte, _ar]:
		e.comecar()
		e.acabar()

func avancar(dt: float) -> void:
	t += dt
	if p == null:
		return
	cenario.avancar(dt, p.mare().nivel)
	var vivas := {}
	for u in p.tropas:
		vivas[u.id] = true
		_mostrar(u, dt)
	for id in _tropas.keys():
		if not vivas.has(id):
			if _tropas[id].has("anim"):
				Realista.cair(_tropas[id].fig)
				_tropas[id].marca.hide()
				_caidos.append({"no": _tropas[id].no, "fig": _tropas[id].fig, "anim": true, "t": 0.0})
			else:
				_tropas[id].no.queue_free()
			_tropas.erase(id)
	_mover_caidos(dt)
	_mostrar_tiros()
	_fumo = 0.03 if _fumo <= 0 else _fumo - dt
	_mostrar_carris()
	_mover_efeitos(dt)
	_mostrar_escolha()

## Quem perde a vida fica um momento no chão e depois desaparece.
func _mover_caidos(dt: float) -> void:
	for c in _caidos:
		c.t += dt
		c.fig.get_meta("anim").advance(dt)
		if c.t > 1.8:
			c.no.position.y -= dt * 0.9
		if c.t > 2.6:
			_arrumar(c)
	_caidos = _caidos.filter(func(c): return c.t <= 2.6)

func _novo_real(u: Tropa) -> Dictionary:
	var no := Node3D.new()
	add_child(no)
	var x := {"no": no, "rumo": 0.0 if u.lado == 0 else PI, "capa": null, "passo": 0.0}
	if u.torre:
		x.fig = Realista.torre(u.tipo, u.lado)
		x.bandeira = x.fig.get_node_or_null("Bandeira")
	else:
		x.fig = Realista.figura(u.tipo, u.lado, u.pose != INF)  # só as figuras do menu têm pose fixa
		x.fig.rotation.y = PI / 2  # os modelos olham para +z e o rumo 0 é +x
		x.anim = true
		x.marca = Realista.marca(u.lado, 0.95)
		x.marca.position.y = 0.03
		no.add_child(x.marca)
	no.add_child(x.fig)
	x.malhas = x.fig.find_children("*", "MeshInstance3D", true, false)
	return x

func _mostrar_real(u: Tropa, dt: float) -> void:
	if not _tropas.has(u.id):
		_tropas[u.id] = _novo_real(u)
	var x: Dictionary = _tropas[u.id]
	var q := onde_esta(u)
	var capa: Material = _clarao_leve if u.dor > 0.05 else (_frio if u.lento > 0 else (_brio if u.pressa > 0 else null))
	if x.capa != capa:
		x.capa = capa
		for m in x.malhas:
			m.material_overlay = capa
	x.no.position = Vector3(q.x, 0, q.y)
	if u.torre:
		if x.bandeira != null:  # arriada enquanto o castelo não entra na defesa
			x.bandeira.position.y = move_toward(x.bandeira.position.y, 5.1 if p.castelo_acordado[u.lado] else 4.3, dt)
		if u.vida < u.d.vida * 0.45 and fmod(t + u.id * 0.13, 0.26) < dt:
			_nuvem(x.no.position + Vector3(randf_range(-.4, .4), 2.4 if u.tipo == "guarita" else 3.4, randf_range(-.3, .3)), CINZA, 0.36, Vector3(0.5, 1.5, 0), 1.3)
		return
	if q.x > 14.6 and q.x < 17.4 and absf(q.y - 7) > 2:
		x.no.position.y = 0.17
	var para := Vector2.ZERO
	if u.anda:
		para = u.pos - u.antes
	elif u.alvo != null:
		para = u.alvo.pos - u.pos
	if u.pose != INF:
		x.rumo = u.pose
	elif para.length() > 0.001:
		x.rumo = lerp_angle(x.rumo, atan2(-para.y, para.x), minf(1, dt * 9))
	x.no.rotation.y = x.rumo
	if u.chegada > 0:  # entra a descer de um salto
		x.no.position.y += pow(clampf(u.chegada, 0, 1), 2.0) * 3.0
	Realista.animar(x.fig, u, dt)
	if u.anda:
		var antes: float = x.passo
		x.passo += dt / 0.36
		if int(antes) != int(x.passo) and absf(q.x - 16) > 1.3:
			_nuvem(Vector3(q.x, 0.1, q.y), PO, 0.12, Vector3(randf_range(-.4, .4), .4, randf_range(-.3, .3)), 0.4)
	var b: Node3D = x.fig.get_node_or_null("Bola")
	if b != null:  # a bola sai mesmo do pé e só volta quando ele se prepara outra vez
		var tem: bool = u.anda or u.espera < u.d.ritmo * 0.55 or u.alvo == null
		b.visible = tem
		b.scale = Vector3.ONE * (move_toward(b.scale.x, 1.0, dt * 6) if tem else 0.05)
		b.position = Vector3(-0.1, 0.115, 0.6 + (sin(x.passo * PI) * 0.09 if u.anda else 0.0))
		if u.anda:
			b.rotation.x += dt * 9

func _mostrar(u: Tropa, dt: float) -> void:
	if u.torre or Realista.tem(u.tipo):
		_mostrar_real(u, dt)
		return
	if not _tropas.has(u.id):
		var no := MeshInstance3D.new()
		var pecas := Bonecos.pecas(u.tipo, u.lado)
		no.mesh = pecas.corpo
		add_child(no)
		var partes := {}
		for x in pecas.partes:
			var n := MeshInstance3D.new()
			n.mesh = x.malha
			n.position = x.pivo
			no.add_child(n)
			partes[x.nome] = n
		_tropas[u.id] = {"no": no, "rumo": 0.0 if u.lado == 0 or u.torre else PI, "passo": u.id * 0.7, "partes": partes, "pressa": 0.0}
	var x: Dictionary = _tropas[u.id]
	var no: MeshInstance3D = x.no
	var q := onde_esta(u)
	var capa: Material = _clarao if u.dor > 0.05 else (_frio if u.lento > 0 else (_brio if u.pressa > 0 else null))
	if no.material_overlay != capa:
		no.material_overlay = capa
		for n in x.partes.values():
			n.material_overlay = capa
	no.position = Vector3(q.x, 0, q.y)
	if u.edificio:
		if x.partes.has("bandeira"):  # arriada enquanto o castelo não entra na defesa
			var alto := 4.0 if p.castelo_acordado[u.lado] else 3.05
			x.partes.bandeira.position.y = move_toward(x.partes.bandeira.position.y, alto, dt * 1.2)
		if u.torre and u.vida < u.d.vida * 0.45 and fmod(t + u.id * 0.13, 0.26) < dt:  # torre em apuros deita fumo
			_nuvem(no.position + Vector3(randf_range(-.4, .4), 2.4, randf_range(-.3, .3)), CINZA, 0.36, Vector3(0.5, 1.5, 0), 1.3)
		no.scale = Vector3.ONE * (1.0 + u.dor * 0.12) * (1.0 if u.torre else TAMANHO.caravela)
		if u.chegada > 0:
			no.position.y = maxf(0, u.chegada - 0.65) * 14
		if not u.torre:
			no.rotation = Vector3(sin(t * 1.6) * 0.05, x.rumo, 0)
		return
	var tam: float = TAMANHO.get(u.tipo, 1.2)
	var para := Vector2.ZERO
	if u.anda:
		para = u.pos - u.antes
	elif u.alvo != null:
		para = u.alvo.pos - u.pos
	if u.pose != INF:
		x.rumo = u.pose
	elif para.length() > 0.001:
		x.rumo = lerp_angle(x.rumo, atan2(-para.y, para.x), minf(1, dt * 9))
	# figuras de loiça: andam a bambolear, como peças empurradas à mão
	var bambo := 0.0
	var salto := 0.0
	if u.anda:
		var antes: float = x.passo
		x.passo += dt * (5.0 + u.d.vel * 3.5) * (1.0 + u.balanco * 0.6)
		bambo = sin(x.passo) * (0.07 if x.partes.has("perna_a") else 0.15)
		if not u.voa() and int(antes / PI) != int(x.passo / PI) and absf(q.x - 16) > 1.3:  # pó a cada passada
			for i in 3 if u.tipo == "adamastor" else 1:
				_nuvem(Vector3(q.x, 0.12, q.y), PO, 0.34 if u.tipo == "adamastor" else 0.16, Vector3(randf_range(-.5, .5), .5, randf_range(-.3, .3)), 0.45)
		salto = absf(cos(x.passo)) * (0.05 if u.tipo == "adamastor" else 0.13)
	if u.voa():
		salto = 1.1 + sin(t * 4.0 + u.id) * 0.14
		bambo = sin(t * 13.0 + u.id) * 0.1
		if u.a_renascer:  # jaz no chão e volta a subir
			salto = 1.1 * clampf(1 - u.chegada, 0, 1)
			bambo = PI / 2 * clampf(u.chegada, 0, 1)
	elif q.x > 14.6 and q.x < 17.4:
		salto += 0.06
	var golpe := u.golpe / 0.3
	var inclina := -u.balanco * 0.18
	var giro := 0.0
	var frente := 0.0
	match u.tipo:
		"padeira": giro = -golpe * TAU
		"adamastor": inclina -= sin(golpe * PI) * 0.45
		"craque":
			inclina += sin(golpe * PI) * 0.3
			salto += sin(golpe * PI) * 0.16
		"mister", "fadista": inclina += sin(golpe * PI) * 0.22
		"viriato": giro = sin(golpe * PI) * 0.9
		_:
			inclina -= sin(golpe * PI) * 0.4
			frente = sin(golpe * PI) * 0.25
	_mexer(u, x, golpe, dt)
	# respiração, para ninguém ficar completamente parado
	var folego := sin(t * 2.6 + u.id * 1.7) * 0.018
	var esc := Vector3(1 - folego, 1 + folego, 1 - folego) * tam
	if u.chegada > 0 and not u.a_renascer:  # cai do ar e assenta
		var k := 1.0 - u.chegada
		salto += maxf(0, 1.0 - k / 0.35) * 5.0
		var mola := sin(clampf((k - 0.35) / 0.3, 0, 1) * PI) * 0.25
		esc *= Vector3(1 + mola * 0.6, 1 - mola, 1 + mola * 0.6)
	no.position += Vector3(cos(x.rumo), 0, -sin(x.rumo)) * frente + Vector3(0, salto, 0)
	no.basis = Basis(Vector3.UP, x.rumo + giro) * Basis(Vector3.RIGHT, bambo) * Basis(Vector3.BACK, inclina) * Basis.from_scale(esc)

## Mexe pernas, braços e asas. Ângulo positivo leva o membro para a frente.
func _mexer(u: Tropa, x: Dictionary, golpe: float, dt: float) -> void:
	var m: Dictionary = x.partes
	x.pressa = move_toward(x.pressa, 1.0 if u.anda else 0.0, dt * 6)
	var balanca: float = sin(x.passo) * x.pressa
	# "armar" vai de 0 a 1 mesmo antes do golpe: puxa atrás para depois bater
	var armar := 0.0
	if not u.anda and golpe <= 0 and u.chegada <= 0 and u.alvo != null and u.alvo.vida > 0:
		armar = smoothstep(0.0, 1.0, clampf(1.0 - u.espera / 0.35, 0, 1))
	var bate := sin(minf(1, (1 - golpe) * 1.6) * PI / 2) * golpe if golpe > 0 else 0.0
	var pernas := 0.45 if u.tipo == "adamastor" else 0.75
	for k in [["perna_a", 1.0], ["perna_b", -1.0]]:
		if m.has(k[0]):
			m[k[0]].rotation.z = balanca * k[1] * pernas
	match u.tipo:
		"craque":
			# as pernas estão desenhadas a meio da passada; o desvio endireita-as
			m.perna_a.rotation.z += 0.5 - armar * 0.25
			m.perna_b.rotation.z += -0.75 - armar * 1.15 + bate * 2.6
			m.braco_a.rotation.z = -balanca * 0.9 + armar * 0.9 - bate * 1.2
			m.braco_b.rotation.z = balanca * 0.9 - armar * 0.7 + bate * 1.4
			m.braco_a.rotation.x = armar * 0.6 + bate * 0.8
			m.braco_b.rotation.x = -armar * 0.6 - bate * 0.8
			# a bola sai mesmo do pé e só volta quando ele se prepara outra vez
			var tem: bool = u.anda or (golpe <= 0 and u.espera < u.d.ritmo * 0.55)
			m.bola.visible = tem
			m.bola.scale = Vector3.ONE * move_toward(m.bola.scale.x if tem else 0.05, 1.0, dt * 6)
			m.bola.position.x = 0.68 + balanca * 0.14 - armar * 0.1
			m.bola.rotation.z = -x.passo * 1.4
		"padeira":
			m.braco_a.rotation.z = balanca * 0.15 + armar * 0.35 - (1.25 if golpe > 0 else 0.0) * minf(1, golpe * 3)
		"caretos":
			m.braco_a.rotation.z = balanca * 0.4 + armar * 0.8 - bate * 1.9
		"viriato":
			m.braco_a.rotation.z = -balanca * 0.35 + armar * 0.9 - bate * 2.0
		"adamastor":
			for k in [["braco_a", -1.0], ["braco_b", 1.0]]:
				m[k[0]].rotation.z = balanca * k[1] * 0.4 + armar * 2.2 + bate * 1.2
		"mister":
			m.braco_a.rotation.z = balanca * 0.3 + sin(t * 5.0) * 0.18 + bate * 0.9
		"fadista":
			m.braco_b.rotation.z = sin(t * 11.0) * 0.16 + bate * 0.5
		"galo":
			var asa := 0.35 + sin(t * 15.0) * 0.75
			m.asa_a.rotation.x = asa
			m.asa_b.rotation.x = -asa

func _mostrar_tiros() -> void:
	while _bolas.size() < p.tiros.size():
		var n := MeshInstance3D.new()
		add_child(n)
		_bolas.append(n)
	for i in _bolas.size():
		var n := _bolas[i]
		n.visible = i < p.tiros.size()
		if not n.visible:
			continue
		var s: Dictionary = p.tiros[i]
		var q: Vector2 = s.antes.lerp(s.pos, fracao)
		var ja: float = q.distance_to(s.inicio)
		var k := ja / maxf(0.01, ja + q.distance_to(s.alvo.pos))
		var bola: bool = s.de == "craque"
		var arco := sin(k * PI) * (0.9 if bola else 0.4)
		var de_cima: float = {"craque": 0.3, "guarita": 2.5, "castelo": 4.2}.get(s.de, 1.3)
		n.mesh = _malha_bola() if bola else (_malha_nota(s.lado) if s.de == "fadista" else _malha_tiro(s.lado))
		n.material_override = Realista.material("ferro") if s.de in ["guarita", "castelo"] else null
		n.position = Vector3(q.x, lerpf(de_cima, 2.1 if s.alvo.voa() else 1.0, k) + arco, q.y)
		n.scale = Vector3.ONE * (2.4 if s.forte else 1.9) if bola else Vector3.ONE * 1.1
		if bola and _fumo <= 0:
			_nuvem(n.position, FOGO if s.forte else ESPUMA, 0.2 if s.forte else 0.13, Vector3.ZERO, 0.3)
		n.rotation = Vector3(0, 0, sin(t * 9) * 0.4) if s.de == "fadista" else Vector3(t * 11, t * 7, 0)

func _mostrar_carris() -> void:
	while _linhas.size() < p.carris.size():
		var n := MeshInstance3D.new()
		add_child(n)
		_linhas.append(n)
	for i in _linhas.size():
		var n := _linhas[i]
		n.visible = i < p.carris.size()
		if n.visible:
			var c: Dictionary = p.carris[i]
			var q: Vector2 = c.antes.lerp(c.pos, fracao)
			n.mesh = Bonecos.malha("eletrico", c.lado)
			n.position = Vector3(q.x, 0.05 + absf(sin(t * 22)) * 0.05, q.y)
			n.rotation = Vector3(sin(t * 18) * 0.04, 0 if c.rumo > 0 else PI, 0)
			if _fumo <= 0:
				_nuvem(n.position + Vector3(-c.rumo * 1.1, .2, randf_range(-.5, .5)), PO, 0.3, Vector3(0, .6, 0), 0.5)
				_nuvem(n.position + Vector3(-c.rumo * .85, 2.7, 0), FOGO, 0.1, Vector3(randf_range(-1, 1), 1, randf_range(-1, 1)), 0.25)
			n.scale = Vector3.ONE * TAMANHO.eletrico * clampf(c.falta * 1.5, 0.05, 1)

static var _feitas := {}

func _malha_bola() -> Mesh:
	if not _feitas.has("bola"):
		var m: MeshInstance3D = Realista.bola().find_children("*", "MeshInstance3D", true, false)[0]
		_feitas.bola = m.mesh.duplicate()
		for i in m.mesh.get_surface_count():
			_feitas.bola.surface_set_material(i, m.get_surface_override_material(i))
	return _feitas.bola

func _malha_nota(lado: int) -> Mesh:
	var k := "nota%d" % lado
	if not _feitas.has(k):
		var g := Node3D.new()
		var cor: Color = Desenho.EQUIPA_ESCURA[lado]
		Bonecos.por(g, Bonecos.bola(0.15), cor, Vector3(-0.12, 0, 0), Vector3(0, 0, 20), Vector3(1.2, 0.85, 0.7))
		Bonecos.por(g, Bonecos.caixa(Vector3(0.06, 0.6, 0.06)), cor, Vector3(0.03, 0.3, 0))
		Bonecos.por(g, Bonecos.caixa(Vector3(0.24, 0.1, 0.06)), cor, Vector3(0.14, 0.55, 0), Vector3(0, 0, -25))
		_feitas[k] = Bonecos.juntar(g)
	return _feitas[k]

func _malha_tiro(lado: int) -> Mesh:
	if not _feitas.has(lado):
		var g := Node3D.new()
		Bonecos.por(g, Bonecos.bola(0.2), Desenho.EQUIPA[lado], Vector3.ZERO)
		Bonecos.por(g, Bonecos.cone(0.205, 0.205, 0.06), Desenho.VIDRADO, Vector3.ZERO)
		_feitas[lado] = Bonecos.juntar(g)
	return _feitas[lado]

func acontecer(e: Dictionary) -> void:
	var q := Vector3(e.pos.x, 0, e.pos.y)
	match e.tipo:
		"toque":
			for i in 5 if e.forte else 3:
				_nuvem(q + Vector3(randf_range(-.2, .2), randf_range(1.2, 1.9), randf_range(-.2, .2)), PO, 0.2 if e.forte else 0.13, Vector3(randf_range(-1.4, 1.4), randf_range(0, 1.2), randf_range(-1, 1)), 0.32)
			_partir(q + Vector3(0, 1.3, 0), 6 if e.forte else 3, [Color("b9b1a0"), Color("8f8676")], 0.35, 2.4)
			if e.forte:
				cenario.abalar(0.25)
		"varrer":
			_abrir_anel(q, e.raio, Desenho.VIDRADO, 0.3)
			for i in 8:
				var a := TAU * i / 8
				_nuvem(q + Vector3(cos(a), 0.1, sin(a)) * e.raio * 0.6, PO, 0.18, Vector3(cos(a), .4, sin(a)) * 1.6, 0.4)
		"golpe":
			if e.quem in ["guarita", "castelo", "caravela"]:
				_estrela(q + Vector3(0, {"guarita": 2.5, "castelo": 4.2, "caravela": 1.6}[e.quem], 0.7), 0.5, Color("fff0b0"))
			elif e.quem == "adamastor":
				_abrir_anel(q, 1.9, Desenho.PEDRA.lightened(.3), 0.4)
				cenario.abalar(0.3)
		"cura":
			_abrir_anel(q, e.raio, Desenho.VERDE.lightened(0.3), 0.8)
			_partir(q + Vector3(0, 0.6, 0), 24, [Color("f6c945"), Color("d99a4e")], 0.6, 3.0)
		"eletrico":
			_abrir_anel(q, 1.8, Desenho.EQUIPA[e.lado], 0.5)
		"renascer":
			_partir(q + Vector3(0, 0.8, 0), 14, [Color("d2352c"), Desenho.OCRE, Desenho.VERDE], 0.7, 2.6)
			_abrir_anel(q, 1.6, Desenho.OCRE, 1.1)
		"acordar":
			_abrir_anel(q, 3.0, Desenho.EQUIPA[e.lado], 0.9)
		"entrada":
			_abrir_anel(q, 1.4, Desenho.EQUIPA[e.lado], 0.7)
			for i in 7:
				var a := TAU * i / 7
				_nuvem(q + Vector3(cos(a), 0.1, sin(a)) * .4, PO, 0.24, Vector3(cos(a), .5, sin(a)) * 1.8, 0.55, 0.35)
		"queda" when Realista.tem(e.quem):
			for i in 6:
				var a := TAU * i / 6
				_nuvem(q + Vector3(cos(a), 0.1, sin(a)) * .5, PO, 0.26, Vector3(cos(a), .4, sin(a)) * 1.2, 0.7, 0.45)
		"queda":  # as de loiça partem-se em cacos
			_partir(q + Vector3(0, 0.7, 0), 26 if e.quem == "adamastor" else 12, [Desenho.EQUIPA[e.lado], Desenho.VIDRADO, Desenho.PEDRA if e.quem == "adamastor" else Desenho.EQUIPA_ESCURA[e.lado]], 1.0, 3.2)
		"torre":
			_partir(q + Vector3(0, 1.4, 0), 70, [Color("b9b1a0"), Color("8f8676"), Color("8d3f1c") if e.lado == 1 else Color("1b3f8c")], 2.0, 5.5)
			_abrir_anel(q, 3.5, Desenho.VIDRADO, 0.6)
			for i in 16:
				var a := TAU * i / 16
				_nuvem(q + Vector3(cos(a), randf(), sin(a)) * .6, CINZA if i % 2 else PO, 0.6, Vector3(cos(a), .9, sin(a)) * 2.0, 1.2)
			var resto := Realista.peca("ruina_" + "ab"[e.lado])
			resto.position = q
			resto.scale = Vector3.ONE * (1.35 if e.quem == "castelo" else 1.0)
			add_child(resto)
			_ruinas.append(resto)
			cenario.abalar(1.0)

func _partir(q: Vector3, quantos: int, cores: Array, tam: float, forca: float) -> void:
	for i in quantos:
		var c := Caco.new()
		c.pos = q
		c.tam = tam * randf_range(0.6, 1.3)
		c.rot = Vector3(randf(), randf(), randf()) * TAU
		c.v = Vector3(randf_range(-1, 1), randf_range(0.4, 1.5), randf_range(-1, 1)) * forca
		c.cor = cores[i % cores.size()]
		c.gira = Vector3(randf_range(-9, 9), randf_range(-9, 9), 0)
		c.t = randf_range(0.7, 1.4)
		_cacos.append(c)

static var _forma_estrela: ArrayMesh
const PO := Color("d8cdb8")
const CINZA := Color("7d8590")
const ESPUMA := Color("ffffff")
const FOGO := Color("ffc23a")

func _baco(cor: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = cor
	return m

## Bolinha que cresce e encolhe: serve de pó, fumo, espuma e rasto.
func _nuvem(q: Vector3, cor: Color, tam: float, v: Vector3, dura: float, atraso := 0.0) -> void:
	if _nuvens.size() > 160:
		return
	var c := Nuvem.new()
	c.pos = q
	c.cor = cor
	c.v = v
	c.tam = tam * randf_range(.75, 1.2)
	c.t = -atraso
	c.dura = dura
	_nuvens.append(c)

## Estrela de impacto virada para a câmara.
func _estrela(q: Vector3, tam: float, cor: Color) -> void:
	if _forma_estrela == null:
		var pontos := PackedVector3Array()
		for i in 16:
			var a := Vector2.from_angle(TAU * i / 16) * (1.0 if i % 2 == 0 else 0.42)
			var b := Vector2.from_angle(TAU * (i + 1) / 16) * (0.42 if i % 2 == 0 else 1.0)
			pontos.append_array([Vector3.ZERO, Vector3(b.x, b.y, 0), Vector3(a.x, a.y, 0)])
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = pontos
		_forma_estrela = ArrayMesh.new()
		_forma_estrela.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var n: MeshInstance3D = _estrelas_livres.pop_back()
	if n == null:
		n = MeshInstance3D.new()
		n.mesh = _forma_estrela
		var m := _luz(cor)
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.no_depth_test = true
		n.material_override = m
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(n)
	n.material_override.albedo_color = cor
	n.position = q
	n.show()
	_estrelas.append({"no": n, "tam": tam, "t": 0.0, "gira": randf() * TAU})

func _abrir_anel(q: Vector3, raio: float, cor: Color, dura: float) -> void:
	var n: MeshInstance3D = _aneis_livres.pop_back()
	if n == null:
		n = MeshInstance3D.new()
		n.mesh = _argola
		n.material_override = _luz(cor)
		add_child(n)
	n.material_override.albedo_color = cor
	n.position = q + Vector3(0, 0.12, 0)
	n.show()
	_aneis.append({"no": n, "raio": raio, "t": 0.0, "dura": dura})

## Esconde o nó em vez de o apagar. Assim o material nunca desaparece e a placa não tem de o preparar outra vez a meio da partida.
func _guardar(n: MeshInstance3D, livres: Array[MeshInstance3D]) -> void:
	n.hide()
	livres.append(n)

func _mover_efeitos(dt: float) -> void:
	_ar.comecar()
	var ficam := 0  # as que continuam passam para o início da lista, pela mesma ordem
	for c in _nuvens:
		c.t += dt
		if c.t >= c.dura:
			continue
		_nuvens[ficam] = c
		ficam += 1
		if c.t < 0:
			continue
		var k := c.t / c.dura
		c.pos += c.v * dt * (1 - k * 0.7)
		_ar.juntar(Transform3D(Basis.from_scale(Vector3.ONE * maxf(0.01, c.tam * sin(pow(k, 0.5) * PI))), c.pos), c.cor)
	_ar.acabar()
	_nuvens.resize(ficam)
	for e in _estrelas:
		e.t += dt
		var k: float = minf(1, e.t / 0.2)
		e.no.basis = cenario.camara.global_basis * Basis(Vector3.BACK, e.gira + k * .5) * Basis.from_scale(Vector3.ONE * e.tam * (0.45 + 0.75 * sin(k * PI * 0.75)))
		e.no.material_override.albedo_color.a = 1 - k * k
		if k >= 1:
			_guardar(e.no, _estrelas_livres)
	_estrelas = _estrelas.filter(func(e): return e.t < 0.2)
	_monte.comecar()
	ficam = 0
	for c in _cacos:
		c.t -= dt
		if c.t <= 0:
			continue
		_cacos[ficam] = c
		ficam += 1
		c.v.y -= 12 * dt
		c.pos += c.v * dt
		c.rot += c.gira * dt
		if c.pos.y < 0.06 and c.v.y < 0:
			c.pos.y = 0.06
			c.v *= Vector3(0.5, -0.35, 0.5)
			c.gira *= 0.5
		_monte.juntar(Transform3D(Basis.from_euler(c.rot) * Basis.from_scale(Vector3.ONE * c.tam * clampf(c.t * 4, 0.01, 1)), c.pos), c.cor)
	_monte.acabar()
	_cacos.resize(ficam)
	for a in _aneis:
		a.t += dt
		var k: float = minf(1, a.t / a.dura)
		a.no.scale = Vector3(1, 0.4, 1) * maxf(0.05, a.raio * (1 - pow(1 - k, 2)))
		a.no.material_override.albedo_color.a = 1 - k
		if k >= 1:
			_guardar(a.no, _aneis_livres)
	_aneis = _aneis.filter(func(a): return a.t < a.dura)

## Figura transparente que mostra onde a carta vai cair.
func sombra(tipo: String) -> Node3D:
	if not _sombras.has(tipo):
		var f := Realista.figura(tipo, 0)
		f.rotation.y = PI / 2
		for m: MeshInstance3D in f.find_children("*", "MeshInstance3D", true, false):
			m.transparency = 0.45
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(f)
		_sombras[tipo] = f
	return _sombras[tipo]

func _mostrar_escolha() -> void:
	var livre: bool = carta != "" and Cartas.CARTAS[carta].get("tipo", "tropa") in ["linha", "cura"]
	for i in 4:
		_zonas[i].visible = carta != "" and not livre and (i < 2 or p.limite(0, 1.0 + 7 * (i % 2)) > 20)
	var q := casa(rato)
	var dentro := carta != "" and Rect2(0, 0, Partida.L, Partida.A).has_point(q)
	var pode := dentro and p.pode_por(0, q, carta)
	_mira.visible = dentro
	_fantasma.visible = pode and not Realista.tem(carta)
	for k in _sombras:
		_sombras[k].visible = pode and k == carta
	_mira.position = Vector3(q.x, 0.1, q.y)
	_mira.material_override = _verde if pode else _vermelho
	_mira.scale = Vector3.ONE * (Cartas.CARTAS[carta].raio / 0.85 if livre else 1.0)
	_faixa.visible = pode and carta == "eletrico"
	if _faixa.visible:
		var ate: float = minf(Partida.L, q.x + Cartas.CARTAS.eletrico.comprimento)
		_faixa.position = Vector3((q.x + ate) / 2, 0.03, q.y)
		_faixa.scale = Vector3(ate - q.x, 1, Cartas.CARTAS.eletrico.raio * 2)
	if pode and Realista.tem(carta):
		sombra(carta)
		_sombras[carta].position = Vector3(q.x, 0.05, q.y)
		_sombras[carta].get_meta("anim").advance(get_process_delta_time())
	elif pode:
		_fantasma.mesh = Bonecos.malha(carta, 0)
		_fantasma.position = Vector3(q.x, 0.1 + sin(t * 5) * 0.05, q.y)
		_fantasma.scale = Vector3.ONE * float(TAMANHO.get(carta, 1.2))
