extends SceneTree
## Põe o mapa pintado em cima da mesa do castelo, à luz das velas, e tira-lhe o retrato que o jogo mostra.
## Guarda cena.png, a caravela sobre preto e sobre branco, e onde calha no ecrã cada ponto do papel (ecra.json).
## xvfb-run -a -s "-screen 0 2560x1440x24" godot --resolution 2560x1440 --path . -s res://ferramentas/mapa/cozer.gd -- <pasta de trabalho>
const CHAO := 0.845
const LARG := 1.58
const PROF := LARG * 1880 / 3200
var pasta: String = OS.get_cmdline_user_args()[0]
var c := Castelo.new()
var n := 0
var nau: Node3D
var ambiente := WorldEnvironment.new()

func _initialize() -> void:
	root.msaa_3d = Viewport.MSAA_8X
	root.add_child(c)
	c.montar()
	ambiente.environment = c.ambiente
	c.ambiente.glow_enabled = true
	c.ambiente.ssao_enabled = true
	root.add_child(ambiente)
	c.mostrar(true)
	for x in c._cena.get_children():
		if x is DirectionalLight3D:
			x.visible = false
		elif x is SpotLight3D:
			x.light_energy = 6.2
			x.light_color = Color(1.0, 0.91, 0.78)
			x.light_specular = 0.2
		elif not x is Light3D and x is Node3D and x.name != "sala" and not (x is MeshInstance3D and x.mesh == c._chamas[0].mesh):
			x.visible = false
	_mesa()
	var m := StandardMaterial3D.new()
	var i := Image.load_from_file(pasta + "/base.png")
	i.generate_mipmaps()
	m.albedo_texture = ImageTexture.create_from_image(i)
	m.albedo_color = Color(0.86, 0.92, 1.0)
	m.roughness = 0.85
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	_poe(_folha(), m, Vector3(0, CHAO + 0.004, 0.02))
	# à beira do mapa: peões do xadrez e moedas
	for d in [[-0.825, 0.16, false], [0.83, -0.13, true]]:
		var k := c._cena.get_node("peao").duplicate() as MeshInstance3D
		c._cena.add_child(k)
		k.visible = true
		k.position = Vector3(d[0], CHAO, d[1])
		if d[2]:
			var encarnado := StandardMaterial3D.new()
			encarnado.albedo_color = Color(0.30, 0.035, 0.06)
			encarnado.roughness = 0.34
			k.material_override = encarnado
	for d in [[0.835, 0.30, 0], [0.853, 0.335, 1], [0.828, 0.345, 0], [0.84, 0.318, 2], [-0.84, -0.20, 0], [-0.822, -0.23, 1]]:
		_cilindro(0.017, 0.0175, 0.004, _ouro(), Vector3(d[0], CHAO + 0.003 + d[2] * 0.0045, d[1]))
	nau = Node3D.new()
	nau.position = Vector3(0, CHAO + 0.06, 0.02)
	nau.rotation_degrees.x = -42
	nau.add_child(c._figura("caravela", 0.075, 150))
	nau.visible = false
	c._cena.add_child(nau)
	c.camara.transform = Transform3D(Basis.IDENTITY, Vector3(0, 2.13, 0.16)).looking_at(Vector3(0, CHAO, 0.018))
	c.camara.fov = 41.0
	c.camara.make_current()

func _altura(x: float, z: float) -> float:
	var bx := maxf(0.0, absf(x - 0.5) * 2.0 - 0.86) / 0.14
	var bz := maxf(0.0, absf(z - 0.5) * 2.0 - 0.8) / 0.2
	var dobra := fposmod(x * 3.0 + 0.5, 1.0) - 0.5
	return 0.004 + 0.0022 * sin(x * 11.0 + 1.0) * sin(z * 7.0) - 0.0035 * exp(-pow(dobra * 16.0, 2)) + 0.045 * pow(bx * bz, 1.3) + 0.008 * bx * bx

func _folha() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in 95:
		for i in 161:
			st.set_uv(Vector2(i / 160.0, j / 94.0))
			st.add_vertex(Vector3((i / 160.0 - 0.5) * LARG, _altura(i / 160.0, j / 94.0), (j / 94.0 - 0.5) * PROF))
	for j in 94:
		for i in 160:
			var k := j * 161 + i
			for v in [k, k + 1, k + 161, k + 1, k + 162, k + 161]:
				st.add_index(v)
	st.generate_normals()
	return st.commit()

func _poe(m: Mesh, mat: Material, p: Vector3) -> void:
	var x := MeshInstance3D.new()
	x.mesh = m
	x.material_override = mat
	x.position = p
	c._cena.add_child(x)

func _cilindro(cima: float, baixo: float, alto: float, mat: Material, p: Vector3) -> void:
	var m := CylinderMesh.new()
	m.top_radius = cima
	m.bottom_radius = baixo
	m.height = alto
	_poe(m, mat, p)

func _ouro() -> StandardMaterial3D:
	var o := StandardMaterial3D.new()
	o.albedo_color = Color(0.95, 0.66, 0.25)
	o.metallic = 0.85
	o.roughness = 0.3
	return o

func _mesa() -> void:
	var madeira: StandardMaterial3D = Realista._pbr("madeira", 1.1, Color(0.50, 0.36, 0.27), 1.0, false)
	madeira.uv1_triplanar = true
	madeira.uv1_world_triplanar = true
	var tampo := BoxMesh.new()
	tampo.size = Vector3(3.0, 0.10, 1.9)
	_poe(tampo, madeira, Vector3(0, CHAO - 0.052, 0.05))
	for x in c._chamas:
		x.visible = false
	var velas := [[-0.88, -0.47, 0.13], [0.90, -0.45, 0.09]]
	for i in velas.size():
		var p := Vector3(velas[i][0], CHAO, velas[i][1])
		var alto: float = velas[i][2]
		for d in [[0.055, 0.060, 0.012, 0.004], [0.018, 0.030, 0.03, 0.025], [0.030, 0.022, 0.012, 0.045]]:
			_cilindro(d[0], d[1], d[2], _ouro(), p + Vector3(0, d[3], 0))
		var cera := StandardMaterial3D.new()
		cera.albedo_color = Color(0.93, 0.86, 0.70)
		cera.roughness = 0.5
		cera.emission_enabled = true
		cera.emission = Color(1.0, 0.55, 0.2)
		cera.emission_energy_multiplier = 0.25
		_cilindro(0.0165, 0.018, alto, cera, p + Vector3(0, 0.05 + alto / 2, 0))
		c._chamas[i].visible = true
		c._chamas[i].position = p + Vector3(0, 0.052 + alto, 0)
		c._velas[i].position = p + Vector3(0, 0.13 + alto, 0.0)
		c._velas[i].light_energy = 0.42
		c._velas[i].light_specular = 0.3

func _process(_dt: float) -> bool:
	n += 1
	if n == 8:
		_guardar("cena")
		var o := []
		for j in 21:
			for i in 21:
				var x := 0.04 + 0.92 * i / 20
				var z := 0.06 + 0.88 * j / 20
				var q := c.camara.unproject_position(c._cena.global_transform * Vector3((x - 0.5) * LARG, CHAO + 0.004 + _altura(x, z), (z - 0.5) * PROF + 0.02))
				o.append([x * 3200, z * 1880, q.x, q.y])
		FileAccess.open(pasta + "/ecra.json", FileAccess.WRITE).store_string(JSON.stringify({"larg": root.get_visible_rect().size.x, "pontos": o}))
		for x in c._cena.get_children():
			if x is Node3D and not x is Light3D:
				x.visible = x == nau
		c.ambiente.background_mode = Environment.BG_COLOR
		c.ambiente.background_color = Color.BLACK
		c.ambiente.glow_enabled = false
	elif n == 14:
		_guardar("nau_preto")
		c.ambiente.background_color = Color.WHITE
	elif n == 20:
		_guardar("nau_branco")
		return true
	return false

func _guardar(nome: String) -> void:
	root.get_texture().get_image().save_png(pasta + "/" + nome + ".png")
