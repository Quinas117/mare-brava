extends SceneTree
## Faz realista/castelo/castelo.scn, a cena do menu inicial: a sala, a mesa, as peças paradas, D. Afonso Henriques e D. Teresa,
## já sentados e com os movimentos gravados. O jogo só a lê: as luzes, as peças dos botões e o resto estão em scripts/castelo.gd.
## Correr quando mudarem os modelos afonso_perto.glb ou teresa_perto.glb, ou alguma medida daqui. Não precisa de placa gráfica:
## godot --headless --path . -s res://ferramentas/castelo/cozer.gd [-- parado]   ("parado": só a primeira pose, para experimentar depressa)
## Medidas em metros, com a origem no chão, a meio da mesa. A cena toda é depois ampliada como as figuras do jogo.

const TAMPO := Castelo.TAMPO
const CASA := Castelo.CASA
const SAIDA := "res://realista/castelo/castelo.scn"
const DURA := 18.0
const POR_SEGUNDO := 15
## Pormenor que se perde ao simplificar as malhas, em metros. A câmara está sempre a seis metros: um píxel tem um a dois milímetros.
const PERDE := 0.0026
var mesa := Node3D.new()
var _mats := {}
var n := 0

func _initialize() -> void:
	mesa.name = "Castelo"
	root.add_child(mesa)

func _process(_dt: float) -> bool:
	n += 1
	if n < 2:   # os esqueletos só aceitam poses depois da primeira imagem
		return false
	_sala()
	_juntar("sala", 1)
	_moveis()
	_tabuleiro()
	_juntar("mesa", 2)
	_base(Vector3.ZERO, 1.0, _mat(Color(0.90, 0.63, 0.22), 0.42, 0.95))
	_juntar("base", 2)
	var chama := _mat(Color(1, 0.7, 0.3))
	chama.emission_enabled = true
	chama.emission = Color(1.0, 0.60, 0.20)
	chama.emission_energy_multiplier = 7.0
	_por(_torno([[0, 0.055], [0.004, 0.04], [0.009, 0.016], [0.006, 0.004], [0, 0]], 16), chama, Vector3.ZERO)
	_juntar("chama", 1)
	mesa.get_node("chama").cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_gente()
	var p := PackedScene.new()
	for x in mesa.find_children("*", "", true, false):
		x.owner = mesa
	p.pack(mesa)
	print("gravar: ", error_string(ResourceSaver.save(p, SAIDA, ResourceSaver.FLAG_COMPRESS)), ", ", FileAccess.get_file_as_bytes(SAIDA).size() / 1048576.0, " MB")
	return true

## Junta tudo o que está solto na mesa numa malha só, com uma superfície por material.
func _juntar(nome: String, camada: int) -> void:
	var por := {}
	var saem := []
	for m: MeshInstance3D in mesa.find_children("*", "MeshInstance3D", true, false):
		if not m.has_meta("solta"):
			continue
		saem.append(m)
		if not por.has(m.material_override):
			por[m.material_override] = [PackedVector3Array(), PackedVector3Array(), PackedVector2Array(), PackedFloat32Array(), PackedInt32Array()]
		var g: Array = por[m.material_override]
		var onde := m.transform
		var pai: Node3D = m.get_parent()
		while pai != mesa:
			onde = pai.transform * onde
			pai = pai.get_parent()
		var nb := onde.basis.inverse().transposed()
		var a: Array = m.mesh.surface_get_arrays(0)
		var de: int = g[0].size()
		for v: Vector3 in a[Mesh.ARRAY_VERTEX]:
			g[0].append(onde * v)
		for v: Vector3 in a[Mesh.ARRAY_NORMAL]:
			g[1].append((nb * v).normalized())
		g[2].append_array(a[Mesh.ARRAY_TEX_UV])
		if a[Mesh.ARRAY_TANGENT] != null and m.material_override is ShaderMaterial:
			g[3].append_array(a[Mesh.ARRAY_TANGENT])
		if a[Mesh.ARRAY_INDEX] != null:
			for i: int in a[Mesh.ARRAY_INDEX]:
				g[4].append(de + i)
		else:
			for i in a[Mesh.ARRAY_VERTEX].size():
				g[4].append(de + i)
	var malha := ArrayMesh.new()
	for mat in por:
		var g: Array = por[mat]
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = g[0]
		a[Mesh.ARRAY_NORMAL] = g[1]
		a[Mesh.ARRAY_TEX_UV] = g[2]
		if not g[3].is_empty():
			a[Mesh.ARRAY_TANGENT] = g[3]
		a[Mesh.ARRAY_INDEX] = g[4]
		malha.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		malha.surface_set_material(malha.get_surface_count() - 1, mat)
	for m in saem:
		m.free()
	var r := MeshInstance3D.new()
	r.name = nome
	r.mesh = malha
	r.layers = camada
	mesa.add_child(r)
	print(nome, ": ", malha.get_surface_count(), " materiais")

# --- formas ------------------------------------------------------------------

func _mat(cor: Color, rug := 0.5, metal := 0.0, verniz := 0.0) -> StandardMaterial3D:
	var chave := [cor, rug, metal, verniz]
	if _mats.has(chave):
		return _mats[chave]
	var m := StandardMaterial3D.new()
	m.albedo_color = cor
	m.roughness = rug
	m.metallic = metal
	m.clearcoat_enabled = verniz > 0
	m.clearcoat = verniz
	m.clearcoat_roughness = 0.15
	_mats[chave] = m
	return m

func _tex(nome: String, escala: float, cor := Color.WHITE) -> StandardMaterial3D:
	var m: StandardMaterial3D = Realista._pbr(nome, escala, cor, 1.0, false)
	m.uv1_triplanar = true
	return m

func _por(malha: Mesh, mat: Material, onde: Vector3, pai: Node3D = mesa, rodar := Vector3.ZERO) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = malha
	m.material_override = mat
	m.position = onde
	m.rotation_degrees = rodar
	m.set_meta("solta", true)
	pai.add_child(m)
	return m

func _caixa(tam: Vector3, mat: Material, onde: Vector3, pai: Node3D = mesa, rodar := Vector3.ZERO) -> MeshInstance3D:
	return _por(_bloco(tam, minf(0.006, tam[tam.min_axis_index()] * 0.3)), mat, onde, pai, rodar)

## Caixa com as arestas quebradas, para apanharem luz.
func _bloco(t: Vector3, b: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var h := t / 2
	var faces := func(p: Array):
		var c := Vector3.ZERO
		for v: Vector3 in p:
			c += v
		var nor: Vector3 = (p[1] - p[0]).cross(p[2] - p[0]).normalized()
		if nor.dot(c) < 0:
			p.reverse()
			nor = -nor
		for i in range(1, p.size() - 1):
			for v: Vector3 in [p[0], p[i + 1], p[i]]:
				st.set_normal(nor)
				st.set_uv(Vector2(v.x + v.z, v.y + v.z))
				st.add_vertex(v)
	for e in 3:
		var u := (e + 1) % 3
		var w := (e + 2) % 3
		for s in [-1, 1]:
			var p := []
			for q in [[-1, -1], [1, -1], [1, 1], [-1, 1]]:
				var v := Vector3.ZERO
				v[e] = s * h[e]
				v[u] = q[0] * (h[u] - b)
				v[w] = q[1] * (h[w] - b)
				p.append(v)
			faces.call(p)
			for s2 in [-1, 1]:  # aresta entre a face e a vizinha
				var r := []
				for q in [[0, -1], [0, 1], [1, 1], [1, -1]]:
					var v := Vector3.ZERO
					v[e] = s * (h[e] - b * q[0])
					v[u] = s2 * (h[u] - b * (1 - q[0]))
					v[w] = q[1] * (h[w] - b)
					r.append(v)
				faces.call(r)
	st.generate_tangents()
	return st.commit()

## Peça torneada: perfil em pares raio, altura.
func _torno(perfil: Array, lados := 48) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in perfil.size():
		for j in lados + 1:
			var x := TAU * j / lados
			st.set_uv(Vector2(float(j) / lados, perfil[i][1]))
			st.add_vertex(Vector3(cos(x) * perfil[i][0], perfil[i][1], sin(x) * perfil[i][0]))
	for i in perfil.size() - 1:
		for j in lados:
			var k := i * (lados + 1) + j
			for v in [k, k + lados + 1, k + 1, k + 1, k + lados + 1, k + lados + 2]:
				st.add_index(v)
	st.generate_normals()
	return st.commit()

# --- mesa e cadeiras -----------------------------------------------------------

func _moveis() -> void:
	var nogueira := _tex("madeira", 1.6, Color(0.50, 0.33, 0.22))
	var ouro := _mat(Color(0.86, 0.60, 0.22), 0.32, 0.9)
	_caixa(Vector3(1.44, 0.05, 1.34), nogueira, Vector3(0, TAMPO - 0.025, 0))
	_pano()
	for lado in [-1, 1]:
		var c := Node3D.new()
		c.position = Vector3(lado * 1.10, 0, 0)
		c.rotation_degrees.y = -90 * lado   # a frente da cadeira é +z
		mesa.add_child(c)
		var forro := _tex("linho", 4.0, Color(0.10, 0.20, 0.52) if lado < 0 else Color(0.50, 0.09, 0.15))
		_caixa(Vector3(0.62, 0.05, 0.52), nogueira, Vector3(0, 0.42, 0), c)
		_caixa(Vector3(0.54, 0.05, 0.46), forro, Vector3(0, 0.455, 0.01), c)
		for x in [-1, 1]:
			_caixa(Vector3(0.065, 1.34, 0.065), nogueira, Vector3(x * 0.30, 0.67, -0.27), c)
			_por(_torno([[0, 0.085], [0.018, 0.08], [0.032, 0.055], [0.030, 0.03], [0.016, 0.012], [0.030, 0.006], [0.030, 0]]), ouro, Vector3(x * 0.30, 1.34, -0.27), c)
			_caixa(Vector3(0.06, 0.42, 0.06), nogueira, Vector3(x * 0.28, 0.21, 0.24), c)
		_caixa(Vector3(0.56, 0.70, 0.03), nogueira, Vector3(0, 0.90, -0.275), c)
		_caixa(Vector3(0.48, 0.62, 0.02), forro, Vector3(0, 0.90, -0.252), c)
		_caixa(Vector3(0.66, 0.09, 0.05), nogueira, Vector3(0, 1.27, -0.27), c)
		_caixa(Vector3(0.56, 0.018, 0.056), ouro, Vector3(0, 1.27, -0.27), c)

## Toalha até ao chão, com pregas e barra dourada.
func _pano() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var lx := 0.765
	var lz := 0.715
	var volta := []
	var passos := 360
	for i in passos + 1:   # contorno retangular de cantos redondos
		var x := TAU * i / passos
		var q := Vector2(cos(x), sin(x))
		var k := 1.0 / pow(pow(absf(q.x), 26.0) + pow(absf(q.y), 26.0), 1.0 / 26.0)
		volta.append(Vector2(q.x * k * lx, q.y * k * lz))
	var alturas := [-1.0, 0.0, 0.004, 0.012, 0.03, 0.08, 0.16, 0.26, 0.36, 0.46, 0.56, 0.66, 0.75]
	var andado := 0.0
	for i in passos + 1:
		var p: Vector2 = volta[i]
		if i > 0:
			andado += p.distance_to(volta[i - 1])
		var fora := p.normalized()
		for j in alturas.size():
			var d: float = alturas[j]
			var f := smoothstep(0.02, 0.7, d)
			var prega := (sin(andado * 42.0) + 0.5 * sin(andado * 19.0 + 1.3)) * 0.020 * f + 0.05 * f
			if d < 0:   # o meio do tampo
				st.set_uv(Vector2(0, 0))
				st.add_vertex(Vector3(0, TAMPO + 0.006, 0))
				continue
			var v := p * (0.985 if j == 1 else 1.0) + fora * prega
			st.set_uv(Vector2(andado, d))
			st.add_vertex(Vector3(v.x, TAMPO + 0.006 - d, v.y))
	var na := alturas.size()
	for i in passos:
		for j in na - 1:
			var k := i * na + j
			for v in [k, k + na, k + 1, k + 1, k + na, k + na + 1]:
				st.add_index(v)
	st.generate_normals()
	st.generate_tangents()
	var m := ShaderMaterial.new()
	m.shader = load("res://realista/castelo/toalha.gdshader")
	m.set_shader_parameter("fio", Realista.tex("linho_nor_gl.jpg"))
	_por(st.commit(), m, Vector3.ZERO)

# --- tabuleiro e peças -----------------------------------------------------------

func casa(c: float, l: float) -> Vector3:   # coluna e linha de 0 a 7; a linha 7 é a mais perto de quem vê
	return Vector3((c - 3.5) * CASA, TAMPO + 0.045, (l - 3.5) * CASA)

func _tabuleiro() -> void:
	var moldura := _tex("madeira", 2.4, Color(0.34, 0.19, 0.11))
	var ouro := _mat(Color(0.86, 0.60, 0.22), 0.55, 0.9)
	_caixa(Vector3(CASA * 8 + 0.11, 0.035, CASA * 8 + 0.11), moldura, Vector3(0, TAMPO + 0.022, 0))
	_caixa(Vector3(CASA * 8 + 0.018, 0.037, CASA * 8 + 0.018), ouro, Vector3(0, TAMPO + 0.0225, 0))
	var claro := _tex("lisa", 3.0, Color(1.0, 0.93, 0.78))
	var escuro := _tex("madeira", 3.0, Color(0.30, 0.16, 0.10))
	for i in 8:
		for j in 8:
			_caixa(Vector3(CASA + 0.0004, 0.012, CASA + 0.0004), claro if (i + j) % 2 else escuro, casa(i, j) - Vector3(0, 0.006, 0))
	# os exércitos: marfim à esquerda, bordô à direita
	var marfim := _mat(Color(0.86, 0.77, 0.60), 0.38, 0.0, 0.3)
	var bordo := _mat(Color(0.30, 0.035, 0.06), 0.34, 0.0, 0.5)
	_base(casa(1, 0.0), 0.052, marfim)   # em cima, viriato talhado: ver Castelo.TALHADAS
	_base(casa(0, 1.0), 0.052, marfim)   # em cima, padeira talhado: ver Castelo.TALHADAS
	_torre(0, 0, marfim)
	_torre(7, 0, bordo)
	_base(casa(6, 0.0), 0.052, bordo)   # em cima, caretos talhado: ver Castelo.TALHADAS
	_base(casa(7, 1.0), 0.052, bordo)   # em cima, zepovinho talhado: ver Castelo.TALHADAS
	for c in [[2, 0], [1, 1]]:
		_peao(c[0], c[1], marfim)
	for c in [[5, 0], [6, 1], [7, 2]]:
		_peao(c[0], c[1], bordo)

func _base(onde: Vector3, r: float, mat: Material) -> void:
	_por(_torno([[0, 0.030], [r * 0.90, 0.030], [r * 0.95, 0.027], [r * 0.90, 0.020], [r * 0.90, 0.014], [r, 0.010], [r, 0.0]]), mat, onde)

func _torre(c: float, l: float, mat: Material) -> void:
	var onde := casa(c, l)
	_por(_torno([[0, 0.135], [0.036, 0.135], [0.036, 0.155], [0.047, 0.155], [0.047, 0.128], [0.036, 0.115], [0.033, 0.040], [0.046, 0.026], [0.046, 0.012], [0.054, 0.010], [0.054, 0]]), mat, onde)
	for i in 6:
		var x := TAU * i / 6
		_caixa(Vector3(0.014, 0.022, 0.026), mat, onde + Vector3(cos(x) * 0.041, 0.164, sin(x) * 0.041), mesa, Vector3(0, -rad_to_deg(x), 0))

func _peao(c: float, l: float, mat: Material) -> MeshInstance3D:
	var p := []
	for i in 13:
		var x := PI * 0.86 * i / 12
		p.append([sin(x) * 0.023, 0.088 + cos(x) * 0.023])
	p.append_array([[0.020, 0.064], [0.024, 0.060], [0.013, 0.055], [0.017, 0.030], [0.034, 0.018], [0.034, 0.010], [0.040, 0.008], [0.040, 0]])
	return _por(_torno(p), mat, casa(c, l))

# --- D. Afonso Henriques e D. Teresa -------------------------------------------------

func _esq(f: Node3D) -> Skeleton3D:
	return f.find_children("*", "Skeleton3D", true, false)[0]

func _g(s: Skeleton3D, o: String) -> Transform3D:
	return s.get_bone_global_pose(s.find_bone(o))

func _ponta(s: Skeleton3D, o: String, filho: String, rumo: Vector3) -> void:
	var g := _g(s, o)
	g.basis = Basis(Quaternion((_g(s, filho).origin - g.origin).normalized(), rumo.normalized())) * g.basis
	s.set_bone_global_pose(s.find_bone(o), g)

func _roda(s: Skeleton3D, o: String, eixo: Vector3, graus: float) -> void:
	var g := _g(s, o)
	g.basis = Basis(eixo.normalized(), deg_to_rad(graus)) * g.basis
	s.set_bone_global_pose(s.find_bone(o), g)

## Leva a mão a um sítio; o cotovelo dobra para o lado de polo.
func _braco(s: Skeleton3D, l: String, alvo: Vector3, polo: Vector3) -> void:
	var o := _g(s, "upperarm_" + l).origin
	var l1 := o.distance_to(_g(s, "lowerarm_" + l).origin)
	var l2 := _g(s, "lowerarm_" + l).origin.distance_to(_g(s, "hand_" + l).origin)
	var d := alvo - o
	var c := clampf(d.length(), 0.05, (l1 + l2) * 0.995)
	if d.length() > c + 0.001:
		print("braço curto ", l, " ", d.length() - c)
	var u := d.normalized()
	var x := (l1 * l1 - l2 * l2 + c * c) / (2 * c)
	var v := (polo - u * polo.dot(u)).normalized()
	var cot := o + u * x + v * sqrt(maxf(0, l1 * l1 - x * x))
	_ponta(s, "upperarm_" + l, "lowerarm_" + l, cot - o)
	_ponta(s, "lowerarm_" + l, "hand_" + l, o + u * c - _g(s, "lowerarm_" + l).origin)

## Vira a mão: para onde apontam os dedos e para onde fica o polegar.
func _mao(s: Skeleton3D, l: String, dedos: Vector3, polegar: Vector3) -> void:
	var g := _g(s, "hand_" + l)
	var base := func(f: Vector3, t: Vector3) -> Basis:
		f = f.normalized()
		t = (t - f * t.dot(f)).normalized()
		return Basis(f, t, f.cross(t))
	var de: Basis = base.call(_g(s, "middle_01_" + l).origin - g.origin, _g(s, "index_01_" + l).origin - _g(s, "pinky_01_" + l).origin)
	var para: Basis = base.call(dedos, polegar)
	g.basis = para * de.inverse() * g.basis
	s.set_bone_global_pose(s.find_bone("hand_" + l), g)

## Metade da volta do pulso passa para o antebraço, para a manga não se torcer toda no punho.
func _torce(s: Skeleton3D, l: String) -> void:
	var mao := _g(s, "hand_" + l)
	var ante := _g(s, "lowerarm_" + l)
	var eixo := (mao.origin - ante.origin).normalized()
	var r0 := s.get_bone_global_rest(s.find_bone("lowerarm_" + l)).basis
	var r1 := s.get_bone_global_rest(s.find_bone("hand_" + l)).basis
	var q := ((mao.basis * r1.inverse()) * (ante.basis * r0.inverse()).inverse()).get_rotation_quaternion()
	var ang := wrapf(2.0 * atan2(Vector3(q.x, q.y, q.z).dot(eixo), q.w), -PI, PI)
	_roda(s, "lowerarm_" + l, eixo, rad_to_deg(ang) * 0.55)
	s.set_bone_global_pose(s.find_bone("hand_" + l), mao)

func _rumo_ante(s: Skeleton3D, l: String) -> Vector3:
	return (_g(s, "hand_" + l).origin - _g(s, "lowerarm_" + l).origin).normalized()

func _ponta_dedo(s: Skeleton3D, d: String, l: String) -> Vector3:
	var g := _g(s, "%s_03_%s" % [d, l])
	var i := s.find_bone("%s_03_%s" % [d, l])
	var de := (s.get_bone_global_rest(i).origin - s.get_bone_global_rest(s.get_bone_parent(i)).origin)
	return g.origin + g.basis * s.get_bone_global_rest(i).basis.inverse() * de * 0.85

## Leva a ponta de um dedo a um sítio, junta a junta. Os quatro dedos só dobram; o polegar roda à vontade.
func _toca(s: Skeleton3D, d: String, l: String, alvo: Vector3) -> void:
	var eixo := (_g(s, "index_01_" + l).origin - _g(s, "pinky_01_" + l).origin).normalized()
	for volta in 30:
		for k in [3, 2, 1]:
			var o := "%s_0%d_%s" % [d, k, l]
			var c := _g(s, o).origin
			var de := _ponta_dedo(s, d, l) - c
			var para := alvo - c
			var e := eixo
			if d != "thumb" and k > 1:
				de -= e * de.dot(e)
				para -= e * para.dot(e)
			elif de.cross(para).length() > 1e-7:
				e = de.cross(para).normalized()
			_roda(s, o, e, clampf(rad_to_deg(de.signed_angle_to(para, e)), -7, 7) * [0.6, 0.8, 0.9][k - 1])
	var falta := _ponta_dedo(s, d, l).distance_to(alvo)
	if falta > 0.004:
		print("dedo longe ", d, l, " ", falta)

## Dobra cada dedo com ângulos próprios por falange.
func _curva(s: Skeleton3D, l: String, d: String, graus: Array) -> void:
	for i in 3:
		_roda(s, "%s_0%d_%s" % [d, i + 1, l], _g(s, "index_01_" + l).origin - _g(s, "pinky_01_" + l).origin, graus[i] * (-1.0 if l == "l" else 1.0))

func _sentar(s: Skeleton3D, altura: float, abre: float) -> void:
	var p := _g(s, "pelvis")
	p.origin = Vector3(0, altura, 0)
	s.set_bone_global_pose(s.find_bone("pelvis"), p)
	for l in ["l", "r"]:
		var x := abre if l == "l" else -abre
		_ponta(s, "thigh_" + l, "calf_" + l, Vector3(x, -0.05, 1))
		_ponta(s, "calf_" + l, "foot_" + l, Vector3(0, -1, 0.05))

func _olhar(s: Skeleton3D, para: Vector3, rodar_cabeca: float) -> void:
	for i in 2:
		var o: String = ["neck_01", "head"][i]
		var d := (para - _g(s, "head").origin).normalized()
		var q := Quaternion(Vector3(0, 0, 1), d)
		var g := _g(s, o)
		g.basis = Basis(Quaternion.IDENTITY.slerp(q, 0.42)) * g.basis
		s.set_bone_global_pose(s.find_bone(o), g)
	_roda(s, "head", Vector3(0, 0, 1), rodar_cabeca)

func _gente() -> void:
	var af := _pessoa("afonso", 0, _desarmar, Vector3(-1.06, 0, 0), 90, 1.0)
	var te := _pessoa("teresa", 1, _acertar_teresa, Vector3(1.06, 0, 0), -90, 1.06)
	_peao(0, 0, _mat(Color(0.86, 0.77, 0.60), 0.38, 0.0, 0.3))
	_juntar("peao", 2)
	var peao: MeshInstance3D = mesa.get_node("peao")
	var g := peao.mesh.get_aabb()   # a malha saiu no sítio da casa 0, 0: volta à origem
	var centro := Vector3(g.get_center().x, g.position.y, g.get_center().z)
	var ar := peao.mesh.surface_get_arrays(0)
	_mover(ar, func(v: Vector3) -> Vector3: return v - centro)
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar)
	m.surface_set_material(0, peao.mesh.surface_get_material(0))
	peao.mesh = m
	# os movimentos: a pose é calculada de raiz em cada instante e gravada osso a osso
	var anim := Animation.new()
	anim.length = DURA
	anim.loop_mode = Animation.LOOP_LINEAR
	var faixas := []
	for f: Node3D in [af, te]:
		var s := _esq(f)
		for i in s.get_bone_count():
			faixas.append([s, i, Animation.TYPE_ROTATION_3D, NodePath("%s:%s" % [mesa.get_path_to(s), s.get_bone_name(i)]), []])
		faixas.append([s, s.find_bone("pelvis"), Animation.TYPE_POSITION_3D, NodePath("%s:pelvis" % mesa.get_path_to(s)), []])
	faixas.append([peao, -1, Animation.TYPE_POSITION_3D, NodePath("peao"), []])
	var quantas := 1 if OS.get_cmdline_user_args().has("parado") else int(DURA * POR_SEGUNDO)
	for k in quantas:
		var t := float(k) / POR_SEGUNDO
		_pose_afonso(af, peao, t)
		_pose_teresa(te, t)
		for x in faixas:
			if x[1] < 0:
				x[4].append(x[0].position)
			elif x[2] == Animation.TYPE_ROTATION_3D:
				x[4].append(x[0].get_bone_pose_rotation(x[1]))
			else:
				x[4].append(x[0].get_bone_pose_position(x[1]))
	for x in faixas:
		var q := anim.add_track(x[2])
		anim.track_set_path(q, x[3])
		anim.track_set_interpolation_type(q, Animation.INTERPOLATION_CUBIC)
		var v: Array = x[4]
		if x[2] == Animation.TYPE_ROTATION_3D and v.size() > 1:   # um salto aqui é um dedo ou um cotovelo que virou de repente
			for k in v.size():
				var salto: float = rad_to_deg((v[k - 1] as Quaternion).angle_to(v[k]))
				if salto > 14.0:
					print("salto de ", salto, " graus em ", x[3], " aos ", float(k) / POR_SEGUNDO, " s")
		if v.all(func(y: Variant) -> bool: return y.is_equal_approx(v[0])):
			v = [v[0]]
		for k in v.size():
			if x[2] == Animation.TYPE_ROTATION_3D:
				anim.rotation_track_insert_key(q, float(k) / POR_SEGUNDO, v[k])
			else:
				anim.position_track_insert_key(q, float(k) / POR_SEGUNDO, v[k])
	print("movimentos: ", anim.get_track_count(), " faixas de ", quantas, " poses")
	var ap := AnimationPlayer.new()
	ap.name = "Movimentos"
	var livro := AnimationLibrary.new()
	livro.add_animation("xadrez", anim)
	ap.add_animation_library("", livro)
	mesa.add_child(ap)

## Uma das duas pessoas, com a roupa acertada, as malhas aligeiradas e sem os materiais do jogo, que Gente.vestir() volta a pôr.
func _pessoa(tipo: String, lado: int, acerto: Callable, onde: Vector3, rumo: float, k: float) -> Node3D:
	var f: Node3D = Realista.figura(tipo, lado, true)
	acerto.call(f)
	var s := _esq(f)
	var r := Node3D.new()
	r.name = tipo
	r.position = onde
	r.rotation_degrees.y = rumo
	r.scale = Vector3.ONE * k
	mesa.add_child(r)
	for m: MeshInstance3D in f.find_children("*", "MeshInstance3D", true, false):
		if m.name == "sombra":
			m.free()
			continue
		if m.get_parent() != s:
			m.reparent(s, false)
		for i in m.mesh.get_surface_count():
			m.set_surface_override_material(i, null)
		m.mesh = _aligeirar(m.mesh, String(m.name).begins_with("fios"))
		m.skeleton = NodePath("..")
		m.layers = 2
	s.get_parent().remove_child(s)
	s.owner = null
	s.name = "ossos"
	s.transform = Transform3D.IDENTITY
	r.add_child(s)
	return r

func _aligeirar(velha: Mesh, fios: bool) -> ArrayMesh:
	var nova := ArrayMesh.new()
	var antes := 0
	var depois := 0
	for i in velha.get_surface_count():
		var a := velha.surface_get_arrays(i)
		var mat := StandardMaterial3D.new()   # só para guardar o nome
		mat.resource_name = velha.surface_get_material(i).resource_name
		if a[Mesh.ARRAY_INDEX] == null:
			a[Mesh.ARRAY_INDEX] = PackedInt32Array(range(a[Mesh.ARRAY_VERTEX].size()))
		var ids: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		antes += ids.size() / 3
		if fios:
			ids = _menos_fios(a)
		else:
			var im := ImporterMesh.new()
			im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, mat, "", velha.surface_get_format(i) & Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS)
			im.generate_lods(25.0, 60.0, [])
			a = im.get_surface_arrays(0)
			for q in im.get_surface_lod_count(0):
				if im.get_surface_lod_size(0, q) <= PERDE:
					ids = im.get_surface_lod_indices(0, q)
		a = _so_usados(a, ids)
		depois += ids.size() / 3
		nova.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, velha.surface_get_format(i) & Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS)
		nova.surface_set_material(i, mat)
	print("  triângulos: ", antes, " -> ", depois)
	return nova

## Metade dos fios, mais largos: a esta distância um fio tem menos de um píxel e, com todos, o cabelo cintilava. Cada fio é uma ilha de triângulos.
func _menos_fios(a: Array) -> PackedInt32Array:
	var ids: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var larg: PackedVector2Array = a[Mesh.ARRAY_TEX_UV2]
	for i in larg.size():
		larg[i].x *= 1.8
	a[Mesh.ARRAY_TEX_UV2] = larg
	var pai := PackedInt32Array(range(larg.size()))
	for k in range(0, ids.size(), 3):
		for q in [1, 2]:
			var x := _raiz(pai, ids[k])
			var y := _raiz(pai, ids[k + q])
			pai[maxi(x, y)] = mini(x, y)
	var ordem := {}
	var novo := PackedInt32Array()
	for k in range(0, ids.size(), 3):
		var r := _raiz(pai, ids[k])
		if not ordem.has(r):
			ordem[r] = ordem.size()
		if ordem[r] % 2 == 0:
			novo.append_array([ids[k], ids[k + 1], ids[k + 2]])
	return novo

func _raiz(pai: PackedInt32Array, i: int) -> int:
	while pai[i] != i:
		i = pai[i]
	return i

## Deita fora os vértices que nenhum triângulo usa.
func _so_usados(a: Array, ids: PackedInt32Array) -> Array:
	var total: int = a[Mesh.ARRAY_VERTEX].size()
	var novo := PackedInt32Array()
	novo.resize(total)
	novo.fill(-1)
	var ordem := PackedInt32Array()
	var ind := ids.duplicate()
	for i in ids.size():
		if novo[ids[i]] < 0:
			novo[ids[i]] = ordem.size()
			ordem.append(ids[i])
		ind[i] = novo[ids[i]]
	var b := []
	b.resize(Mesh.ARRAY_MAX)
	for c in Mesh.ARRAY_MAX:
		if a[c] == null or c == Mesh.ARRAY_INDEX:
			continue
		var passo: int = a[c].size() / total
		var x = a[c].duplicate()
		x.resize(ordem.size() * passo)
		for i in ordem.size():
			for q in passo:
				x[i * passo + q] = a[c][ordem[i] * passo + q]
		b[c] = x
	b[Mesh.ARRAY_INDEX] = ind
	return b

## De 0 a 1 entre dois instantes, com entrada e saída suaves. Dá a volta ao fim do ciclo.
func _entre(t: float, de: float, ate: float, rampa := 0.9) -> float:
	return smoothstep(de, de + rampa, t) * (1.0 - smoothstep(ate - rampa, ate, t))

func _onda(t: float, vezes: int, atraso := 0.0) -> float:
	return sin(TAU * (t / DURA * vezes + atraso))

## O ciclo: ele queixa-se, de mão aberta; hesita na jogada; ela ralha-lhe, de dedo no ar, e bate com o punho na mesa; olham os dois para o tabuleiro.
func _pose_afonso(af: Node3D, peao: Node3D, t: float) -> void:
	var fala := _entre(t, 0.6, 5.4)
	var joga := _entre(t, 5.6, 10.0, 1.2)
	var ouve := _entre(t, 10.2, 15.0)
	var fim := _entre(t, 15.0, 17.8)
	var ar := _onda(t, 5)
	var s := _esq(af)
	s.reset_bone_poses()
	_sentar(s, 0.55, 0.22)
	_roda(s, "spine_01", Vector3(1, 0, 0), 12 + 1.5 * joga - 3.0 * ouve + 1.2 * fala * sin(t * 2.6))
	_roda(s, "spine_03", Vector3(1, 0, 0), 9 - 0.9 * ar)
	_roda(s, "spine_02", Vector3(0, 1, 0), 2.0 * fala * sin(t * 1.7) + 1.5 * joga)
	var t_ := func(v: Vector3) -> Vector3: return af.transform.affine_inverse() * v
	# a mão direita pega num peão pelo pescoço, entre o polegar e dois dedos
	var baixa := joga * (0.60 + 0.40 * sin((t - 5.6) * 2.9 - 1.2))   # quase o pousa, duas vezes
	peao.position = Vector3(-0.435, 0.935, 0.20) + Vector3(-0.005 * joga, -0.088 * baixa, 0.03 * joga) + Vector3(0, 0.005 * ar + 0.012 * fala * sin(t * 3.1), 0)
	var pega := peao.position + Vector3(0, 0.086, 0)
	_braco(s, "r", t_.call(pega + Vector3(-0.084, 0.100, 0.012)), Vector3(-0.8, -1.0, 0.1))
	_mao(s, "r", af.basis.inverse() * Vector3(0.90, -0.42, -0.04), af.basis.inverse() * Vector3(-0.10, -0.15, -0.97))
	_torce(s, "r")
	var ao := func(x: float, y: float, z: float) -> Vector3: return t_.call(pega + Vector3(x, y, z))
	_toca(s, "index", "r", ao.call(0.028, 0.004, -0.010))
	_toca(s, "middle", "r", ao.call(0.025, -0.004, 0.016))
	_toca(s, "thumb", "r", ao.call(-0.026, 0.000, -0.014))
	_curva(s, "r", "ring", [58, 66, 36])
	_curva(s, "r", "pinky", [62, 68, 38])
	# a esquerda, aberta: "ó minha mãe!"
	var bate := fala * (0.5 - 0.5 * cos(t * 4.2))
	_braco(s, "l", t_.call(Vector3(-0.64, 1.045 + 0.055 * bate - 0.045 * joga - 0.02 * ouve + 0.004 * ar, -0.22 + 0.02 * bate)), Vector3(0.9, -1, -0.2))
	_mao(s, "l", _rumo_ante(s, "l") + Vector3(0, 0.12 + 0.18 * bate - 0.15 * joga, 0), Vector3(1, 0.25, 0.1))
	_torce(s, "l")
	var solta := 1.0 + 0.9 * joga + 0.5 * ouve - 0.35 * bate
	_curva(s, "l", "index", [4 * solta, 8 * solta, 5 * solta])
	_curva(s, "l", "middle", [9 * solta, 11 * solta, 7 * solta])
	_curva(s, "l", "ring", [14 * solta, 15 * solta, 9 * solta])
	_curva(s, "l", "pinky", [12 * solta, 17 * solta, 10 * solta])
	var mira := Vector3(0.95, 1.28, 0.12).lerp(Vector3(0.10, 0.80, 0.16), maxf(joga, fim) * 0.75)
	_olhar(s, t_.call(mira), 4 + 3.0 * fala * sin(t * 2.1) + 5.0 * ouve)

func _pose_teresa(te: Node3D, t: float) -> void:
	var ouve := _entre(t, 0.8, 5.4)
	var joga := _entre(t, 5.8, 9.6, 1.2)
	var ralha := _entre(t, 9.8, 14.9)
	var fim := _entre(t, 15.0, 17.8)
	var ar := _onda(t, 6, 0.3)
	var murro := 0.0
	for q: float in [13.2, 13.75]:
		murro += smoothstep(q - 0.34, q - 0.12, t) * (1.0 - smoothstep(q - 0.07, q, t))
	var e := _esq(te)
	e.reset_bone_poses()
	_sentar(e, 0.55, 0.15)
	_roda(e, "spine_01", Vector3(1, 0, 0), 7 + 5.0 * ralha - 1.5 * ouve + 1.0 * joga)
	_roda(e, "spine_03", Vector3(1, 0, 0), 5 - 0.9 * ar)
	_roda(e, "spine_02", Vector3(0, 1, 0), 2.0 * ralha * sin(t * 1.9))
	var u := func(v: Vector3) -> Vector3: return te.transform.affine_inverse() * v
	# a esquerda aponta ao filho: indicador esticado, os outros fechados e o polegar por cima
	var abana := ralha * sin(t * 7.0)
	_braco(e, "l", u.call(Vector3(0.54 - 0.03 * ralha, 1.165 + 0.035 * ralha * (0.5 + 0.5 * sin(t * 7.0)) - 0.045 * ouve - 0.07 * joga - 0.03 * fim + 0.004 * ar, 0.18 + 0.02 * abana)), Vector3(0.7, -1, 0.0))
	_mao(e, "l", _rumo_ante(e, "l") + Vector3(0, 0.05 + 0.16 * ralha * sin(t * 7.0 - 0.7) - 0.12 * joga, 0), Vector3(-0.6, 1, 0))
	_torce(e, "l")
	_curva(e, "l", "index", [2 + 14 * joga + 6 * ouve, 3 + 16 * joga + 8 * ouve, 2 + 8 * joga + 4 * ouve])
	_punho(e, "l", ["middle", "ring", "pinky"])
	# a direita, de punho fechado em cima da mesa
	_braco(e, "r", u.call(Vector3(0.745, TAMPO + 0.046 + 0.075 * murro, -0.28)), Vector3(-1, -0.3, -0.5))
	_mao(e, "r", te.basis.inverse() * Vector3(-1, -0.05 + 0.25 * murro, 0.12), te.basis.inverse() * Vector3(0.1, 0.35, 1))
	_torce(e, "r")
	_punho(e, "r", ["index", "middle", "ring", "pinky"])
	var nao := ouve * 0.16 * sin(t * 3.4) + ralha * 0.07 * sin(t * 4.1)   # abana a cabeça que não
	var mira := Vector3(-0.95, 1.36, 0.12 + nao * 1.9).lerp(Vector3(-0.05, 0.80, 0.16), maxf(joga * 0.7, fim * 0.6))
	_olhar(e, u.call(mira), -4 + 2.5 * ralha * sin(t * 2.3))

func _punho(s: Skeleton3D, l: String, quais: Array) -> void:
	for d in quais:
		_curva(s, l, d, [72, 88, 52] if d != "index" else [66, 82, 44])
	var a2 := _g(s, "middle_02_" + l).origin
	var a3 := _g(s, "middle_03_" + l).origin
	var fora := (a2 - _g(s, "middle_01_" + l).origin).normalized()
	_toca(s, "thumb", l, a2.lerp(a3, 0.45) + fora * 0.014)

# --- acertos na roupa, para quem está sentado ------------------------------------

## Alisa os vértices para que peso() dá mais do que zero e refaz-lhes as normais.
func _alisar(arr: Array, peso: Callable, voltas: int) -> void:
	var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var ids: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
	var no := {}
	var de := PackedInt32Array()
	de.resize(vs.size())
	var pos := []
	var ps := []
	for i in vs.size():
		var k := vs[i].snapped(Vector3.ONE * 0.00002)
		if not no.has(k):
			no[k] = pos.size()
			pos.append(vs[i])
			ps.append(peso.call(vs[i]))
		de[i] = no[k]
	var viz := {}
	var tri := []
	for j in range(0, ids.size(), 3):
		var q := [de[ids[j]], de[ids[j + 1]], de[ids[j + 2]]]
		if ps[q[0]] + ps[q[1]] + ps[q[2]] <= 0:
			continue
		tri.append(q)
		for x in 3:
			if not viz.has(q[x]):
				viz[q[x]] = {}
			viz[q[x]][q[(x + 1) % 3]] = 1
			viz[q[x]][q[(x + 2) % 3]] = 1
	for volta in voltas:
		var novo := {}
		for v in viz:
			if ps[v] > 0:
				var m := Vector3.ZERO
				for w in viz[v]:
					m += pos[w]
				novo[v] = (pos[v] as Vector3).lerp(m / viz[v].size(), 0.6 * ps[v])
		for v in novo:
			pos[v] = novo[v]
	var nn := {}
	for q in tri:
		var c: Vector3 = (pos[q[2]] - pos[q[0]]).cross(pos[q[1]] - pos[q[0]])
		for x in q:
			nn[x] = nn.get(x, Vector3.ZERO) + c
	var ns: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
	for i in vs.size():
		if ps[de[i]] > 0:
			vs[i] = pos[de[i]]
			ns[i] = ns[i].lerp((nn[de[i]] as Vector3).normalized(), minf(1.0, ps[de[i]] * 3.0)).normalized()
	arr[Mesh.ARRAY_VERTEX] = vs
	arr[Mesh.ARRAY_NORMAL] = ns

func _mover(arr: Array, f: Callable) -> void:
	var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	for i in vs.size():
		vs[i] = f.call(vs[i])
	arr[Mesh.ARRAY_VERTEX] = vs

func _engordar(arr: Array, quanto: float) -> void:
	var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var ns: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
	for i in vs.size():
		vs[i] += ns[i] * quanto
	arr[Mesh.ARRAY_VERTEX] = vs

## Textura projetada pelos três eixos, triângulo a triângulo. Com vértices partilhados, as faces da costura saíam esticadas e sem malha.
func _cubo(arr: Array, k: float) -> Array:
	var ids: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
	var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var n := ids.size()
	var novo := []
	novo.resize(Mesh.ARRAY_MAX)
	for c in Mesh.ARRAY_MAX:
		if arr[c] == null or c in [Mesh.ARRAY_INDEX, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TANGENT]:
			continue
		var passo: int = arr[c].size() / vs.size()
		var x = arr[c].duplicate()
		x.resize(n * passo)
		for i in n:
			for q in passo:
				x[i * passo + q] = arr[c][ids[i] * passo + q]
		novo[c] = x
	var uv := PackedVector2Array()
	var tg := PackedFloat32Array()
	for j in range(0, n, 3):
		var a0 := vs[ids[j]]
		var nor := (vs[ids[j + 2]] - a0).cross(vs[ids[j + 1]] - a0).normalized()
		var e := nor.abs().max_axis_index()
		var u := Vector3(0, 0, 1) if e == 0 else Vector3(1, 0, 0)
		var w := Vector3(0, 0, 1) if e == 1 else Vector3(0, 1, 0)
		var s := signf(nor.cross(u).dot(w))
		for q in 3:
			var v := vs[ids[j + q]]
			uv.append(Vector2(v.dot(u), -v.dot(w)) * k)
			tg.append_array([u.x, u.y, u.z, s])
	novo[Mesh.ARRAY_TEX_UV] = uv
	novo[Mesh.ARRAY_TANGENT] = tg
	return novo

## O manto acaba no assento em vez de o atravessar.
func _manto(arr: Array, assento: float) -> void:
	_mover(arr, func(v: Vector3) -> Vector3:
		if v.y < assento:
			var f := assento - v.y
			v.y = assento - 0.07 * (1.0 - exp(-f * 5.0)) - 0.35 * maxf(0.0, -v.z) * smoothstep(0.0, 0.06, f)
		return v)

func _acertar_teresa(f: Node3D) -> void:
	var s := _esq(f)
	for m: MeshInstance3D in f.find_children("*", "MeshInstance3D", true, false):
		if m.name == "sombra":
			continue
		var nova := ArrayMesh.new()
		for i in m.mesh.get_surface_count():
			var nome: String = m.mesh.surface_get_material(i).resource_name.get_slice(".", 0)
			var arr: Array = m.mesh.surface_get_arrays(i)
			match nome:
				"obra-0-84-0-linho-6": _manto(arr, 0.775)
				"obra-0-88-0-linho-14":   # véu, por cima das orelhas
					_alisar(arr, func(v: Vector3) -> float: return smoothstep(0.085, 0.05, Vector3(absf(v.x), v.y, v.z).distance_to(Vector3(0.09, 1.48, 0.04))), 30)
					_engordar(arr, 0.003)
				"obra-0-90-0-linho-12", "pele", "fio":   # as orelhas furavam o véu
					_mover(arr, func(v: Vector3) -> Vector3:
						var k := smoothstep(0.07, 0.04, Vector3(absf(v.x), v.y, v.z).distance_to(Vector3(0.085, 1.48, 0.04)))
						v.x = lerpf(v.x, signf(v.x) * minf(absf(v.x), 0.071 if nome.begins_with("obra") else 0.057), k)
						return v)
				"obra-0-74-0-linho-8":   # corpete
					_mover(arr, func(v: Vector3) -> Vector3:
						var k := smoothstep(0.98, 1.05, v.y) * smoothstep(1.28, 1.22, v.y) * smoothstep(0.19, 0.15, absf(v.x))
						if v.z > 0.07:
							v.z = lerpf(v.z, 0.07 + (v.z - 0.07) * 0.6, k)
						return v)
					var cs: PackedColorArray = arr[Mesh.ARRAY_COLOR]   # a sombra própria foi feita de braços caídos
					for c in cs.size():
						cs[c].a = maxf(cs[c].a, 0.8)
					arr[Mesh.ARRAY_COLOR] = cs
					_alisar(arr, func(v: Vector3) -> float: return smoothstep(0.98, 1.05, v.y) * smoothstep(1.28, 1.22, v.y) * smoothstep(0.01, 0.06, v.z) * smoothstep(0.19, 0.15, absf(v.x)), 90)
				"obra-0-36-88":   # punhos: tapam o fim da manga
					_mover(arr, func(v: Vector3) -> Vector3:
						var l := "l" if v.x > 0 else "r"
						var h := s.get_bone_global_rest(s.find_bone("hand_" + l)).origin
						var d := (h - s.get_bone_global_rest(s.find_bone("lowerarm_" + l)).origin).normalized()
						var eixo := h + d * (v - h).dot(d)
						return eixo + (v - eixo) * 0.95 + d * 0.026)
				"obra-0-40-80":   # cinto
					_mover(arr, func(v: Vector3) -> Vector3:
						if v.y < 1.0 and v.y > 0.7 and absf(v.x) < 0.25:
							v.y += 0.035 + 0.06 * smoothstep(-0.05, 0.12, v.z)
						return v)
			nova.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, m.mesh.surface_get_format(i) & Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS)
			nova.surface_set_material(i, m.mesh.surface_get_material(i))
		var mats := []
		for i in m.mesh.get_surface_count():
			mats.append(m.get_surface_override_material(i))
		m.mesh = nova
		for i in mats.size():
			m.set_surface_override_material(i, mats[i])

## Tira a espada da mão e o escudo do braço.
func _desarmar(f: Node3D) -> void:
	var s := _esq(f)
	var ante := s.find_bone("lowerarm_l")
	var direita := s.find_bone("hand_r")
	for m: MeshInstance3D in f.find_children("corpo*", "MeshInstance3D", true, false):
		var nova := ArrayMesh.new()
		var mats := []
		for i in m.mesh.get_surface_count():
			var nome: String = m.mesh.surface_get_material(i).resource_name.get_slice(".", 0)
			var mat := m.get_surface_override_material(i)
			if nome in ["obra-0-16-96-lisa-1", "obra-0-60-0-couro-2"]:
				continue
			var arr: Array = m.mesh.surface_get_arrays(i)
			if nome == "obra-afo_malha-42-72":
				var ns: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]   # encolhe por baixo da sobreveste, para não a furar
				var vm: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
				for v in vm.size():
					vm[v] -= ns[v] * 0.016 * smoothstep(0.20, 0.165, absf(vm[v].x)) * smoothstep(1.10, 1.2, vm[v].y) * smoothstep(1.49, 1.45, vm[v].y)
				arr[Mesh.ARRAY_VERTEX] = vm
				arr = _cubo(arr, 9.0)
			if nome == "obra-0-86-0-linho-6":
				_manto(arr, 0.865)
			if nome == "obra-afo_sobreveste-90-0-linho-22":
				_engordar(arr, 0.011)
			if nome in ["obra-0-50-0-couro-5", "obra-0-30-92"]:   # cinto e fivela
				_mover(arr, func(v: Vector3) -> Vector3:
					if v.y > 0.94 and v.y < 1.07 and absf(v.x) < 0.25:
						v.y = 0.99 + (v.y - 1.0) * 1.45 + 0.02 + 0.045 * smoothstep(-0.08, 0.12, v.z)
					return v)
			if nome in ["obra-0-90-0-linho-8", "obra-0-85-0-linho-8"]:
				_pesar_saia(s, m.skin, arr)
			if nome in ["obra-0-28-94", "obra-0-34-90", "obra-0-30-92", "obra-afo_escudo-58-0"]:
				var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
				var os: PackedInt32Array = arr[Mesh.ARRAY_BONES]
				var ps: PackedFloat32Array = arr[Mesh.ARRAY_WEIGHTS]
				var k := os.size() / vs.size()
				var fica := PackedInt32Array()
				var ids: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
				for j in range(0, ids.size(), 3):
					var v := ids[j]
					var dono := -1
					for q in k:
						if ps[v * k + q] > 0.5:
							dono = m.skin.get_bind_bone(os[v * k + q]) if m.skin.get_bind_name(os[v * k + q]) == &"" else s.find_bone(m.skin.get_bind_name(os[v * k + q]))
					if dono != direita and dono != ante:
						fica.append_array([ids[j], ids[j + 1], ids[j + 2]])
				arr[Mesh.ARRAY_INDEX] = fica
				if fica.is_empty():
					continue
			nova.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, m.mesh.surface_get_format(i) & Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS)
			nova.surface_set_material(nova.get_surface_count() - 1, m.mesh.surface_get_material(i))
			mats.append(mat)
		m.mesh = nova
		for i in mats.size():
			m.set_surface_override_material(i, mats[i])

## Sentado, a saia da sobreveste tem de seguir as coxas.
func _pesar_saia(s: Skeleton3D, pele: Skin, arr: Array) -> void:
	var liga := {}
	for i in pele.get_bind_count():
		liga[String(pele.get_bind_name(i)) if pele.get_bind_name(i) != &"" else s.get_bone_name(pele.get_bind_bone(i))] = i
	var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var os: PackedInt32Array = arr[Mesh.ARRAY_BONES]
	var ps: PackedFloat32Array = arr[Mesh.ARRAY_WEIGHTS]
	var k := os.size() / vs.size()
	for v in vs.size():
		var p := vs[v]
		if p.y > 0.99:
			continue
		var c := smoothstep(0.93, 0.78, p.y) * smoothstep(-0.16, -0.02, p.z)
		var e := smoothstep(-0.07, 0.07, p.x)
		for q in k:
			os[v * k + q] = liga.pelvis
			ps[v * k + q] = 0.0
		ps[v * k] = 1.0 - c
		os[v * k + 1] = liga.thigh_l
		ps[v * k + 1] = c * e
		os[v * k + 2] = liga.thigh_r
		ps[v * k + 2] = c * (1.0 - e)
	arr[Mesh.ARRAY_BONES] = os
	arr[Mesh.ARRAY_WEIGHTS] = ps

# --- sala à luz das velas -------------------------------------------------------------

func _sala() -> void:
	var pedra := _tex("pedra", 0.55, Color(0.80, 0.74, 0.66))
	pedra.uv1_world_triplanar = true
	var lajes := _tex("lajes", 0.6, Color(0.62, 0.56, 0.50))
	lajes.uv1_world_triplanar = true
	var nog := _tex("madeira", 1.0, Color(0.36, 0.23, 0.15))
	_caixa(Vector3(9, 0.1, 8), lajes, Vector3(0, -0.05, -0.4))
	var zf := -2.75
	# parede do fundo, com três janelas de arco
	var vaos := [-2.0, 0.0, 2.0]
	for x in [-3.45, -1.0, 1.0, 3.45]:
		_caixa(Vector3(1.10 if absf(x) < 2 else 2.0, 4.4, 0.5), pedra, Vector3(x, 2.2, zf))
	for x: float in vaos:
		_caixa(Vector3(1.0, 0.95, 0.5), pedra, Vector3(x, 0.475, zf))
		_caixa(Vector3(1.0, 1.4, 0.5), pedra, Vector3(x, 3.75, zf))
		for i in 13:   # aduelas do arco
			var g := PI * i / 12
			_caixa(Vector3(0.20, 0.155, 0.56), pedra, Vector3(x + cos(g) * 0.56, 2.42 + sin(g) * 0.56, zf + 0.02), mesa, Vector3(0, 0, rad_to_deg(g)))
			if i < 12:
				var g2 := PI * (i + 0.5) / 12
				_caixa(Vector3(0.14, 0.6 - 0.45 * sin(g2), 0.48), pedra, Vector3(x + cos(g2) * 0.53, 3.10 - 0.1 * sin(g2) - 0.0, zf), mesa)
		_por(_torno([[0.05, 1.42], [0.075, 1.38], [0.05, 1.30], [0.045, 0.14], [0.08, 0.05], [0.08, 0]]), pedra, Vector3(x, 0.95, zf))
	# céu, lua e mar lá fora
	var ceu := QuadMesh.new()
	ceu.size = Vector2(16, 7)
	var mc := ShaderMaterial.new()
	mc.shader = load("res://realista/castelo/noite.gdshader")
	_por(ceu, mc, Vector3(0, 1.5, zf - 4.0))
	# traves, estandartes e tocheiros
	for x in [-2.9, -1.0, 1.0, 2.9]:
		_caixa(Vector3(0.22, 0.26, 7), nog, Vector3(x, 3.75, 0))
	for l in [-1, 1]:
		_vela(Vector3(l * 0.34, TAMPO + 0.040, -0.625), 0.34)
		_vela(Vector3(l * 1.72, 0.0, -1.55), 1.55)

func _vela(onde: Vector3, alto: float) -> void:
	var ouro := _mat(Color(0.80, 0.55, 0.22), 0.35, 0.9)
	var r := 0.055 if alto < 1 else 0.15
	_por(_torno([[0, alto], [0.045, alto], [0.048, alto - 0.012], [0.014, alto - 0.03], [0.012, alto * 0.6], [0.026, alto * 0.55], [0.012, alto * 0.5], [0.014, 0.05], [r, 0.018], [r, 0]]), ouro, onde)
	_por(_torno([[0, 0.13], [0.016, 0.128], [0.019, 0.12], [0.018, 0.0]]), _mat(Color(0.93, 0.87, 0.72), 0.6), onde + Vector3(0, alto, 0))
