class_name Vida
extends Node3D
## O que mexe à volta da arena: barcos, gaivotas, peixes, neve, fumo e sombras de nuvens. Só aspeto, nunca toca nas regras.
## Gaivotas, peixes, neve e fumo movem-se nos sombreadores; aqui só se balançam os barcos.

## centro (x, altura, z), raio, voltas por segundo, abertura e quantas
## Longe das torres, também vistas da câmara do jogo, e acima dos telhados: testes/gaivotas.gd confirma.
const BANDOS := [[Vector3(2.0, 3.4, 18.0), 4.0, 0.045, 0.3, 3], [Vector3(29.0, 3.7, 18.0), 4.0, -0.05, 0.32, 3], [Vector3(16, 7.0, -5.0), 7.5, 0.035, 0.45, 4], [Vector3(13.0, 7.0, -30.0), 6.0, 0.04, 0.8, 4]]
const CARDUMES := [[Vector2(-1.6, 6.4), 0.55, 0.06, 9], [Vector2(33.5, 5.6), 0.6, -0.05, 9], [Vector2(9.0, 16.0), 0.8, 0.05, 12], [Vector2(22.5, 16.1), 0.8, -0.045, 12], [Vector2(16.0, 9.2), 0.30, 0.07, 6], [Vector2(16.0, 4.6), 0.30, -0.07, 6]]

var nuvens: MeshInstance3D
var _voo: MultiMeshInstance3D
var _barcos := {}  # por arena
var _ares := {}    # neve, fumo e luzes de cada arena
var _arena := 0
var _t := 0.0

func _ready() -> void:
	_gaivotas()
	_nuvens()

func construir(arena: int) -> void:
	_barcos[arena] = []
	for b in Arenas.DADOS[arena].barcos:
		var n := Realista.peca(b[0], arena)
		n.scale = Vector3.ONE * b[4]
		n.visible = false
		add_child(n)
		_barcos[arena].append({"no": n, "sitio": Vector3(b[1], 0, b[2]), "rumo": deg_to_rad(b[3]), "fase": b[1] * 0.7})
	var ar := Node3D.new()
	ar.visible = false
	add_child(ar)
	_ares[arena] = ar
	var d: Dictionary = Arenas.DADOS[arena]
	if d.has("neve"):
		ar.add_child(_neve(d.neve))
	if d.has("fumos"):
		ar.add_child(_fumos(d.fumos))
	for onde in d.get("luzes", []):
		var luz := OmniLight3D.new()
		luz.position = onde
		luz.light_color = Color(1.0, 0.35, 0.08)
		luz.light_energy = 1.6
		luz.omni_range = 4.5
		luz.omni_attenuation = 1.2
		ar.add_child(luz)

func largar(arena: int) -> void:
	for b in _barcos[arena]:
		b.no.queue_free()
	_barcos.erase(arena)
	_ares[arena].queue_free()
	_ares.erase(arena)

func vestir(arena: int) -> void:
	_arena = arena
	_voo.visible = Arenas.DADOS[arena].gaivotas
	for i in _barcos:
		for b in _barcos[i]:
			b.no.visible = i == arena
		_ares[i].visible = i == arena

## Os peixes vão presos à água, para subirem e descerem com a maré. A água está centrada em (16, 7).
func cardumes() -> MultiMeshInstance3D:
	var m := PlaneMesh.new()
	m.size = Vector2(0.52, 0.24)
	m.subdivide_width = 5
	var lista := []
	for c in CARDUMES:
		for i in c[3]:
			lista.append([Transform3D(Basis(), Vector3(c[0].x - 16.0, 0.03, c[0].y - 7.0)), Color(c[1], c[2], i / float(c[3]) * 0.30 + 0.04 * (i % 3), (i % 4 - 1.5) * 0.24)])
	var n := _enxame(m, lista, "peixes", AABB(Vector3(-22, -1, -9), Vector3(44, 2, 24)))
	n.material_override.render_priority = -20
	return n

## Onde voa cada gaivota: centro da volta e os números que o sombreador lê (raio, voltas por segundo, fase e abertura).
static func aves() -> Array:
	var lista := []
	for b in BANDOS:
		for i in b[4]:
			lista.append([Transform3D(Basis(), b[0] + Vector3(0, i * 0.55, 0)), Color(b[1] * (0.8 + 0.2 * i), b[2] * (1.0 + 0.12 * (i % 3)), i * 0.37 + b[1], b[3])])
	return lista

func _gaivotas() -> void:
	var voo: MeshInstance3D = Realista.peca("voo").get_child(0)
	_voo = _enxame(voo.mesh, aves(), "gaivota", AABB(Vector3(-14, 2, -40), Vector3(60, 10, 64)))
	add_child(_voo)
	voo.get_parent().free()

## Neve a cair sobre a arena e a encosta. Os sítios saem sempre iguais.
func _neve(quantos: int) -> MultiMeshInstance3D:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 5
	var lista := []
	for i in quantos:
		var onde := Vector3(sorte.randf_range(-19, 51), sorte.randf_range(0, 14), sorte.randf_range(-23, 17))
		lista.append([Transform3D(Basis(), onde), Color(sorte.randf_range(0.7, 1.3), sorte.randf_range(0, TAU), sorte.randf_range(0.05, 0.11))])
	return _enxame(QuadMesh.new(), lista, "flocos", AABB(Vector3(-20, -1, -24), Vector3(72, 16, 42)))

func _fumos(sitios: Array) -> MultiMeshInstance3D:
	var lista := []
	for s in sitios:
		for i in s[5]:
			lista.append([Transform3D(Basis(), Vector3(s[0], s[1], s[2])), Color(s[3], float(i) / s[5], 0.16 / s[3], s[4])])
	var n := _enxame(QuadMesh.new(), lista, "fumo", AABB(Vector3(-10, 0, -60), Vector3(75, 45, 62)))
	n.material_override.render_priority = -5  # por trás das marcas e dos efeitos
	return n

func _enxame(malha: Mesh, lista: Array, sombreador: String, limites: AABB) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = malha
	mm.instance_count = lista.size()
	for i in lista.size():
		mm.set_instance_transform(i, lista[i][0])
		mm.set_instance_custom_data(i, lista[i][1])
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	n.material_override = Realista.material(sombreador)
	n.custom_aabb = limites
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if sombreador == "gaivota" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return n

func _nuvens() -> void:
	var plano := PlaneMesh.new()
	plano.size = Vector2(260, 200)
	nuvens = MeshInstance3D.new()
	nuvens.mesh = plano
	nuvens.material_override = Realista.material("nuvens")
	nuvens.material_override.render_priority = -10  # antes dos efeitos e das marcas, para não os escurecer
	nuvens.position = Vector3(16, 0, 7)
	nuvens.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(nuvens)

func avancar(dt: float, agua: float) -> void:
	_t += dt
	for b in _barcos[_arena]:
		var f: float = b.fase
		b.no.position = b.sitio + Vector3(0, agua + sin(_t * 0.9 + f) * 0.035, 0)
		b.no.rotation = Vector3(sin(_t * 1.1 + f) * 0.055, b.rumo + sin(_t * 0.23 + f) * 0.05, sin(_t * 0.8 + f * 1.3) * 0.022)
