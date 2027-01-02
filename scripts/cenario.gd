class_name Cenario
extends Node3D
## Tudo o que não muda durante a partida, mais o rio e a maré.

var camara: Camera3D
var _agua: MeshInstance3D
var vida: Vida
var arena := 0            # qual das Arenas se vê
var _fixos := {}         # parte parada de cada arena já construída
var _areia: MeshInstance3D
var _peixes: MultiMeshInstance3D
var mundo: WorldEnvironment
var ar: Environment       # o das arenas; no menu inicial o mundo usa o do castelo
var sol: DirectionalLight3D
var _longe := {}         # o que só se vê nos menus
var _abalo := 0.0
var _vista := 1.0
var _vista_alvo := 1.0
var _t := 0.0
var plano := []        # onde está a câmara, para onde olha e a abertura, enquanto um filme a comanda
var luz_do_ceu := 0.7:   # vem dos níveis gráficos; cada arena multiplica-a pela sua claridade
	set(v):
		luz_do_ceu = v
		_iluminar()
var azul_do_ceu := 1.0        # também dos níveis gráficos: quanto da luz das sombras vem do céu desenhado
var entardece := false        # no minuto e meio final
var tarde := 0.0              # 0 de dia, 1 com o sol em baixo
## O ar de origem. Cada arena muda o que quiser em "ar".
const AR := {"tonemap_exposure": 0.95, "background_energy_multiplier": 1.0, "glow_intensity": 0.35, "sdfgi_energy": 1.0, "fog_enabled": false, "fog_light_color": Color("cfdceb"), "fog_density": 0.0012, "fog_sky_affect": 0.5}
const CAMARA := Vector3(16, 43.1, 29.4)
const OLHAR := Vector3(16, 0, 8.35)

func _ready() -> void:
	_luz()
	_rio()
	vida = Vida.new()
	add_child(vida)
	_peixes = vida.cardumes()
	_agua.add_child(_peixes)
	vestir(0)

func _exit_tree() -> void:
	Realista.arrumar()

## Constrói uma arena sem a mostrar, para mais tarde aparecer de repente.
func construir(qual: int) -> void:
	if _fixos.has(qual):
		return
	_fixos[qual] = Realista.peca("fixo", qual)
	_fixos[qual].visible = false
	add_child(_fixos[qual])
	if Arenas.DADOS[qual].get("longe", false):
		_longe[qual] = Realista.peca("longe", qual)
		_longe[qual].visible = false
		add_child(_longe[qual])
	vida.construir(qual)

## Deita fora as arenas que não estão a uso. O cais fica sempre: é o do menu, e dele vêm as bandeiras e as gaivotas.
func largar_outras() -> void:
	for i in _fixos.keys():
		if i in [0, arena]:
			continue
		_fixos[i].queue_free()
		_fixos.erase(i)
		if _longe.has(i):
			_longe[i].queue_free()
			_longe.erase(i)
		vida.largar(i)
		Realista.largar(i)

## Troca a arena que se vê.
func vestir(qual: int) -> void:
	construir(qual)
	arena = qual
	for i in _fixos:
		_fixos[i].visible = i == qual
		if _longe.has(i):
			_longe[i].visible = i == qual
	vida.vestir(qual)
	_agua.material_override = Realista.material("agua_%d" % qual)
	var d: Dictionary = Arenas.DADOS[qual]
	_areia.material_override = Realista.material(d.get("banco", "areia"))
	_peixes.visible = d.get("peixes", true)
	for k in AR:
		ar.set(k, d.get("ar", {}).get(k, AR[k]))
	_iluminar()

## A luz desta arena à hora que for. Ver tarde.gd.
func _iluminar() -> void:
	var d: Dictionary = Arenas.DADOS[arena]
	var f := Tarde.de(arena, azul_do_ceu == 1.0)
	var k := smoothstep(0.0, 1.0, tarde)
	var do_ar: Dictionary = AR.merged(d.get("ar", {}), true)
	sol.light_color = d.sol.lerp(f.sol, k)
	sol.light_energy = d.forca * lerpf(1.0, f.forca, k)
	sol.rotation_degrees = Tarde.DIA.lerp(f.rumo, k)
	ar.ambient_light_energy = luz_do_ceu * d.get("claridade", 1.0) * lerpf(1.0, f.ceu, k)
	ar.ambient_light_color = Tarde.CEU.lerp(f.sombra, k)
	ar.ambient_light_sky_contribution = azul_do_ceu * lerpf(1.0, f.mistura, k)
	ar.background_energy_multiplier = do_ar.background_energy_multiplier * lerpf(1.0, f.fundo, k)
	ar.fog_light_color = do_ar.fog_light_color.lerp(f.nevoeiro, k)
	var n: ShaderMaterial = vida.nuvens.material_override
	n.set_shader_parameter("claro", Tarde.CLARO.lerp(f.claro, k))
	n.set_shader_parameter("escuro", Tarde.ESCURO.lerp(f.escuro, k))
	if not d.has("agua_de"):
		_agua.material_override.set_shader_parameter("tarde", k * f.agua)

## Aproxima a câmara das figuras no menu e afasta-a para jogar.
func enquadrar(menu: bool) -> void:
	_vista_alvo = 1.0 if menu else 0.0

func abalar(forca := 1.0) -> void:
	_abalo = maxf(_abalo, forca)

func avancar(dt: float, nivel: float) -> void:
	_t += dt
	var hora := move_toward(tarde, 1.0 if entardece else 0.0, dt / (Tarde.SOBE if entardece else Tarde.DESCE))
	if hora != tarde:
		tarde = hora
		_iluminar()
	_abalo = maxf(0, _abalo - dt * 2.0)
	camara.h_offset = sin(_t * 47) * 0.22 * _abalo
	camara.v_offset = sin(_t * 61) * 0.22 * _abalo
	_vista = move_toward(_vista, _vista_alvo, dt * 1.1)
	var k := smoothstep(0.0, 1.0, _vista)
	camara.look_at_from_position(CAMARA.lerp(Arenas.DADOS[arena].camara, k), OLHAR.lerp(Arenas.DADOS[arena].olhar, k))
	camara.fov = lerpf(24, Arenas.DADOS[arena].get("abertura", 30.0), k)
	if not plano.is_empty():
		camara.look_at_from_position(plano[0], plano[1])
		camara.fov = plano[2]
	if _longe.has(arena):
		_longe[arena].visible = _vista > 0.0 or not plano.is_empty()
	_agua.position.y = lerpf(-0.78, -0.38, nivel)
	_areia.position.y = lerpf(-0.62, -1.35, nivel)
	vida.avancar(dt, _agua.position.y)

## Luz do estúdio onde se fotografam as cartas de loiça.
static func ambiente(ceu_visivel: bool) -> Environment:
	var e := Environment.new()
	var cm := ProceduralSkyMaterial.new()
	cm.sky_top_color = Color("4f8fd8")
	cm.sky_horizon_color = Color("dcebf5")
	cm.ground_horizon_color = Color("dcebf5")
	cm.ground_bottom_color = Color("6f94bd")
	e.sky = Sky.new()
	e.sky.sky_material = cm
	e.background_mode = Environment.BG_COLOR if ceu_visivel else Environment.BG_CLEAR_COLOR
	e.background_color = Color("174a90")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("f1e9e4")
	e.ambient_light_energy = 0.3
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	return e

static func sol_estudio() -> DirectionalLight3D:
	var s := DirectionalLight3D.new()
	s.rotation_degrees = Vector3(-52, -38, 0)
	s.light_color = Color("ffe9c8")
	s.light_energy = 0.3
	return s

func _luz() -> void:
	mundo = WorldEnvironment.new()
	ar = Realista.ambiente()
	mundo.environment = ar
	add_child(mundo)
	sol = Realista.sol()
	add_child(sol)
	camara = Camera3D.new()
	add_child(camara)
	camara.fov = 24
	camara.far = 300
	camara.look_at_from_position(CAMARA, OLHAR)
	camara.current = true

func _rio() -> void:
	var plano := PlaneMesh.new()
	plano.size = Vector2(260, 200)
	_agua = MeshInstance3D.new()
	_agua.mesh = plano
	_agua.position = Vector3(16, -0.4, 7)
	_agua.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_agua)
	var banco := SphereMesh.new()
	banco.radius = 1.0
	banco.height = 2.0
	_areia = MeshInstance3D.new()
	_areia.mesh = banco
	_areia.scale = Vector3(1.5, 0.62, 1.35)
	_areia.material_override = Realista.material("areia")
	_areia.position = Vector3(16, -1.3, 7)
	add_child(_areia)
