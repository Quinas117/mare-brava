class_name Gente
extends RefCounted
## Figuras de qualidade máxima, feitas por ferramentas/gente/. Cada uma tem dois modelos com o mesmo esqueleto:
## <nome>.glb para as partidas e <nome>_perto.glb para o menu e as imagens das cartas.

const PASTA := "res://realista/gente/"
const FEITAS := ["craque"]
const EQUIPA := [Color(0.016, 0.062, 0.33), Color(0.62, 0.17, 0.012)]  # em luz linear

static var _feitos := {}
static var _bola: Mesh

static func tem(tipo: String) -> bool:
	return tipo in FEITAS

static func modelo(tipo: String, perto: bool) -> PackedScene:
	return load(PASTA + tipo + ("_perto.glb" if perto else ".glb"))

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
		if String(m.name).begins_with("fios") and not perto:
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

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
			return _sombreador("pele", {"cor": _tex(tipo + "_pele.jpg"), "rel": _tex(tipo + "_pele_n.jpg"), "poros": _tex("poros_n.png"),
				"barba": _tex("barba.png"), "sss": 0.25 if perto else 0.0})
		"olho": return _sombreador("olho")
		"pestana": return _sombreador("pestana", {"cor": _tex("pestanas.png")})
		"fio": return _sombreador("fio")
		"meias": return _sombreador("meias", {"equipa": equipa})
		"chuteiras": return _sombreador("calcado", {"cor": _tex("chuteiras.jpg"), "rel": _tex("chuteiras_n.jpg")})
		"pano_cam", "pano_cal":
			return _sombreador("camisola", {"malha_n": _tex("malha_n.png"), "malha_h": _tex("malha_h.png"), "calcao": n == "pano_cal",
				"emblema": _tex("emblema.png"), "numero": _tex("numero.png"), "equipa": equipa})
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
}

static func posar(tipo: String, f: Node3D) -> Array:
	var p: Array = POSES.get(tipo, ["parado", 0.0, -20.0, Vector3(0.4, 1.4, 4.6), Vector3(0, 0.9, 0), 25.0])
	f.rotation_degrees.y = p[2]
	if f.has_meta("anim"):
		var ap: AnimationPlayer = f.get_meta("anim")
		ap.play(p[0])
		ap.seek(p[1], true)
	return [p[3], p[4], p[5]]
