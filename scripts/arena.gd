class_name Arena
extends Node3D
## Põe em cena as tropas, os tiros e os efeitos. Lê a partida, nunca a altera.


## Pó, fumo, espuma e rasto. São centenas por imagem: com campos próprios correm bem mais depressa do que em dicionários.
class Nuvem:
	var pos: Vector3
	var cor: Color
	var v: Vector3
	var tam: float
	var t: float
	var dura: float
	var gira := randf() * TAU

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
var parada := false  # o campo espera pelo jogador: as tropas ficam quietas, o mar não
var carta := ""
var rato := Vector2.ZERO
var _tropas := {}   # id da tropa -> nó e rumo
var _bolas: Array[MeshInstance3D] = []
var _linhas: Array[Dictionary] = []  # elétricos em andamento
var _cacos: Array[Caco] = []
var _aneis: Array[Dictionary] = []
var _monte: Enxame  # desenha os cacos
var _ar: Enxame     # desenha pó, fumo, espuma e rasto
var _argola: TorusMesh
var _nuvens: Array[Nuvem] = []
var _estrelas: Array[Dictionary] = []
var _aneis_livres: Array[MeshInstance3D] = []  # já usados, à espera de outro efeito
var _estrelas_livres: Array[MeshInstance3D] = []
var _pocas: Array[Dictionary] = []       # molho no chão
var _pocas_livres: Array[MeshInstance3D] = []
var _nevoas: Array[Dictionary] = []      # nevoeiro e vapor
var _nevoas_livres: Array[MeshInstance3D] = []
var _ruinas: Array[Node3D] = []
var _caidos: Array[Dictionary] = []  # figuras realistas a cair
var _sombras := {}                    # figura transparente da carta escolhida
var _cordas := {}                     # arpões do Baleeiro no ar, por número da tropa
var _fumo := 0.0
var _zonas: Array[MeshInstance3D] = []
var _mira: MeshInstance3D
var _faixa: MeshInstance3D  # percurso do elétrico ou do queijo
var _clarao_leve: StandardMaterial3D
var _frio: StandardMaterial3D  # abrandada
var _quente: StandardMaterial3D  # a queimar no molho
var _brio: StandardMaterial3D  # apressada pelo Mister
var _verde: StandardMaterial3D
var _vermelho: StandardMaterial3D
var festa: Festa           # o fim da partida: festa.gd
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
	var folha := QuadMesh.new()
	folha.size = Vector2.ONE * 2.0
	_ar = Enxame.new(folha, Realista.sombreador("po.gdshader", {"ruido": Realista.ruido()}), 161)
	_ar.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_ar)
	festa = Festa.new()
	add_child(festa)
	_argola = _anel(0.86, 1.0)
	_clarao_leve = _luz(Color(1, 0.85, 0.7, 0.11))
	_frio = _luz(Color(0.25, 0.45, 1, 0.24))
	_quente = _luz(Color(1, 0.32, 0.05, 0.3))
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
	festa.parar()
	for x in _tropas.values():
		_arrumar(x)
	_tropas.clear()
	for x in _linhas:
		_arrumar(x)
	_linhas.clear()
	for x in _cordas.values():
		x.no.queue_free()
	_cordas.clear()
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
	for c in _pocas:
		_guardar(c.no, _pocas_livres)
	_pocas.clear()
	for c in _nevoas:
		_guardar(c.no, _nevoas_livres)
	_nevoas.clear()
	_cacos.clear()
	_nuvens.clear()
	for e: Enxame in [_monte, _ar]:
		e.comecar()
		e.acabar()

## Tira as tropas de campo sem mexer nas torres nem nas ruínas.
func recolher_tropas() -> void:
	for id in _tropas.keys():
		if _tropas[id].has("anim"):
			_arrumar(_tropas[id])
			_tropas.erase(id)
	for c in _caidos:
		_arrumar(c)
	_caidos.clear()

func avancar(dt: float) -> void:
	t += dt
	if p == null:
		return
	cenario.entardece = p.prolongamento
	cenario.avancar(dt, p.mare().nivel)
	festa.avancar(p, dt)
	var vivas := {}
	for u in p.tropas:
		vivas[u.id] = true
		_mostrar(u, 0.0 if parada else dt)
	for id in _tropas.keys():
		if not vivas.has(id):
			if _tropas[id].has("anim"):
				Realista.endireitar(_tropas[id])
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
	_mostrar_cordas()
	_mover_efeitos(dt)
	_mostrar_escolha()

## Quem perde a vida fica um momento no chão e depois desaparece.
func _mover_caidos(dt: float) -> void:
	for c in _caidos:
		c.t += dt
		c.fig.get_meta("anim").advance(dt)
		var b: Node3D = c.fig.get_node_or_null("Bola")
		if b != null and b.visible:
			Realista.fugir(b, dt, c.t)
		if c.has("a_cair"):  # a Francesinha cai do céu, bate no chão e o molho espalha-se
			c.fig.rotation.y = c.t * 1.5
			c.no.position.y = 9.0 * maxf(0.0, 1.0 - pow(c.t / Partida.QUEDA_MOLHO, 2.0))
			c.no.scale = Vector3.ONE * maxf(0.02, 1.0 - smoothstep(0.75, 1.15, c.t))
			if c.t > 1.15:
				_arrumar(c)
				c.t = 9.0
			continue
		if c.has("servido"):  # o pastel aparece de repente, dá uma volta e some-se
			c.fig.rotation.y = c.t * 2.0
			c.no.scale = Vector3.ONE * maxf(0.02, smoothstep(0.0, 0.18, c.t) * 1.35 * (1.0 - smoothstep(0.9, 1.4, c.t)))
			if c.t > 1.4:
				c.t = 9.0
			continue
		if c.t > 1.8:
			c.no.position.y -= dt * 0.9
		elif c.no.position.y > 0.2:  # quem voava cai mesmo do ar
			c.no.position.y = maxf(0.0, c.no.position.y - dt * 3.0 * (0.5 + c.t * 3.0))
		if c.t > 2.6:
			_arrumar(c)
	_caidos = _caidos.filter(func(c): return c.t <= 2.6)

func _novo_real(u: Tropa) -> Dictionary:
	var no := Node3D.new()
	add_child(no)
	var x := {"no": no, "rumo": 0.0 if u.lado == 0 else PI, "capa": null, "passo": 0.0}
	if u.torre:
		var dela := p.licao and u.tipo == "castelo" and u.lado == 1
		x.fig = Realista.castelo_de_teresa() if dela else Realista.torre(u.tipo, u.lado, cenario.arena)
		x.dama = x.fig.get_node_or_null("Teresa")
		x.arena = cenario.arena
		x.fase = 0
		x.bandeira = x.fig.get_node_or_null("Bandeira")
	else:
		x.fig = Realista.figura(u.tipo, u.lado, u.pose != INF)  # só as figuras do menu têm pose fixa
		x.fig.rotation.y = PI / 2  # os modelos olham para +z e o rumo 0 é +x
		x.anim = true
		x.marca = Realista.marca(u.lado, Realista.ANEL.get(u.tipo, 0.95))
		x.marca.position.y = 0.03
		no.add_child(x.marca)
	no.add_child(x.fig)
	x.malhas = x.fig.find_children("*", "MeshInstance3D", true, false)
	return x

func _mostrar_real(u: Tropa, dt: float) -> void:
	if u.torre and _tropas.has(u.id) and _tropas[u.id].arena != cenario.arena:  # mudou-se de arena num menu
		_arrumar(_tropas[u.id])
		_tropas.erase(u.id)
	if not _tropas.has(u.id):
		_tropas[u.id] = _novo_real(u)
	var x: Dictionary = _tropas[u.id]
	var q := onde_esta(u)
	var capa: Material = null if festa.a_festejar() else _clarao_leve if u.dor > 0.05 else (_quente if u.queima > 0 else (_frio if u.lento > 0 else (_brio if u.pressa > 0 else null)))
	if x.capa != capa:
		x.capa = capa
		for m in x.malhas:
			m.material_overlay = capa
	if festa.a_festejar() and not u.torre:
		festa.mostrar(u, x, dt)
		return
	x.no.position = Vector3(q.x, 0, q.y)
	if u.torre:
		if x.dama != null:  # ralha enquanto lhe batem no castelo
			x.dama.visible = cenario.plano.is_empty()  # nos filmes entra a versão detalhada
			var ap: AnimationPlayer = x.dama.get_meta("anim")
			if u.dor > 0.05 and ap.current_animation != "ralhar":
				ap.play("ralhar", 0.2)
			ap.advance(dt)
		if x.bandeira != null:  # arriada enquanto o castelo não entra na defesa
			x.bandeira.position.y = move_toward(x.bandeira.position.y, 5.1 if p.castelo_acordado[u.lado] else 4.3, dt)
		if x.fase != u.fase():
			x.fase = u.fase()
			Realista.estragar(x.fig, x.fase)
		if u.vida < u.d.vida * 0.45 and fmod(t + u.id * 0.13, 0.26) < dt:
			_nuvem(x.no.position + Vector3(randf_range(-.4, .4), 2.4 if u.tipo == "guarita" else 3.4, randf_range(-.3, .3)), CINZA, 0.36, Vector3(0.5, 1.5, 0), 1.3)
		return
	if u.nevoa > 0:  # a figura some-se quando o nevoeiro já a tapa
		x.no.visible = u.nevoa > Partida.NEVOA - 0.22
	elif not x.no.visible:
		x.no.show()
		x.rumo = atan2(u.pos.y - u.alvo.pos.y, u.alvo.pos.x - u.pos.x) if u.alvo != null else x.rumo
	if q.x > 14.6 and q.x < 17.4 and absf(q.y - 7) > 2 and not u.voa():
		x.no.position.y = 0.17
	var para := Vector2.ZERO
	if u.anda:
		para = u.pos - u.antes
	elif u.alvo != null:
		para = u.alvo.pos - u.pos
	if u.pose != INF:
		x.rumo = u.pose
	elif para.length() > 0.001 and not u.edificio:
		x.rumo = lerp_angle(x.rumo, atan2(-para.y, para.x), minf(1, dt * 9))
	x.no.rotation.y = x.rumo
	if u.voa() and u.pose == INF:
		var alto := (1.0 - clampf(u.chegada, 0, 1)) if u.a_renascer else 1.0  # jaz no chão e volta a subir
		x.no.position.y = (1.1 + sin(t * 2.2 + u.id) * 0.1) * alto
		x.marca.position.y = 0.03 - x.no.position.y
	if u.chegada > 0 and not u.a_renascer:  # cai do alto, bate no chão e amortece
		x.no.position.y += Realista.altura(u.chegada)
		if u.chegada > 1.0 - Realista.CHAO:  # só volta a falso depois de levantar o pó, mais abaixo
			x.no_ar = true
		if u.salta_de != Vector2.INF:  # em arco, da canastra para o chão
			var k := clampf((0.7 - u.chegada) / (Realista.CHAO - 0.3), 0, 1)
			var r := u.salta_de.lerp(u.pos, k)
			x.no.position = Vector3(r.x, 3.5 * (1.0 - k * k) + 0.9 * sin(k * PI), r.y)
	x.puxado = move_toward(x.get("puxado", 0.0), minf(0.7, u.pos.distance_to(u.cais) * 0.5) if u.puxado else 0.0, dt * 5.0)
	x.no.position.y += x.puxado  # vem pela corda sem tocar no chão
	if not u.voa() and not x.fig.get_meta("anim").has_animation("aterrar") and (u.chegada > 0 or x.get("achatado", false)) and u.pose == INF:
		Realista.achatar(x.fig, u.tipo, u.chegada)
		x.achatado = u.chegada > 0
	if x.get("no_ar", false) and u.chegada <= 1.0 - Realista.CHAO:
		x.no_ar = false
		_pousar(u, x.no.position)
	if dt > 0:
		Realista.endireitar(x)
	Realista.animar(x.fig, u, dt)
	if u.dor > x.get("dor", 0.0) and u.chegada <= 0 and u.pose == INF:
		Realista.levar(x, _forca(u, x), _de_onde(u))
	x.dor = u.dor
	x.vida = u.vida
	Realista.sentir(x, dt)
	if u.anda:
		var antes: float = x.passo
		x.passo += dt / 0.36
		if int(antes) != int(x.passo) and absf(q.x - 16) > 1.3 and not u.voa():
			_nuvem(Vector3(q.x, 0.1, q.y), PO, 0.34 if u.tipo == "adamastor" else 0.12, Vector3(randf_range(-.4, .4), .4, randf_range(-.3, .3)), 0.4)
	var b: Node3D = x.fig.get_node_or_null("Bola")
	if b != null:  # a bola sai mesmo do pé e só volta quando ele se prepara outra vez
		var tem: bool = u.anda or u.espera < u.d.ritmo * 0.55 or u.alvo == null
		b.visible = tem
		b.scale = Vector3.ONE * (move_toward(b.scale.x, 1.0, dt * 6) if tem else 0.05)
		Realista.conduzir(x.fig, b, u, dt)

## Pó levantado por quem aterra: mais com o Adamastor, menos por cabeça quando entram em grupo.
func _pousar(u: Tropa, onde: Vector3) -> void:
	if u.voa():
		return
	var quantos: int = 12 if u.tipo == "adamastor" else (3 if u.d.get("quantos", 1) > 1 else 7)
	var largo := 1.9 if u.tipo == "adamastor" else 1.0
	for i in quantos:
		var a := TAU * i / quantos + u.id
		_nuvem(onde + Vector3(cos(a), 0.1, sin(a)) * 0.4 * largo, PO, 0.24 * largo, Vector3(cos(a), 0.35, sin(a)) * 2.0 * largo, 0.55)

## Quanto a pancada o abala, de 0 a 1: conta a parte da vida que lhe levou. O Adamastor mal se mexe.
func _forca(u: Tropa, x: Dictionary) -> float:
	var parte: float = (x.get("vida", u.vida) - u.vida) / u.d.vida
	return clampf(0.4 + parte * 4.0, 0.4, 1.0) * (0.4 if u.tipo == "adamastor" else 1.0)

## Direção em que a pancada o empurra: para longe do inimigo mais perto que o tem na mira.
func _de_onde(u: Tropa) -> Vector2:
	var perto: Tropa = null
	for e in p.tropas:
		if e.alvo == u and e.lado != u.lado and (perto == null or e.pos.distance_squared_to(u.pos) < perto.pos.distance_squared_to(u.pos)):
			perto = e
	var d := u.pos - perto.pos if perto != null else (u.pos - u.alvo.pos if u.alvo != null else Vector2.ZERO)
	return d.normalized() if d.length() > 0.01 else Vector2(-1.0 if u.lado == 0 else 1.0, 0)

func _mostrar(u: Tropa, dt: float) -> void:
	_mostrar_real(u, dt)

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
		n.mesh = _malha_bola(s.lado) if bola else (_malha_nota(s.lado) if s.de == "fadista" else _malha_tiro(s.lado))
		n.material_override = Realista.material("ferro") if s.de in ["guarita", "castelo", "caravela"] else null
		if bola:  # parte do sítio onde estava, à frente do pé direito
			var rumo: Vector2 = s.inicio.direction_to(s.alvo.pos)
			q += (rumo * 1.15 + rumo.orthogonal() * -0.48) * (1.0 - k)
		n.position = Vector3(q.x, lerpf(de_cima, 2.1 if s.alvo.voa() else 1.0, k) + arco, q.y)
		n.scale = Vector3.ONE * (2.4 if s.forte else 1.9) if bola else Vector3.ONE * 1.1
		if bola and _fumo <= 0:
			_nuvem(n.position, FOGO if s.forte else ESPUMA, 0.2 if s.forte else 0.13, Vector3.ZERO, 0.3)
		n.rotation = Vector3(0, 0, sin(t * 9) * 0.4) if s.de == "fadista" else Vector3(t * 11, t * 7, 0)

func _mostrar_carris() -> void:
	var usados := {}
	for c in p.carris:
		if not c.has("vista"):  # cada elétrico ou queijo leva a sua figura enquanto anda
			var no := Node3D.new()
			var f := Realista.figura(c.quem, c.lado)
			f.rotation.y = PI / 2
			f.get_meta("anim").play("correr", -1, 1.8 if c.quem == "eletrico" else 1.0)
			no.add_child(f)
			add_child(no)
			c.vista = {"no": no, "fig": f, "anim": true}
			_linhas.append(c.vista)
		usados[c.vista.no] = true
		var no: Node3D = c.vista.no
		var q: Vector2 = c.antes.lerp(c.pos, fracao)
		no.position = Vector3(q.x, 0.03, q.y)
		no.rotation.y = 0.0 if c.rumo > 0 else PI
		no.scale = Vector3.ONE * clampf(minf(c.falta * 1.5, (c.d.comprimento - c.falta) * 1.2 + 0.4), 0.05, 1)
		c.vista.fig.get_meta("anim").advance(get_process_delta_time())
		if _fumo <= 0:
			_nuvem(no.position + Vector3(-c.rumo * (2.0 if c.quem == "eletrico" else 0.8), .2, randf_range(-.7, .7) * c.d.raio), PO, 0.3 * c.d.raio, Vector3(0, .6, 0), 0.5)
			if c.quem == "eletrico":
				_nuvem(no.position + Vector3(-c.rumo * 1.85, 3.65, 0), FOGO, 0.1, Vector3(randf_range(-1, 1), 1, randf_range(-1, 1)), 0.25)
	for x in _linhas:
		if not usados.has(x.no):
			_arrumar(x)
	_linhas = _linhas.filter(func(x): return usados.has(x.no))

## O arpão do Baleeiro: voa até ao inimigo, com a corda atrás, e volta com ele.
func _mostrar_cordas() -> void:
	var usadas := {}
	for u in p.tropas:
		if u.fisga == null or u.arpoa <= Realista.LARGA or not _tropas.has(u.id) or not _tropas.has(u.fisga.id):
			continue
		usadas[u.id] = true
		if not _cordas.has(u.id):
			var no := Node3D.new()
			var a := MeshInstance3D.new()
			a.mesh = _malha_arpao()
			var c := MeshInstance3D.new()
			c.mesh = CylinderMesh.new()
			c.mesh.top_radius = 0.045
			c.mesh.bottom_radius = 0.045
			c.mesh.height = 1.0
			c.mesh.radial_segments = 6
			c.mesh.rings = 0
			c.mesh.material = Realista.material("corda")
			no.add_child(a)
			no.add_child(c)
			add_child(no)
			_cordas[u.id] = {"no": no, "arpao": a, "corda": c, "de": _na_mao(_tropas[u.id])}
		var x: Dictionary = _cordas[u.id]
		var mao := _na_mao(_tropas[u.id])
		var peito: Vector3 = _tropas[u.fisga.id].no.position + Vector3(0, 0.6 if u.fisga.voa() else 1.6, 0)
		var k := clampf((u.arpoa + fracao * Partida.PASSO - Realista.LARGA) / (Partida.LANCO - Realista.LARGA), 0, 1)
		var ponta: Vector3 = x.de.lerp(peito, k) + Vector3(0, sin(k * PI) * 0.5, 0)
		var rumo: Vector3 = (peito - x.de if k < 1.0 else peito - mao).normalized()
		if rumo.length() < 0.5 or absf(rumo.y) > 0.99:
			rumo = Vector3.RIGHT
		x.arpao.transform = Transform3D(Basis.looking_at(rumo), ponta - rumo * 0.35)
		var cabo := ponta - rumo * 1.6
		if (cabo - mao).dot(rumo) < 0:  # já vem tão perto que a corda some-se na mão
			cabo = mao
		var fio := cabo - mao
		x.corda.visible = fio.length() > 0.05
		if x.corda.visible:
			var lado := fio.cross(Vector3.UP).normalized()
			x.corda.transform = Transform3D(Basis(lado, fio, lado.cross(fio.normalized())), mao + fio / 2)
	for id in _cordas.keys():
		if not usadas.has(id):
			_cordas[id].no.queue_free()
			_cordas.erase(id)

## Onde está a mão direita de uma figura.
func _na_mao(x: Dictionary) -> Vector3:
	var sk: Skeleton3D = x.fig.get_meta("ossos")
	return to_local((sk.global_transform * sk.get_bone_global_pose(sk.find_bone("hand_r"))).origin)

static var _feitas := {}

func _malha_bola(lado := 0) -> Mesh:
	return Realista.malha_bola(lado)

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

func _malha_arpao() -> Mesh:  # a ponta está na origem e olha para -z
	if not _feitas.has("arpao"):
		var g := Node3D.new()
		var ferro := Color(0.42, 0.42, 0.44)
		Bonecos.por(g, Bonecos.cone(0.04, 0.04, 1.6), Color(0.42, 0.25, 0.12), Vector3(0, 0, 1.6), Vector3(90, 0, 0), Vector3.ONE, 0.7)
		Bonecos.por(g, Bonecos.cone(0.022, 0.022, 0.75), ferro, Vector3(0, 0, 0.5), Vector3(90, 0, 0), Vector3.ONE, 0.35)
		Bonecos.por(g, Bonecos.cone(0.15, 0.0, 0.36, 4), ferro, Vector3(0, 0, 0.05), Vector3(-90, 0, 0), Vector3(1, 1, 0.3), 0.35)
		_feitas.arpao = Bonecos.juntar(g)
	return _feitas.arpao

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
			var no := Node3D.new()
			var f := Realista.figura("pastel", 0)
			no.position = q
			no.add_child(f)
			add_child(no)
			_caidos.append({"no": no, "fig": f, "anim": true, "t": 0.0, "servido": true})
		"molho":
			_abrir_anel(q, e.raio, Color("ff8a2a"), Partida.QUEDA_MOLHO)
			var no := Node3D.new()
			var f := Realista.figura("francesinha", e.lado)
			no.position = q + Vector3(0, 9, 0)
			no.add_child(f)
			add_child(no)
			_caidos.append({"no": no, "fig": f, "anim": true, "t": 0.0, "a_cair": true})
		"molho_cai":
			_por_poca(q, e.raio, e.dura)
			_por_nevoa(q + Vector3(0, 0.5, 0), Color("fff1e2"), 2.4, e.dura + 0.4, 0.3, 1.8)
			_partir(q + Vector3(0, 0.5, 0), 26, [MOLHO, Color("ff9a3c"), Color("b83208")], 0.55, 4.2)
			for i in 20:
				var a := TAU * i / 20
				_nuvem(q + Vector3(cos(a), 0.3, sin(a)) * 0.9, MOLHO if i % 3 else Color("ffa347"), 0.3, Vector3(cos(a) * 4.2, randf_range(1.0, 3.2), sin(a) * 4.2), 0.55)
			cenario.abalar(0.35)
		"some", "aparece":
			_por_nevoa(q + Vector3(0, 0.4, 0), Color("f3f7f9"), 3.2, 1.4, 0.9, 0.7)
			if e.tipo == "aparece":
				_abrir_anel(q, 1.6, Desenho.EQUIPA[e.lado], 0.6)
		"manguito":
			_abrir_anel(q, e.raio, Desenho.SOL, 0.6)
			_estrela(q + Vector3(0, 3.6, 0), 0.6, Color("fff0b0"))
		"pega":
			_abrir_anel(q, 1.5, Desenho.EQUIPA[e.lado], 0.5)
			for i in 10:
				var a := TAU * i / 10
				_nuvem(q + Vector3(cos(a), 0.2, sin(a)) * 0.5, PO, 0.28, Vector3(cos(a), .5, sin(a)) * 2.0, 0.6)
			cenario.abalar(0.2)
		"eletrico":
			_abrir_anel(q, 1.8, Desenho.EQUIPA[e.lado], 0.5)
		"queijo":
			_abrir_anel(q, 1.3, Desenho.EQUIPA[e.lado], 0.5)
		"rasto":
			_por_poca(q, e.raio * randf_range(0.75, 0.95), e.dura, true)
			_partir(q + Vector3(0, 0.3, 0), 2, [QUEIJO, Color("f2d58a")], 0.16, 1.6)
		"sardinha":
			for i in 8:
				var a := TAU * i / 8
				_nuvem(q + Vector3(cos(a) * 0.3, 3.4, sin(a) * 0.3), ESPUMA, 0.12, Vector3(cos(a), 1.4, sin(a)) * 1.3, 0.4)
		"arpao":
			_estrela(q + Vector3(0, 1.6, 0), 0.6, Color("fff0b0"))
			_partir(q + Vector3(0, 1.4, 0), 5, [Color("b9b1a0"), Color("8f8676")], 0.3, 2.4)
		"renascer":
			_partir(q + Vector3(0, 0.8, 0), 14, [Color("d2352c"), Desenho.OCRE, Desenho.VERDE], 0.7, 2.6)
			_abrir_anel(q, 1.6, Desenho.OCRE, 1.1)
		"acordar":
			_abrir_anel(q, 3.0, Desenho.EQUIPA[e.lado], 0.9)
		"entrada":
			_abrir_anel(q, 1.4, Desenho.EQUIPA[e.lado], 0.7)  # o pó só sai quando pousam: ver _pousar()
		"queda":
			var grande: bool = e.quem in ["adamastor", "caravela"]
			for i in 14 if grande else 6:
				var a := TAU * i / (14.0 if grande else 6.0)
				_nuvem(q + Vector3(cos(a), 0.1, sin(a)) * .5, PO, 0.5 if grande else 0.26, Vector3(cos(a), .4, sin(a)) * (2.2 if grande else 1.2), 0.7, 0.45)
			if grande:
				_partir(q + Vector3(0, 1.2, 0), 26, [Color("4f7f84"), Color("2c4f57")] if e.quem == "adamastor" else [Color("6b3f1c"), Color("e8dfc6")], 0.8, 3.4)
				cenario.abalar(0.4)
			elif e.quem == "galo":
				_partir(q + Vector3(0, 1.4, 0), 16, [Color("16181f"), Color("d2352c"), Desenho.OCRE], 0.5, 2.0)
		"estrago":  # saltam lascas do lado de onde lhe batem, com pó
			var alto := Vector3(0.5 if e.lado == 0 else -0.5, 2.3 if e.quem == "guarita" else 3.2, 0.6)
			_partir(q + alto, 14 if e.fase == 1 else 26, Arenas.DADOS[cenario.arena].cacos + [Color("8d3f1c") if e.lado == 1 else Color("1b3f8c")], 0.9 if e.fase == 1 else 1.3, 3.0)
			for i in 6 if e.fase == 1 else 10:
				_nuvem(q + alto + Vector3(randf_range(-.5, .5), randf_range(-.6, .3), randf_range(-.2, .4)), PO, 0.34, Vector3(randf_range(-1, 1), randf_range(0, .9), randf_range(-.3, 1)), 0.8)
		"torre":
			_partir(q + Vector3(0, 1.4, 0), 70, Arenas.DADOS[cenario.arena].cacos + [Color("8d3f1c") if e.lado == 1 else Color("1b3f8c")], 2.0, 5.5)
			_abrir_anel(q, 3.5, Desenho.VIDRADO, 0.6)
			for i in 16:
				var a := TAU * i / 16
				_nuvem(q + Vector3(cos(a), randf(), sin(a)) * .6, CINZA if i % 2 else PO, 0.6, Vector3(cos(a), .9, sin(a)) * 2.0, 1.2)
			var resto := Realista.ruina(e.lado, cenario.arena)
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
# o que não é opaco é pó ou fumo: cresce, tem as bordas esbatidas e some-se aos poucos
const PO := Color("c2b08f", 0.85)
const CINZA := Color("7d8590", 0.85)
const ESPUMA := Color("ffffff")
const MOLHO := Color("e2560f")
const QUEIJO := Color("e9b04a")
const FOGO := Color("ffc23a")

## Folha redonda virada para a câmara: serve de pó, fumo, espuma e rasto.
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

func _por_poca(q: Vector3, raio: float, dura: float, queijo := false) -> void:
	var n: MeshInstance3D = _pocas_livres.pop_back()
	if n == null:
		n = MeshInstance3D.new()
		var plano := PlaneMesh.new()
		plano.size = Vector2.ONE * 2.0
		n.mesh = plano
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.material_override = Realista.sombreador("poca.gdshader", {"ruido": Realista.ruido()})
		add_child(n)
	n.material_override.set_shader_parameter("queijo", 1.0 if queijo else 0.0)
	n.material_override.set_shader_parameter("semente", randf() * 9.0)
	n.material_override.set_shader_parameter("cheia", 0.2)
	n.material_override.set_shader_parameter("forca", 1.0)
	n.position = q + Vector3(0, randf_range(0.05, 0.07), 0)  # duas poças sobrepostas não tremem
	n.scale = Vector3(raio * 1.12, 1, raio * 1.12)
	n.show()
	_pocas.append({"no": n, "t": 0.0, "dura": dura})

## Nuvem macia de nevoeiro ou de vapor. É uma só peça, com as folhas todas.
func _por_nevoa(q: Vector3, cor: Color, tam: float, dura: float, forca: float, sobe: float) -> void:
	var n: MeshInstance3D = _nevoas_livres.pop_back()
	if n == null:
		n = MeshInstance3D.new()
		n.mesh = _folhas_de_nevoa()
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.material_override = Realista.sombreador("nevoa.gdshader", {"ruido": Realista.ruido()})
		add_child(n)
	var m: ShaderMaterial = n.material_override
	for x in [["cor", cor], ["tam", tam], ["forca", forca], ["sobe", sobe], ["k", 0.0]]:
		m.set_shader_parameter(x[0], x[1])
	n.position = q
	n.rotation.y = randf() * TAU
	n.show()
	_nevoas.append({"no": n, "t": 0.0, "dura": dura})

func _folhas_de_nevoa() -> ArrayMesh:
	if not _feitas.has("nevoa"):
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		var pontos := PackedVector3Array()
		var uv := PackedVector2Array()
		var cores := PackedColorArray()
		for i in 9:
			var a := TAU * i / 8.0
			var c := Vector3(cos(a), 0.35 + 0.75 * (i % 3), sin(a)) * Vector3(0.85, 1, 0.85) if i < 8 else Vector3(0, 1.1, 0)
			for canto in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
				pontos.append(c)
				uv.append(canto)
				cores.append(Color(fmod(i * 0.618, 1.0), 0, 0))
		arr[Mesh.ARRAY_VERTEX] = pontos
		arr[Mesh.ARRAY_TEX_UV] = uv
		arr[Mesh.ARRAY_COLOR] = cores
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		m.custom_aabb = AABB(Vector3(-4, -2, -4), Vector3(8, 9, 8))
		_feitas.nevoa = m
	return _feitas.nevoa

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
		var tam: float = c.tam * sin(pow(k, 0.5) * PI)
		var cor := c.cor
		if cor.a < 1.0:
			tam = c.tam * (0.9 + 0.9 * sqrt(k))
			cor.a *= smoothstep(0.0, 0.08, k) * (1.0 - k * k)
		_ar.juntar(Transform3D(Basis(Vector3.BACK, c.gira).scaled(Vector3.ONE * maxf(0.01, tam)), c.pos), cor)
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
	for c in _pocas:
		c.t += dt
		c.no.material_override.set_shader_parameter("cheia", 1.0 - 0.8 * pow(1.0 - minf(1.0, c.t / 0.35), 3.0))
		c.no.material_override.set_shader_parameter("forca", 1.0 - smoothstep(c.dura - 0.45, c.dura, c.t))
		if c.t >= c.dura:
			_guardar(c.no, _pocas_livres)
	_pocas = _pocas.filter(func(c): return c.t < c.dura)
	for c in _nevoas:
		c.t += dt
		c.no.material_override.set_shader_parameter("k", minf(1.0, c.t / c.dura))
		if c.t >= c.dura:
			_guardar(c.no, _nevoas_livres)
	_nevoas = _nevoas.filter(func(c): return c.t < c.dura)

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
	var livre: bool = carta != "" and Cartas.CARTAS[carta].get("tipo", "tropa") in ["linha", "cura", "molho"]
	for i in 4:
		_zonas[i].visible = carta != "" and not livre and (i < 2 or p.limite(0, 1.0 + 7 * (i % 2)) > 20)
	var q := casa(rato)
	var dentro := carta != "" and Rect2(0, 0, Partida.L, Partida.A).has_point(q)
	var pode := dentro and p.pode_por(0, q, carta)
	_mira.visible = dentro
	for k in _sombras:
		_sombras[k].visible = pode and k == carta
	_mira.position = Vector3(q.x, 0.1, q.y)
	_mira.material_override = _verde if pode else _vermelho
	_mira.scale = Vector3.ONE * (Cartas.CARTAS[carta].raio / 0.85 if livre else 1.0)
	_faixa.visible = pode and Cartas.CARTAS[carta].get("tipo", "tropa") == "linha"
	if _faixa.visible:
		var ate: float = minf(Partida.L, q.x + Cartas.CARTAS[carta].comprimento)
		_faixa.position = Vector3((q.x + ate) / 2, 0.03, q.y)
		_faixa.scale = Vector3(ate - q.x, 1, Cartas.CARTAS[carta].raio * 2)
	if pode:
		sombra(carta)
		_sombras[carta].position = Vector3(q.x, 0.05, q.y)
		_sombras[carta].get_meta("anim").advance(get_process_delta_time())
