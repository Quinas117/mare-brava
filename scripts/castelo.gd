class_name Castelo
extends Node3D
## A cena do menu inicial: à luz das velas, D. Afonso Henriques e D. Teresa jogam xadrez, e as figuras do jogo em cima do tabuleiro
## são os botões. As malhas paradas, as duas pessoas e os movimentos vêm de realista/castelo/castelo.scn (ferramentas/castelo/cozer.gd).
## Medidas em metros, com a origem no chão, a meio da mesa; a cena toda é ampliada como as figuras.

const CENA := "res://realista/castelo/castelo.scn"
const TAMPO := 0.76
const CASA := 0.15
const CAMARA := [Vector3(0, 2.12, 3.25), Vector3(0, 1.085, 0.0), 27.6]  # de onde, para onde e a abertura
## Peças que são botões: figura, coluna, linha, tamanho, rumo em graus e raio da base.
const PECAS := {
	"Jogar": ["galo", 3.5, 2.1, 0.285, 52, 0.088],
	"Campanha": ["caravela", 1.12, 3.3, 0.180, 40, 0.078],
	"Baralho": ["padeira", 5.88, 3.3, 0.175, -10, 0.072],
	"Aprender": ["mister", 0.25, 7.0, 0.105, 12, 0.060],
	"Opções": ["eletrico", 3.5, 7.15, 0.070, 62, 0.070],
	"Sair": ["sebastiao", 6.75, 7.0, 0.105, -12, 0.060],
}
## Peças paradas, talhadas em marfim ou pintadas de bordô: figura, coluna, linha, tamanho, rumo e se é de marfim.
const TALHADAS := [["viriato", 1, 0, 0.118, 50, true], ["padeira", 0, 1, 0.115, 60, true], ["caretos", 6, 0, 0.128, -50, false], ["zepovinho", 7, 1, 0.115, -60, false]]
const ERGUE := 0.022     # quanto sobe a peça escolhida
## Onde nasce cada chama e a força da luz que dá.
const VELAS := [[Vector3(-0.34, TAMPO + 0.518, -0.625), 1.25], [Vector3(0.34, TAMPO + 0.518, -0.625), 1.25], [Vector3(-1.72, 1.688, -1.55), 2.4], [Vector3(1.72, 1.688, -1.55), 2.4]]

signal mudou(a_vista: bool)

var camara := Camera3D.new()
var ambiente := _ar()
var a_vista := false
var _arena: Arena
var _cena: Node3D
var _pecas := {}        # nome -> {no, fig, alto}
var _velas: Array[OmniLight3D] = []
var _chamas: Array[MeshInstance3D] = []
var _chama: MeshInstance3D
var _escolhida := ""
var _t := 0.0

func _init(arena: Arena = null) -> void:
	_arena = arena
	scale = Vector3.ONE * Realista.TAMANHO
	visible = false
	process_mode = PROCESS_MODE_DISABLED
	camara.fov = CAMARA[2]
	camara.near = 0.05
	camara.transform = Transform3D(Basis.IDENTITY, CAMARA[0]).looking_at(CAMARA[1])
	add_child(camara)

## Troca entre o castelo e a arena. Só se desenha um de cada vez; quem chama tapa o ecrã antes.
func mostrar(sim: bool) -> void:
	a_vista = sim
	visible = sim
	process_mode = PROCESS_MODE_INHERIT if sim else PROCESS_MODE_DISABLED
	if _arena != null:
		_arena.visible = not sim
		_arena.cenario.visible = not sim
		_arena.cenario.mundo.environment = ambiente if sim else _arena.cenario.ar
		(camara if sim else _arena.cenario.camara).make_current()
	mudou.emit(sim)

static func pedir() -> void:
	ResourceLoader.load_threaded_request(CENA)

## Casas de 0 a 7; a linha 7 é a mais perto de quem vê.
static func casa(c: float, l: float) -> Vector3:
	return Vector3((c - 3.5) * CASA, TAMPO + 0.045, (l - 3.5) * CASA)

func montar() -> void:
	_cena = (load(CENA) as PackedScene).instantiate()
	add_child(_cena)
	for x in [["afonso", 0], ["teresa", 1]]:
		Gente.vestir(_cena.get_node(x[0]).find_children("*", "MeshInstance3D", true, false), x[0], x[1], true)
	var base: MeshInstance3D = _cena.get_node("base")
	_cena.remove_child(base)
	for nome in PECAS:
		_pecas[nome] = _peca(PECAS[nome], base)
	base.free()
	_chama = _cena.get_node("chama")
	_cena.remove_child(_chama)
	for x in TALHADAS:
		_talhar(x)
	_luzes()
	(_cena.get_node("Movimentos") as AnimationPlayer).play("xadrez")

func _figura(tipo: String, k: float, rumo: float) -> Node3D:
	var f := Realista.nova_figura(tipo, 0)
	f.scale = Vector3.ONE * k
	f.rotation_degrees.y = rumo
	var ap: AnimationPlayer = f.get_meta("anim")
	ap.play("parado")
	ap.seek(0.3, true)
	for m: MeshInstance3D in f.find_children("*", "MeshInstance3D", true, false):
		m.layers = 2
		m.lod_bias = 20.0
	return f

func _peca(d: Array, molde: MeshInstance3D) -> Dictionary:
	var no := Node3D.new()
	no.position = casa(d[1], d[2])
	_cena.add_child(no)
	var base := molde.duplicate() as MeshInstance3D
	base.scale = Vector3(d[5], 1, d[5])
	no.add_child(base)
	var f := _figura(d[0], d[3], d[4])
	f.position.y = 0.030
	no.add_child(f)
	return {"no": no, "fig": f, "alto": 0.0}

## Uma figura do jogo como se fosse talhada numa só matéria.
func _talhar(d: Array) -> void:
	var f := _figura(d[0], d[3], d[4])
	f.position = casa(d[1], d[2]) + Vector3(0, 0.030, 0)
	_cena.add_child(f)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.86, 0.77, 0.60) if d[5] else Color(0.30, 0.035, 0.06)
	m.roughness = 0.38 if d[5] else 0.34
	m.clearcoat_enabled = true
	m.clearcoat = 0.3 if d[5] else 0.5
	m.clearcoat_roughness = 0.15
	for x: MeshInstance3D in f.get_meta("malhas"):
		x.visible = not String(x.name).begins_with("fios")
		for i in x.mesh.get_surface_count():
			x.set_surface_override_material(i, m)

static func _ar() -> Environment:
	var e := Realista.ambiente()
	(e.sky.sky_material as PanoramaSkyMaterial).energy_multiplier = 0.35
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.03, 0.06, 0.14)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.50, 0.55, 0.80)
	e.ambient_light_energy = 0.28
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.glow_hdr_threshold = 1.3
	e.tonemap_exposure = 1.1
	return e

func _luzes() -> void:
	for v in VELAS:   # sem sombras: as de um ponto de luz obrigavam a placa a preparar mais uma versão de cada material do jogo
		var o := OmniLight3D.new()
		o.position = v[0] + Vector3(0, 0.052, 0.02)
		o.light_color = Color(1.0, 0.62, 0.30)
		o.light_energy = v[1]
		o.set_meta("forca", v[1])
		o.omni_range = 6.0
		_cena.add_child(o)
		_velas.append(o)
		var c := _chama.duplicate() as MeshInstance3D
		c.position = v[0]
		_cena.add_child(c)
		_chamas.append(c)
	_chama.free()
	var lustre := SpotLight3D.new()   # por cima, fora do que se vê
	lustre.position = Vector3(0.5, 3.3, 1.7)
	lustre.rotation_degrees = Vector3(-60, 14, 0)
	lustre.spot_angle = 48
	lustre.spot_range = 14
	lustre.light_color = Color(1.0, 0.74, 0.46)
	lustre.light_energy = 7.5
	lustre.light_size = 0.15
	lustre.shadow_enabled = true
	lustre.shadow_bias = 0.12
	lustre.shadow_normal_bias = 3.0
	_cena.add_child(lustre)
	var lua := DirectionalLight3D.new()
	lua.rotation_degrees = Vector3(-32, 158, 0)
	lua.light_color = Color(0.45, 0.60, 1.0)
	lua.light_energy = 0.9
	lua.shadow_enabled = true
	lua.directional_shadow_max_distance = 20
	lua.light_cull_mask = 1   # a lua só dá na sala; em cima das pessoas fazia manchas
	_cena.add_child(lua)

## Peça escolhida com o rato ou com as setas: sobe um pouco e mexe-se. Vazio para nenhuma.
func escolher(nome: String) -> void:
	_escolhida = nome

## Onde fica no ecrã a beira da frente da base de uma peça.
func no_ecra(nome: String) -> Vector2:
	return camara.unproject_position(global_transform * (casa(PECAS[nome][1], PECAS[nome][2]) + Vector3(0, 0, 0.065)))

func avancar(dt: float) -> void:
	_t += dt
	for i in _velas.size():   # a chama nunca está quieta
		var v := _velas[i]
		var k := 1.0 + 0.05 * sin(_t * 7.3 + i * 2.1) + 0.04 * sin(_t * 12.7 + i * 4.3) + 0.03 * sin(_t * 3.1 + i)
		v.light_energy = v.get_meta("forca") * k
		_chamas[i].scale = Vector3(1.0, k * k * k, 1.0)
		_chamas[i].rotation.z = 0.10 * sin(_t * 2.3 + i * 1.7)
	for nome in _pecas:
		var p: Dictionary = _pecas[nome]
		var sim: bool = nome == _escolhida
		p.alto = lerpf(p.alto, 1.0 if sim else 0.0, 1.0 - exp(-dt * 12.0))
		p.no.position.y = TAMPO + 0.045 + ERGUE * p.alto
		if sim:
			(p.fig.get_meta("anim") as AnimationPlayer).advance(dt)
