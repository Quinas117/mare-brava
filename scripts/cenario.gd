class_name Cenario
extends Node3D
## Tudo o que não muda durante a partida, mais o rio e a maré.

var camara: Camera3D
var _agua: MeshInstance3D
var _areia: MeshInstance3D
var _barcos: Array[Node3D] = []
var _abalo := 0.0
var _vista := 1.0
var _vista_alvo := 1.0
var _gaivotas: Array[Dictionary] = []
var _t := 0.0
const CAMARA_MENU := Vector3(18.4, 7.2, 21.5)
const OLHAR_MENU := Vector3(18.4, 1.9, 8.0)
const CAMARA := Vector3(16, 34, 40.2)
const OLHAR := Vector3(16, 0, 8.75)

func _ready() -> void:
	_luz()
	_chao()
	_rio()
	_casario()
	_enfeites()

func _enfeites() -> void:
	for x in [[Vector3(9, 6.2, 1), 9.0, .32, 0.0], [Vector3(24, 7, 3), 8.0, -.27, 2.0], [Vector3(16, 5.4, -1), 5.0, .4, 4.0]]:
		var pecas := Bonecos.pecas("gaivota", 0)
		var n := MeshInstance3D.new()
		n.mesh = pecas.corpo
		n.scale = Vector3.ONE * 1.3
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(n)
		var asas := []
		for a in pecas.partes:
			var m := MeshInstance3D.new()
			m.mesh = a.malha
			m.position = a.pivo
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			n.add_child(m)
			asas.append(m)
		_gaivotas.append({"no": n, "asas": asas, "centro": x[0], "raio": x[1], "v": x[2], "fase": x[3]})
	var g := Node3D.new()
	# bandeirinhas de festa entre candeeiros, no cais
	var cores := [Desenho.EQUIPA[0], Desenho.OCRE, Color("d2453b"), Desenho.VERDE]
	for troco in [[-2.5, 13.2], [18.8, 34.5]]:
		var passos := 3
		var largo: float = (troco[1] - troco[0]) / passos
		for i in passos + 1:
			var x: float = troco[0] + i * largo
			Bonecos.por(g, Bonecos.cone(.07, .05, 2.6, 10), Desenho.FUNDO, Vector3(x, 1.1, -.75))
			Bonecos.por(g, Bonecos.bola(.17, 14), Color("fff0b8"), Vector3(x, 2.5, -.75))
			Bonecos.por(g, Bonecos.cone(.2, .03, .14, 10), Desenho.FUNDO, Vector3(x, 2.7, -.75))
			if i == passos:
				continue
			for k in 9:
				var f := (k + .5) / 9.0
				var y := 2.25 - sin(f * PI) * .5
				Bonecos.por(g, Bonecos.cone(.0, .15, .3, 3), cores[(k + i) % 4], Vector3(x + f * largo, y, -.75), Vector3(0, 90, 0), Vector3(.2, 1, 1))
	# cestos de laranjas, barris e redes
	for q in [Vector3(3, 0, -.6), Vector3(10.2, 0, -.55), Vector3(21.5, 0, -.6), Vector3(29.4, 0, -.55)]:
		Bonecos.por(g, Bonecos.cone(.24, .32, .36, 14), Color("b87a3d"), q + Vector3(0, .05, 0), Vector3.ZERO, Vector3.ONE, .7)
		for i in 5:
			Bonecos.por(g, Bonecos.bola(.12, 10), Color("ee8a1f"), q + Vector3(cos(i * 1.3) * .15, .28 + (.1 if i == 4 else 0.0), sin(i * 1.3) * .15))
		Bonecos.por(g, Bonecos.cone(.26, .26, .6, 14), Color("7d4a24"), q + Vector3(.75, .12, 0), Vector3.ZERO, Vector3.ONE, .7)
		for h in [-.1, .32]:
			Bonecos.por(g, Bonecos.cone(.275, .275, .06, 14), Desenho.PEDRA, q + Vector3(.75, h, 0))
	_juntar(g)

## Aproxima a câmara das figuras no menu e afasta-a para jogar.
func enquadrar(menu: bool) -> void:
	_vista_alvo = 1.0 if menu else 0.0

func abalar(forca := 1.0) -> void:
	_abalo = maxf(_abalo, forca)

func avancar(dt: float, nivel: float) -> void:
	_t += dt
	_abalo = maxf(0, _abalo - dt * 2.0)
	camara.h_offset = sin(_t * 47) * 0.22 * _abalo
	camara.v_offset = sin(_t * 61) * 0.22 * _abalo
	_vista = move_toward(_vista, _vista_alvo, dt * 1.1)
	var k := smoothstep(0.0, 1.0, _vista)
	camara.look_at_from_position(CAMARA.lerp(CAMARA_MENU, k), OLHAR.lerp(OLHAR_MENU, k))
	camara.fov = lerpf(24, 30, k)
	for g in _gaivotas:
		var a: float = _t * g.v + g.fase
		g.no.position = g.centro + Vector3(cos(a) * g.raio, sin(_t * .7 + g.fase) * .4, sin(a) * g.raio * .55)
		g.no.rotation.y = -a - PI / 2 * signf(g.v) if g.v > 0 else -a + PI / 2
		for i in 2:
			g.asas[i].rotation.x = (1 if i == 0 else -1) * sin(_t * 6 + g.fase) * 0.5
	_agua.position.y = lerpf(-0.78, -0.38, nivel)
	_areia.position.y = lerpf(-0.62, -1.35, nivel)
	for i in _barcos.size():
		_barcos[i].position.y = _agua.position.y + sin(_t * 1.3 + i * 2) * 0.05
		_barcos[i].rotation.x = sin(_t * 0.9 + i) * 0.04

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

static func sol() -> DirectionalLight3D:
	var s := DirectionalLight3D.new()
	s.rotation_degrees = Vector3(-52, -38, 0)
	s.light_color = Color("ffe9c8")
	s.light_energy = 0.3
	return s

func _luz() -> void:
	var amb := WorldEnvironment.new()
	amb.environment = ambiente(true)
	add_child(amb)
	var s := sol()
	s.shadow_enabled = true
	s.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	s.directional_shadow_max_distance = 75
	add_child(s)
	camara = Camera3D.new()
	add_child(camara)
	camara.fov = 24
	camara.look_at_from_position(CAMARA, OLHAR)
	camara.current = true

func _chao() -> void:
	var vp := SubViewport.new()
	vp.size = Vector2i(int(Partida.L * 72), int(Partida.A * 72))
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	vp.disable_3d = true
	vp.add_child(preload("res://scripts/azulejos.gd").new())
	add_child(vp)
	var fixo := Node3D.new()
	for x in [0.0, 17.0]:
		var plano := PlaneMesh.new()
		plano.size = Vector2(15, 14)
		var m := StandardMaterial3D.new()
		m.albedo_texture = vp.get_texture()
		m.uv1_scale = Vector3(15.0 / 32, 1, 1)
		m.uv1_offset = Vector3(x / 32.0, 0, 0)
		m.roughness = 0.3
		var chao := MeshInstance3D.new()
		chao.mesh = plano
		chao.material_override = m
		chao.position = Vector3(x + 7.5, 0.002, 7)
		chao.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(chao)
		Bonecos.por(fixo, Bonecos.caixa(Vector3(15, 1.4, 14)), Desenho.VIDRADO.darkened(0.08), Vector3(x + 7.5, -0.71, 7))
		Bonecos.por(fixo, Bonecos.caixa(Vector3(0.3, 0.34, 14.5)), Desenho.OCRE, Vector3(-0.15 if x < 1 else 32.15, 0, 7))
		for z in [-0.12, 14.12]:
			Bonecos.por(fixo, Bonecos.caixa(Vector3(15, 0.34, 0.25)), Desenho.OCRE, Vector3(x + 7.5, 0, z))
	for z in [2.5, 11.5]:
		Bonecos.por(fixo, Bonecos.caixa(Vector3(3, 0.3, 2)), Desenho.PEDRA, Vector3(16, -0.1, z), Vector3.ZERO, Vector3.ONE, 0.8)
		for i in 5:
			Bonecos.por(fixo, Bonecos.caixa(Vector3(0.04, 0.02, 1.8)), Desenho.PEDRA.darkened(0.25), Vector3(14.9 + i * 0.55, 0.055, z), Vector3.ZERO, Vector3.ONE, 0.8)
		for s in [-1.05, 1.05]:
			Bonecos.por(fixo, Bonecos.caixa(Vector3(3, 0.35, 0.2)), Desenho.VIDRADO, Vector3(16, 0.18, z + s))
			for x in [14.6, 17.4]:
				Bonecos.por(fixo, Bonecos.bola(0.2), Desenho.OCRE, Vector3(x, 0.48, z + s))
	_juntar(fixo)

func _juntar(g: Node3D) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = Bonecos.juntar(g)
	add_child(n)
	return n

func _rio() -> void:
	var sh := Shader.new()
	sh.code = "shader_type spatial;
varying vec3 w;
void vertex(){ w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	vec2 p = w.xz * 1.35;
	p.y += TIME * 0.35;
	p.x += mod(floor(p.y), 2.0) * 0.5;
	vec2 f = fract(p) - vec2(0.5, 0.15);
	float arco = smoothstep(0.07, 0.03, abs(length(f) - 0.42)) * step(0.0, f.y);
	float brilho = 0.5 + 0.5 * sin(w.x * 1.7 + w.z * 1.1 + TIME);
	float espuma = smoothstep(0.24, 0.1, min(abs(w.x - 15.0), abs(w.x - 17.0)) + 0.05 * sin(w.z * 5.0 + TIME * 2.0)) * step(-0.3, w.z) * step(w.z, 14.3);
	vec3 c = mix(vec3(0.012, 0.09, 0.33), vec3(0.018, 0.14, 0.45), brilho);
	c = mix(c, vec3(0.2, 0.43, 0.8), arco * 0.45);
	ALBEDO = mix(c, vec3(0.8, 0.9, 1.0), espuma * 0.7);
	ROUGHNESS = 0.35;
}"
	var m := ShaderMaterial.new()
	m.shader = sh
	var plano := PlaneMesh.new()
	plano.size = Vector2(110, 70)
	_agua = MeshInstance3D.new()
	_agua.mesh = plano
	_agua.material_override = m
	_agua.position = Vector3(16, -0.4, 7)
	_agua.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_agua)
	var g := Node3D.new()
	Bonecos.por(g, Bonecos.bola(1.0), Desenho.AREIA, Vector3.ZERO, Vector3.ZERO, Vector3(1.55, 0.62, 1.35), 0.95)
	for q in [Vector3(-0.4, 0.57, 0.3), Vector3(0.45, 0.56, -0.35)]:
		Bonecos.por(g, Bonecos.cone(0.13, 0.0, 0.14, 7), Color("e8927c"), q)
	_areia = _juntar(g)
	_areia.position = Vector3(16, -1.3, 7)

func _casario() -> void:
	var g := Node3D.new()
	var paredes := [Desenho.VIDRADO, Color("f0cd70"), Color("e39a8c"), Color("9dbdd2")]
	for i in 12:
		var x := -3.2 + i * 3.5
		if x > 13 and x < 19:
			continue
		var h := 1.7 + (i * 7 % 5) * 0.32
		Bonecos.por(g, Bonecos.caixa(Vector3(2.5, h + 0.8, 2)), paredes[i % 4], Vector3(x, h / 2 - 0.4, -2.9), Vector3.ZERO, Vector3.ONE, 0.7)
		Bonecos.por(g, Bonecos.caixa(Vector3(2.56, 0.35, 2.06)), Desenho.COBALTO, Vector3(x, 0.05, -2.9), Vector3.ZERO, Vector3.ONE, 0.7)
		var telhado := PrismMesh.new()
		telhado.size = Vector3(2.9, 0.9, 2.4)
		Bonecos.por(g, telhado, Color("c24f2b"), Vector3(x, h + 0.42, -2.9), Vector3.ZERO, Vector3.ONE, 0.7)
		Bonecos.por(g, Bonecos.caixa(Vector3(0.3, 0.7, 0.3)), Desenho.VIDRADO, Vector3(x + 0.7, h + 0.7, -3.2), Vector3.ZERO, Vector3.ONE, 0.7)
		for k in [-0.65, 0.65]:
			Bonecos.por(g, Bonecos.caixa(Vector3(0.5, 0.75, 0.06)), Desenho.VIDRADO, Vector3(x + k, h * 0.58, -1.89))
			Bonecos.por(g, Bonecos.caixa(Vector3(0.36, 0.6, 0.08)), Desenho.FUNDO, Vector3(x + k, h * 0.58, -1.87))
			Bonecos.por(g, Bonecos.caixa(Vector3(0.56, 0.12, 0.2)), Desenho.VERDE, Vector3(x + k, h * 0.58 - 0.42, -1.82))
			Bonecos.por(g, Bonecos.bola(0.09, 10), Color("d2453b"), Vector3(x + k - 0.12, h * 0.58 - 0.3, -1.78))
			Bonecos.por(g, Bonecos.bola(0.09, 10), Desenho.OCRE, Vector3(x + k + 0.12, h * 0.58 - 0.3, -1.78))
		Bonecos.por(g, Bonecos.caixa(Vector3(0.45, 0.8, 0.08)), Desenho.VERDE, Vector3(x, 0.3, -1.88))
		# laranjeira entre casas
		var a := x + 1.75
		if a < 13 or a > 19:
			Bonecos.por(g, Bonecos.cone(0.12, 0.09, 1.0, 10), Color("8a5a2b"), Vector3(a, 0.3, -1.4), Vector3.ZERO, Vector3.ONE, 0.7)
			Bonecos.por(g, Bonecos.bola(0.62, 14), Desenho.VERDE, Vector3(a, 1.15, -1.4), Vector3.ZERO, Vector3.ONE, 0.6)
			for q in [Vector3(0.3, 0.2, 0.5), Vector3(-0.35, 0.05, 0.48), Vector3(0.05, -0.25, 0.56), Vector3(-0.1, 0.42, 0.42)]:
				Bonecos.por(g, Bonecos.bola(0.11, 10), Color("ee8a1f"), Vector3(a, 1.15, -1.4) + q)
	# cais onde assenta o casario
	for lado in [[-9.0, 14.4], [17.6, 41.0]]:
		Bonecos.por(g, Bonecos.caixa(Vector3(lado[1] - lado[0], 1.2, 4.2)), Desenho.PEDRA.lightened(0.15), Vector3((lado[0] + lado[1]) / 2, -0.72, -2.4), Vector3.ZERO, Vector3.ONE, 0.8)
	_juntar(g)
	for q in [[Vector3(16, 0, -4.4), 0.0, 1.25], [Vector3(16.1, 0, 15.6), 90.0, 0.8]]:
		var b := _juntar(_barco())
		b.position = q[0]
		b.rotation_degrees.y = q[1]
		b.scale = Vector3.ONE * q[2]
		_barcos.append(b)

func _barco() -> Node3D:
	var g := Node3D.new()
	var pau := Color("7d4a24")
	Bonecos.por(g, Bonecos.bola(1.0, 20), pau, Vector3(0, 0.1, 0), Vector3.ZERO, Vector3(1.25, 0.45, 0.5), 0.6)
	Bonecos.por(g, Bonecos.caixa(Vector3(1.9, 0.12, 0.8)), Desenho.OCRE, Vector3(0, 0.42, 0))
	Bonecos.membro(g, Vector3(0, 0.4, 0), Vector3(0, 2.3, 0), 0.05, pau)
	Bonecos.por(g, Bonecos.bola(0.75, 20), Desenho.VIDRADO, Vector3(0.12, 1.5, 0), Vector3.ZERO, Vector3(0.3, 0.85, 1.0))
	Bonecos.por(g, Bonecos.caixa(Vector3(0.5, 0.25, 0.04)), Desenho.EQUIPA[0], Vector3(-0.25, 2.25, 0))
	return g
