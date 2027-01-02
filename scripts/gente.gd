class_name Gente
extends RefCounted
## Figuras de qualidade máxima, feitas por ferramentas/gente/. Cada uma tem dois modelos com o mesmo esqueleto:
## <nome>.glb para as partidas e <nome>_perto.glb para o menu e as imagens das cartas.

const PASTA := "res://realista/gente/"
const EQUIPA := [Color(0.016, 0.062, 0.33), Color(0.62, 0.17, 0.012)]  # em luz linear

const PELES := {"fadista": {"barba_forca": 0.0, "cor_cabelo": Color(0.09, 0.07, 0.06)}, "mister": {"cor_cabelo": Color(0.66, 0.61, 0.54)}, "viriato": {"cor_cabelo": Color(0.20, 0.14, 0.10)}, "padeira": {"barba_forca": 0.0, "cor_cabelo": Color(0.28, 0.19, 0.12)},
	"afonso": {"cor_cabelo": Color(0.20, 0.13, 0.08), "barba_forca": 0.3}, "teresa": {"cor_cabelo": Color(0.16, 0.10, 0.07), "barba_forca": 0.0},
	"sebastiao": {"barba_forca": 0.0, "cor_cabelo": Color(0.42, 0.26, 0.16)},
	"zepovinho": {"cor_cabelo": Color(0.22, 0.14, 0.09), "barba_forca": 0.35}, "forcados": {"cor_cabelo": Color(0.14, 0.09, 0.06), "barba_forca": 0.15},
	"varina": {"cor_cabelo": Color(0.16, 0.10, 0.07), "barba_forca": 0.0}, "baleeiro": {"cor_cabelo": Color(0.16, 0.14, 0.12), "barba_forca": 0.2}}
const OLHOS := {"mister": {"iris_a": Vector3(0.02, 0.035, 0.05), "iris_b": Vector3(0.12, 0.22, 0.32)}, "sebastiao": {"iris_a": Vector3(0.02, 0.035, 0.05), "iris_b": Vector3(0.10, 0.20, 0.30)}}

static var _feitos := {}
static var _bola: Mesh

static func modelo(tipo: String, perto: bool) -> PackedScene:
	return load(PASTA + tipo + ("_perto.glb" if perto else ".glb"))

## Começa a ler, por trás, os modelos detalhados que vão fazer falta.
static func pedir(tipos: Array) -> void:
	for t: String in tipos:
		ResourceLoader.load_threaded_request(PASTA + t + "_perto.glb")

static func a_ler(tipos: Array) -> bool:
	return tipos.any(func(t: String) -> bool: return ResourceLoader.load_threaded_get_status(PASTA + t + "_perto.glb") == ResourceLoader.THREAD_LOAD_IN_PROGRESS)

static func arrumar() -> void:
	_feitos.clear()
	_bola = null

static func _tex(n: String) -> Texture2D:
	return load(PASTA + n)

static func _sombreador(ficheiro: String, valores := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load(PASTA + ficheiro + ".gdshader")
	for k in valores:
		m.set_shader_parameter(k, valores[k])
	return m

static func vestir(malhas: Array, tipo: String, lado: int, perto: bool) -> void:
	for m: MeshInstance3D in malhas:
		for i in m.mesh.get_surface_count():
			var n: String = m.mesh.surface_get_material(i).resource_name.get_slice(".", 0)
			m.set_surface_override_material(i, material(n, tipo, lado, perto))
		if not perto:  # a sombra vem de uma malha simples à parte; ver ferramentas/gente/aliviar.gd
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			m.lod_bias = 0.5

## Cada material é criado uma vez por carta e por equipa.
static func material(n: String, tipo: String, lado: int, perto: bool) -> Material:
	var chave := "%s/%s/%d/%s" % [tipo, n, lado, perto]
	if not _feitos.has(chave):
		_feitos[chave] = _novo(n, tipo, lado, perto)
	return _feitos[chave]

static func _linear(c: Color) -> Vector3:  # os sombreadores recebem a cor da equipa já em luz linear
	return Vector3(c.r, c.g, c.b)

static func _novo(n: String, tipo: String, lado: int, perto: bool) -> Material:
	var equipa := _linear(EQUIPA[lado])
	match n:
		"pele":
			return _sombreador("pele" if perto else "pele_leve", {"cor": _tex(tipo + "_pele.jpg"), "rel": _tex(tipo + "_pele_n.jpg"), "poros": _tex("poros_n.png"),
				"barba": _tex("barba.png")}.merged(PELES.get(tipo, {})))
		"olho": return _sombreador("olho" if perto else "olho_leve", OLHOS.get(tipo, {}))
		"pestana": return _sombreador("pestana", {"cor": _tex("pestanas.png")})
		"fio": return _sombreador("fio", {"tingir": true, "equipa": equipa, "alarga": 2.2 if perto else 1.0})
		"meias": return _sombreador("meias", {"equipa": equipa})
		"chuteiras": return _sombreador("calcado", {"cor": _tex("chuteiras.jpg"), "rel": _tex("chuteiras_n.jpg")})
		"pano_cam", "pano_cal":
			return _sombreador("camisola", {"malha_n": _tex("malha_n.png"), "malha_h": _tex("malha_h.png"), "calcao": n == "pano_cal",
				"emblema": _tex("emblema.png"), "numero": _tex("numero.png"), "equipa": equipa})
	if n.begins_with("obra-"):  # obra-<textura ou 0>-<rugosidade>-<metal>-<fio>-<escala do fio>: vem assim do Blender
		var q := n.split("-")
		var v := {"rugosidade": float(q[2]) / 100.0, "metal": float(q[3]) / 100.0, "equipa": equipa, "fio_escala": float(q[5]) if q.size() > 5 else 0.0}
		if q[1] != "0":
			v.cor = _tex(q[1] + ".jpg")
			v.chave = q[1].ends_with("_eq")
			if ResourceLoader.exists(PASTA + q[1] + "_n.jpg"):
				v.rel = _tex(q[1] + "_n.jpg")
		if q.size() > 5 and q[4] == "brasa":
			v.brasa = v.fio_escala
			v.fio_escala = 0.0
		if v.fio_escala > 0:
			v.fio = _tex("malha_n.png") if q[4] == "malha" else Realista.tex(q[4] + "_nor_gl.jpg")
		v.pelo = 0.2 if v.metal == 0.0 and v.rugosidade > 0.7 else 0.0
		return _sombreador("obra", v)
	push_error("material por fazer: " + n)
	return StandardMaterial3D.new()

## Bola de couro com doze pentágonos; as costuras são calculadas no sombreador.
static func bola() -> Mesh:
	if _bola == null:
		var e := SphereMesh.new()
		e.radius = 0.112
		e.height = 0.224
		e.radial_segments = 40
		e.rings = 20
		e.material = _sombreador("bola", {"couro": _tex("couro_n.png"), "centros": _centros()})
		_bola = e
	return _bola

static func _centros() -> PackedVector3Array:
	var ct := PackedVector3Array()
	var f := (1.0 + sqrt(5.0)) / 2.0
	for s in [-1, 1]:
		for t in [-1, 1]:
			ct.append_array([Vector3(0, s, t * f).normalized(), Vector3(s, t * f, 0).normalized(), Vector3(t * f, 0, s).normalized()])
	for a in [-1, 1]:
		for b in [-1, 1]:
			for d in [-1, 1]:
				ct.append(Vector3(a, b, d).normalized())
	for s in [-1, 1]:
		for t in [-1, 1]:
			ct.append_array([Vector3(0, s * f, t / f).normalized(), Vector3(s * f, t / f, 0).normalized(), Vector3(t / f, 0, s * f).normalized()])
	return ct

## Como cada figura posa para a imagem da carta: animação, segundo, rotação, câmara (de, para, abertura).
const POSES := {
	"craque": ["atacar", 0.27, -28.0, Vector3(0.4, 1.35, 4.6), Vector3(0.0, 0.86, 0.0), 26.0],
	"padeira": ["parado", 0.0, 14.0, Vector3(0.1, 1.7, 4.4), Vector3(-0.12, 1.24, 0.0), 23.5],
	"viriato": ["parado", 0.3, 8.0, Vector3(0.2, 1.6, 4.0), Vector3(0.0, 1.17, 0.0), 23.0],
	"mister": ["parado", 0.9, 14.0, Vector3(0.25, 1.65, 3.6), Vector3(0.05, 1.22, 0.0), 21.5],
	"caretos": ["parado", 0.3, -16.0, Vector3(0.2, 1.5, 4.0), Vector3(0.0, 1.06, 0.0), 23.0],
	"fadista": ["parado", 0.4, 10.0, Vector3(0.2, 1.6, 3.8), Vector3(0.0, 1.14, 0.0), 23.0],
	"sebastiao": ["parado", 0.3, 6.0, Vector3(0.1, 1.7, 3.9), Vector3(-0.06, 1.36, 0.0), 21.0],
	"zepovinho": ["manguito", 0.62, 10.0, Vector3(0.2, 1.55, 4.0), Vector3(-0.05, 1.33, 0.0), 19.5],
	"forcados": ["parado", 0.4, 12.0, Vector3(0.2, 1.6, 3.9), Vector3(0.0, 1.27, 0.0), 20.5],
	"varina": ["parado", 0.5, 16.0, Vector3(0.2, 1.75, 4.6), Vector3(0.03, 1.52, 0.0), 19.5],
	"baleeiro": ["arpao", 0.17, 62.0, Vector3(0.2, 1.6, 4.4), Vector3(0.12, 1.30, 0.0), 23.0],
	"queijo": ["parado", 0.0, -58.0, Vector3(0.2, 1.0, 4.0), Vector3(0.0, 0.46, 0.0), 19.5],
	"adamastor": ["parado", 0.6, 22.0, Vector3(0.28, 1.5, 4.6), Vector3(0.08, 1.24, 0.0), 24.0],
	"galo": ["parado", 0.4, 55.0, Vector3(0.2, 1.0, 4.0), Vector3(0.02, 0.62, 0.0), 21.0],
	"sardinhas": ["correr", 0.10, 62.0, Vector3(0.1, 0.62, 2.2), Vector3(0.0, 0.27, 0.0), 21.0],
	"eletrico": ["parado", 0.0, 38.0, Vector3(0.3, 1.5, 6.4), Vector3(0.0, 0.88, 0.0), 23.0],
	"caravela": ["parado", 0.6, 36.0, Vector3(0.3, 2.0, 5.6), Vector3(0.0, 0.86, 0.0), 24.0],
	"pastel": ["parado", 0.0, 0.0, Vector3(0.1, 1.9, 2.4), Vector3(0.0, 0.10, 0.0), 21.0],
}

static func posar(tipo: String, f: Node3D) -> Array:
	var p: Array = POSES.get(tipo, ["parado", 0.0, -20.0, Vector3(0.4, 1.4, 4.6), Vector3(0, 0.9, 0), 25.0])
	f.rotation_degrees.y = p[2]
	if f.has_meta("anim"):
		var ap: AnimationPlayer = f.get_meta("anim")
		ap.play(p[0])
		ap.seek(p[1], true)
	return [p[3], p[4], p[5]]
