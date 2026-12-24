class_name Vida
extends Node3D
## O que mexe à volta da arena: barcos, gaivotas, peixes e sombras de nuvens. Só aspeto, nunca toca nas regras.
## Gaivotas e peixes movem-se nos sombreadores; aqui só se balançam os barcos.

## peça da arena, sítio (x, z), rumo em graus e tamanho
const BARCOS := [["barco_0", -0.1, 17.2, 24.0, 1.0], ["barco_1", 32.6, 16.9, 156.0, 1.0],
	["veleiro_0", -2.0, 1.75, 8.0, 0.66], ["veleiro_1", 34.0, 1.75, 172.0, 0.66],
	["veleiro_0", 16.2, -24.0, 200.0, 1.0]]  # o último é só para o menu
## x, z e raio do que a espuma contorna: rochas, estacas e barcos (no máximo 12, como em agua.gdshader)
const OBSTACULOS := [Vector3(-1.2, 11.4, 0.85), Vector3(33.3, 11.4, 0.85), Vector3(-1.8, 8.6, 0.6), Vector3(33.8, 8.6, 0.6),
	Vector3(3.6, 15.7, 0.8), Vector3(29.5, 15.6, 0.8), Vector3(-2.75, 3.5, 0.35), Vector3(34.75, 3.5, 0.35),
	Vector3(-0.1, 17.2, 0.9), Vector3(32.6, 16.9, 0.9), Vector3(-2.0, 1.75, 0.55), Vector3(34.0, 1.75, 0.55)]
## centro (x, altura, z), raio, voltas por segundo, abertura e quantas
const BANDOS := [[Vector3(-1.5, 4.6, 6.0), 4.6, 0.045, 1.5, 3], [Vector3(33.5, 5.0, 8.0), 4.2, -0.05, 1.6, 3], [Vector3(16, 5.4, -5.0), 7.5, 0.035, 0.45, 4], [Vector3(13.0, 7.0, -30.0), 6.0, 0.04, 0.8, 4]]
const CARDUMES := [[Vector2(-1.6, 6.4), 0.55, 0.06, 9], [Vector2(33.5, 5.6), 0.6, -0.05, 9], [Vector2(9.0, 16.0), 0.8, 0.05, 12], [Vector2(22.5, 16.1), 0.8, -0.045, 12], [Vector2(16.0, 9.2), 0.30, 0.07, 6], [Vector2(16.0, 4.6), 0.30, -0.07, 6]]

var nuvens: MeshInstance3D
var _barcos: Array[Dictionary] = []
var _t := 0.0

func _ready() -> void:
	for b in BARCOS:
		var n := Realista.peca(b[0])
		n.scale = Vector3.ONE * b[4]
		add_child(n)
		_barcos.append({"no": n, "sitio": Vector3(b[1], 0, b[2]), "rumo": deg_to_rad(b[3]), "fase": b[1] * 0.7})
	_gaivotas()
	_nuvens()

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

func _gaivotas() -> void:
	var voo: MeshInstance3D = Realista.peca("voo").get_child(0)
	var lista := []
	for b in BANDOS:
		for i in b[4]:
			lista.append([Transform3D(Basis(), b[0] + Vector3(0, i * 0.55, 0)), Color(b[1] * (0.8 + 0.2 * i), b[2] * (1.0 + 0.12 * (i % 3)), i * 0.37 + b[1], b[3])])
	add_child(_enxame(voo.mesh, lista, "gaivota", AABB(Vector3(-14, 2, -40), Vector3(60, 10, 64))))
	voo.get_parent().free()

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
	for b in _barcos:
		var f: float = b.fase
		b.no.position = b.sitio + Vector3(0, agua + sin(_t * 0.9 + f) * 0.035, 0)
		b.no.rotation = Vector3(sin(_t * 1.1 + f) * 0.055, b.rumo + sin(_t * 0.23 + f) * 0.05, sin(_t * 0.8 + f * 1.3) * 0.022)
