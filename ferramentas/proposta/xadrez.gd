extends SceneTree
## Proposta para a página inicial: D. Afonso Henriques e D. Teresa a jogar xadrez, com os botões do menu em cima das peças.
## Só serve para fazer imagens; não entra no jogo.
## godot --resolution 1280x720 --path . -s res://ferramentas/proposta/xadrez.gd -- <ficheiro.png> [dia|noite|cima] [sem]
## Medidas em metros, com a origem no chão, a meio da mesa. A mesa toda é depois ampliada como as figuras do jogo.

const S := Realista.TAMANHO
const SITIO := Vector3(21.6, 0.0, 8.4)
const TAMPO := 0.76
const CASA := 0.15
var a := OS.get_cmdline_user_args()
var modo := "dia"
var n := 0
var mesa := Node3D.new()
var cam: Camera3D
var cenario: Cenario
var marcas := {}   # nome do botão -> ponto por baixo da peça, na mesa
var tela: Control

func _initialize() -> void:
	modo = a[1] if a.size() > 1 else "dia"
	Preparacao.imediata = true
	mesa.scale = Vector3.ONE * S
	root.add_child(mesa)
	if modo == "noite":
		_sala()
		for m in mesa.get_children():
			m.set_meta("sala", true)
	else:
		mesa.position = SITIO
		cenario = Cenario.new()
		root.add_child(cenario)
		cam = null
	_moveis()
	_tabuleiro()

# --- formas ------------------------------------------------------------------

func _mat(cor: Color, rug := 0.5, metal := 0.0, verniz := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = cor
	m.roughness = rug
	m.metallic = metal
	m.clearcoat_enabled = verniz > 0
	m.clearcoat = verniz
	m.clearcoat_roughness = 0.15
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
	var sh := Shader.new()
	sh.code = """shader_type spatial; render_mode cull_disabled;
uniform sampler2D fio : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
void fragment(){ vec3 c = vec3(0.020,0.075,0.27); float d = UV.y;
	float m = abs(fract(UV.x*16.0)-0.5)*2.0; float y = (d-0.20)/0.022;
	float o = step(0.165,d)*step(d,0.170)+step(0.230,d)*step(d,0.235)+step(abs(y)+abs(m-0.5)*1.6,0.72)*step(0.16,abs(y)+abs(m-0.5)*1.6);
	o = clamp(o,0.0,1.0); if(d<0.003) o=0.0; ALBEDO = mix(c, vec3(0.72,0.47,0.15), o); ROUGHNESS = mix(0.9,0.5,o); METALLIC = o*0.5;
	NORMAL_MAP = texture(fio, UV*7.0).xyz; NORMAL_MAP_DEPTH = 0.5; RIM = 0.25; RIM_TINT = 0.8; }"""
	var m := ShaderMaterial.new()
	m.shader = sh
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
	# os botões: figuras do jogo, pintadas, do lado do D. Afonso
	_botao("Jogar", "galo", 3.5, 2.6, 0.285, 52)
	_botao("Campanha", "caravela", 1.12, 3.3, 0.180, 40)
	_botao("Baralho", "padeira", 5.88, 3.3, 0.175, -10)
	_botao("Aprender", "mister", 0.25, 7.0, 0.105, 12)
	_botao("Opções", "eletrico", 3.5, 7.0, 0.078, 62)
	_botao("Sair", "sebastiao", 6.75, 7.0, 0.105, -12)
	# os exércitos: marfim à esquerda, bordô à direita
	var marfim := _mat(Color(0.86, 0.77, 0.60), 0.38, 0.0, 0.3)
	var bordo := _mat(Color(0.30, 0.035, 0.06), 0.34, 0.0, 0.5)
	_talhada("viriato", 1, 0.0, 0.118, 50, marfim)
	_talhada("padeira", 0, 1.0, 0.115, 60, marfim)
	_torre(0, 0, marfim)
	_torre(7, 0, bordo)
	_talhada("caretos", 6, 0.0, 0.128, -50, bordo)
	_talhada("zepovinho", 7, 1.0, 0.115, -60, bordo)
	for c in [[2, 0], [1, 1]]:
		_peao(c[0], c[1], marfim)
	for c in [[5, 0], [6, 1], [7, 2]]:
		_peao(c[0], c[1], bordo)

func _base(onde: Vector3, r: float, mat: Material) -> void:
	_por(_torno([[0, 0.030], [r * 0.90, 0.030], [r * 0.95, 0.027], [r * 0.90, 0.020], [r * 0.90, 0.014], [r, 0.010], [r, 0.0]]), mat, onde)

func _botao(nome: String, tipo: String, c: float, l: float, k: float, rumo: float) -> void:
	var onde := casa(c, l)
	marcas[nome] = onde
	var r: float = {"Jogar": 0.088, "Campanha": 0.078, "Baralho": 0.072, "Opções": 0.070}.get(nome, 0.060)
	_base(onde, r, _mat(Color(0.90, 0.63, 0.22), 0.42, 0.95))
	var f := _mini(tipo, 0, onde + Vector3(0, 0.030, 0), k, rumo)
	var b: Node3D = f.get_node_or_null("Bola")
	if b != null:
		b.position = Vector3(0.24, 0.112, 0.22)

func _mini(tipo: String, lado: int, onde: Vector3, k: float, rumo: float) -> Node3D:
	var f: Node3D = Realista.figura(tipo, lado)
	f.scale = Vector3.ONE * k
	f.position = onde
	f.rotation_degrees.y = rumo
	mesa.add_child(f)
	for m: MeshInstance3D in f.find_children("*", "MeshInstance3D", true, false):
		m.lod_bias = 20.0
	var ap: AnimationPlayer = f.get_meta("anim")
	ap.play("parado")
	ap.seek(0.3, true)
	return f

## Uma figura do jogo como se fosse talhada numa só matéria.
func _talhada(tipo: String, c: float, l: float, k: float, rumo: float, mat: Material) -> void:
	var onde := casa(c, l)
	_base(onde, 0.052, mat)
	var f := _mini(tipo, 0, onde + Vector3(0, 0.030, 0), k, rumo)
	for m: MeshInstance3D in f.find_children("*", "MeshInstance3D", true, false):
		if m.name == "sombra":
			continue
		if String(m.name).begins_with("fios"):
			m.hide()
		for i in m.mesh.get_surface_count():
			m.set_surface_override_material(i, mat)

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

## Dobra os dedos à volta do eixo da mão. graus por falange.
func _dedos(s: Skeleton3D, l: String, quais: Array, graus: float) -> void:
	for d in quais:
		for i in [1, 2, 3]:
			var eixo := _g(s, "index_01_" + l).origin - _g(s, "pinky_01_" + l).origin
			_roda(s, "%s_0%d_%s" % [d, i, l], eixo, graus * (-1.0 if l == "l" else 1.0))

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
	var af: Node3D = Realista.figura("afonso", 0, true)
	_desarmar(af)
	af.scale = Vector3.ONE
	mesa.add_child(af)
	af.position = Vector3(-1.06, 0, 0)
	af.rotation_degrees.y = 90
	var s := _esq(af)
	s.reset_bone_poses()
	_sentar(s, 0.55, 0.22)
	_roda(s, "spine_01", Vector3(1, 0, 0), 12)
	_roda(s, "spine_03", Vector3(1, 0, 0), 9)
	var t := func(v: Vector3) -> Vector3: return af.transform.affine_inverse() * v
	# a mão direita pega num peão pelo pescoço, entre o polegar e dois dedos
	var peao := _peao(0, 0, _mat(Color(0.86, 0.77, 0.60), 0.38, 0.0, 0.3))
	peao.position = Vector3(-0.435, 0.935, 0.20)
	var pega := peao.position + Vector3(0, 0.086, 0)
	_braco(s, "r", t.call(pega + Vector3(-0.084, 0.100, 0.012)), Vector3(-0.8, -1.0, 0.1))
	_mao(s, "r", af.basis.inverse() * Vector3(0.90, -0.42, -0.04), af.basis.inverse() * Vector3(-0.10, -0.15, -0.97))
	_torce(s, "r")
	var ao := func(x: float, y: float, z: float) -> Vector3: return t.call(pega + Vector3(x, y, z))
	_toca(s, "index", "r", ao.call(0.028, 0.004, -0.010))
	_toca(s, "middle", "r", ao.call(0.025, -0.004, 0.016))
	_toca(s, "thumb", "r", ao.call(-0.026, 0.000, -0.014))
	_curva(s, "r", "ring", [58, 66, 36])
	_curva(s, "r", "pinky", [62, 68, 38])
	# a esquerda, aberta: "ó minha mãe!"
	_braco(s, "l", t.call(Vector3(-0.62, 1.05, -0.22)), Vector3(0.9, -1, -0.2))
	_mao(s, "l", _rumo_ante(s, "l") + Vector3(0, 0.12, 0), Vector3(1, 0.25, 0.1))
	_torce(s, "l")
	_curva(s, "l", "index", [4, 8, 5])
	_curva(s, "l", "middle", [9, 11, 7])
	_curva(s, "l", "ring", [14, 15, 9])
	_curva(s, "l", "pinky", [12, 17, 10])
	_olhar(s, t.call(Vector3(0.95, 1.28, 0.12)), 4)

	var te: Node3D = Realista.figura("teresa", 1, true)
	_acertar_teresa(te)
	te.scale = Vector3.ONE * 1.06
	mesa.add_child(te)
	te.position = Vector3(1.06, 0, 0)
	te.rotation_degrees.y = -90
	var e := _esq(te)
	e.reset_bone_poses()
	_sentar(e, 0.55, 0.15)
	_roda(e, "spine_01", Vector3(1, 0, 0), 7)
	_roda(e, "spine_03", Vector3(1, 0, 0), 5)
	var u := func(v: Vector3) -> Vector3: return te.transform.affine_inverse() * v
	# a esquerda aponta ao filho: indicador esticado, os outros fechados e o polegar por cima
	_braco(e, "l", u.call(Vector3(0.52, 1.17, 0.18)), Vector3(0.7, -1, 0.0))
	_mao(e, "l", _rumo_ante(e, "l") + Vector3(0, 0.05, 0), Vector3(-0.6, 1, 0))
	_torce(e, "l")
	_curva(e, "l", "index", [2, 3, 2])
	_punho(e, "l", ["middle", "ring", "pinky"])
	# a direita, de punho fechado em cima da mesa
	_braco(e, "r", u.call(Vector3(0.745, TAMPO + 0.046, -0.28)), Vector3(-1, -0.3, -0.5))
	_mao(e, "r", te.basis.inverse() * Vector3(-1, -0.05, 0.12), te.basis.inverse() * Vector3(0.1, 0.35, 1))
	_torce(e, "r")
	_punho(e, "r", ["index", "middle", "ring", "pinky"])
	_olhar(e, u.call(Vector3(-0.95, 1.36, 0.12)), -4)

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

## Tira a espada da mão e o escudo do braço, e encosta o escudo à cadeira.
func _desarmar(f: Node3D) -> void:
	var s := _esq(f)
	var mao := s.get_bone_global_rest(s.find_bone("hand_r")).origin
	var palma := s.get_bone_global_rest(s.find_bone("middle_01_r")).origin
	var ante := s.find_bone("lowerarm_l")
	var direita := s.find_bone("hand_r")
	for m: MeshInstance3D in f.find_children("corpo*", "MeshInstance3D", true, false):
		var nova := ArrayMesh.new()
		var escudo := ArrayMesh.new()
		var mats := []
		var mats_e := []
		for i in m.mesh.get_surface_count():
			var nome: String = m.mesh.surface_get_material(i).resource_name.get_slice(".", 0)
			var mat := m.get_surface_override_material(i)
			if nome in ["obra-0-16-96-lisa-1", "obra-0-60-0-couro-2", "obra-0-28-94"] and nome != "obra-0-28-94":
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
				var vai := PackedInt32Array()
				var ids: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
				for j in range(0, ids.size(), 3):
					var v := ids[j]
					var dono := -1
					for q in k:
						if ps[v * k + q] > 0.5:
							dono = m.skin.get_bind_bone(os[v * k + q]) if m.skin.get_bind_name(os[v * k + q]) == &"" else s.find_bone(m.skin.get_bind_name(os[v * k + q]))
					if dono == direita:
						continue
					(vai if dono == ante else fica).append_array([ids[j], ids[j + 1], ids[j + 2]])
				if not vai.is_empty():
					var b := arr.duplicate()
					b[Mesh.ARRAY_INDEX] = vai
					b[Mesh.ARRAY_BONES] = null
					b[Mesh.ARRAY_WEIGHTS] = null
					escudo.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b)
					mats_e.append(mat)
				arr[Mesh.ARRAY_INDEX] = fica
				if fica.is_empty():
					continue
			nova.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, m.mesh.surface_get_format(i) & Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS)
			mats.append(mat)
		m.mesh = nova
		for i in mats.size():
			m.set_surface_override_material(i, mats[i])
		if escudo.get_surface_count() > 0:
			print("escudo ", escudo.get_aabb())
			var e := MeshInstance3D.new()
			e.name = "escudo"
			e.mesh = escudo
			for i in mats_e.size():
				e.set_surface_override_material(i, mats_e[i])
			var rest := s.get_bone_global_rest(ante)
			e.set_meta("rest", rest)
			mesa.add_child(e)
			e.visible = false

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
	root.msaa_3d = Viewport.MSAA_4X
	var w := WorldEnvironment.new()
	var e := Realista.ambiente()
	(e.sky.sky_material as PanoramaSkyMaterial).energy_multiplier = 0.35
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.03, 0.06, 0.14)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.50, 0.55, 0.80)
	e.ambient_light_energy = 0.28
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.ssao_enabled = true
	e.glow_enabled = true
	e.glow_intensity = 0.35
	e.glow_hdr_threshold = 1.3
	e.tonemap_exposure = 1.1
	w.environment = e
	root.add_child(w)
	cam = Camera3D.new()
	root.add_child(cam)
	cam.current = true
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
	var sh := Shader.new()
	sh.code = """shader_type spatial; render_mode unshaded;
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
void fragment(){ vec2 u=UV; vec3 c=mix(vec3(0.16,0.22,0.42),vec3(0.015,0.03,0.10),smoothstep(0.62,0.1,u.y));
 vec2 g=u*vec2(150.,66.); float e=h(floor(g)); c+=step(0.975,e)*smoothstep(0.30,0.0,length(fract(g)-0.5))*0.9*h(floor(g)+3.);
 vec2 l=(u-vec2(0.330,0.535))*vec2(16.,7.); float d=length(l); c+=vec3(1.0,0.95,0.80)*(smoothstep(0.20,0.185,d)*1.6+0.10*exp(-d*2.0));
 if(u.y>0.62){ float y=(u.y-0.62); c=mix(vec3(0.05,0.10,0.20),vec3(0.01,0.03,0.07),y*4.); float w=sin(u.x*190.+sin(y*120.)*2.)*sin(y*330.); c+=vec3(0.8,0.78,0.6)*smoothstep(0.035+y*0.15,0.0,abs(u.x-0.330))*(0.35+0.25*w)*0.35;}
 ALBEDO=c;}"""
	var mc := ShaderMaterial.new()
	mc.shader = sh
	_por(ceu, mc, Vector3(0, 1.5, zf - 4.0))
	# traves, estandartes e tocheiros
	for x in [-2.9, -1.0, 1.0, 2.9]:
		_caixa(Vector3(0.22, 0.26, 7), nog, Vector3(x, 3.75, 0))
	for l in [-1, 1]:
		_vela(Vector3(l * 0.34, TAMPO + 0.040, -0.625), 0.34, 1.0)
		_vela(Vector3(l * 1.72, 0.0, -1.55), 1.55, 1.9)
	var cima := SpotLight3D.new()   # lustre, fora do enquadramento
	mesa.add_child(cima)
	cima.position = Vector3(0.5, 3.3, 1.7)
	cima.rotation_degrees = Vector3(-60, 14, 0)
	cima.spot_angle = 48
	cima.spot_range = 14
	cima.light_color = Color(1.0, 0.74, 0.46)
	cima.light_energy = 7.5
	cima.light_size = 0.15
	cima.shadow_enabled = true
	cima.shadow_bias = 0.12
	cima.shadow_normal_bias = 3.0
	var lua := DirectionalLight3D.new()
	lua.rotation_degrees = Vector3(-32, 158, 0)
	lua.light_color = Color(0.45, 0.60, 1.0)
	lua.light_energy = 0.9
	lua.shadow_enabled = true
	lua.directional_shadow_max_distance = 20
	lua.light_cull_mask = 1   # a lua só dá na sala; em cima das pessoas fazia manchas
	root.add_child(lua)

func _vela(onde: Vector3, alto: float, luz: float) -> void:
	var ouro := _mat(Color(0.80, 0.55, 0.22), 0.35, 0.9)
	var r := 0.055 if alto < 1 else 0.15
	_por(_torno([[0, alto], [0.045, alto], [0.048, alto - 0.012], [0.014, alto - 0.03], [0.012, alto * 0.6], [0.026, alto * 0.55], [0.012, alto * 0.5], [0.014, 0.05], [r, 0.018], [r, 0]]), ouro, onde)
	_por(_torno([[0, 0.13], [0.016, 0.128], [0.019, 0.12], [0.018, 0.0]]), _mat(Color(0.93, 0.87, 0.72), 0.6), onde + Vector3(0, alto, 0))
	var chama := _mat(Color(1, 0.7, 0.3))
	chama.emission_enabled = true
	chama.emission = Color(1.0, 0.60, 0.20)
	chama.emission_energy_multiplier = 7.0
	_por(_torno([[0, 0.055], [0.004, 0.04], [0.009, 0.016], [0.006, 0.004], [0, 0]], 16), chama, onde + Vector3(0, alto + 0.138, 0)).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var o := OmniLight3D.new()
	mesa.add_child(o)
	o.position = onde + Vector3(0, alto + 0.19, 0.02)
	o.light_color = Color(1.0, 0.62, 0.30)
	o.light_energy = 1.25 * luz
	o.omni_range = 6.0
	o.shadow_enabled = alto > 1
	o.shadow_bias = 0.25
	o.shadow_normal_bias = 3.0

# --- fotografia -------------------------------------------------------------------------

const VISTAS := {"dia": [Vector3(0, 2.12, 3.25), Vector3(0, 1.085, 0.0), 27.6], "noite": [Vector3(0, 2.12, 3.25), Vector3(0, 1.085, 0.0), 27.6]}

func _process(_dt: float) -> bool:
	n += 1
	if n == 1:
		_gente()
		for m: VisualInstance3D in mesa.find_children("*", "GeometryInstance3D", true, false):
			if not m.has_meta("sala"):
				m.layers = 2
	if cenario != null:
		if n == 1:
			var q := Qualidade.new()
			root.add_child(q)
			q.montar(cenario)
			cam = cenario.camara
		if n < 3:
			cenario.avancar(0.5, 1.0)
			OS.delay_msec(500)
			return false
	var v: Array = VISTAS[modo]
	for x in a:
		if x.begins_with("vista="):
			var f: PackedFloat64Array = x.get_slice("=", 1).split_floats(",")
			v = [Vector3(f[0], f[1], f[2]), Vector3(f[3], f[4], f[5]), f[6]]
	cam.fov = v[2]
	cam.near = 0.05
	cam.look_at_from_position(mesa.transform * (v[0] as Vector3), mesa.transform * (v[1] as Vector3))
	if n == 3 and not a.has("sem"):
		_interface()
	if n < 6:
		return false
	root.get_texture().get_image().save_png(a[0])
	return true

func _interface() -> void:
	tela = Control.new()
	tela.set_anchors_preset(Control.PRESET_FULL_RECT)
	var c := CanvasLayer.new()
	root.add_child(c)
	c.add_child(tela)
	tela.draw.connect(_pintar)
	tela.queue_redraw()

func _letra(f: Font, t: String, centro: Vector2, tam: int, cor: Color) -> void:
	var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
	tela.draw_string(f, centro + Vector2(-w / 2, tam * 0.35), t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, cor)

func _placa(t: String, centro: Vector2, tam: int, fundo: Color, tinta: Color, foco := false, extra := 0.0) -> void:
	var w := Menus.TITULO.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x + extra
	var r := Rect2(centro - Vector2(w / 2 + tam * 0.55, tam * 0.70), Vector2(w + tam * 1.1, tam * 1.40))
	if foco:
		tela.draw_style_box(Desenho.placa(Color.TRANSPARENT, 16, Desenho.CARTA), r.grow(5))
	var s: StyleBoxFlat = Desenho.placa(fundo, int(tam * 0.45), Color.TRANSPARENT, 5).duplicate()
	s.set_border_width_all(2)
	s.border_color = Color("fff0c4") if fundo == Desenho.SOL else Color(Desenho.SOL, 0.85)
	tela.draw_style_box(s, r)
	_letra(Menus.TITULO, t, centro - Vector2(extra / 2, 0), tam, tinta)

func _pintar() -> void:
	var some := Color(Desenho.TINTA, 0.0)
	var cheio := Color(Desenho.TINTA, 0.80)
	tela.draw_polygon([Vector2(0, 0), Vector2(1280, 0), Vector2(1280, 210), Vector2(0, 210)], [cheio, cheio, some, some])
	_letra(Menus.TITULO, "Maré Brava", Vector2(640, 75), 104, Desenho.CARTA)
	var escuro := Color(Desenho.TINTA, 0.90)
	for nome in marcas:
		var p := cam.unproject_position(mesa.transform * ((marcas[nome] as Vector3) + Vector3(0, 0, 0.065)))
		p *= Vector2(1280, 720) / root.get_visible_rect().size
		match nome:
			"Jogar": _placa(nome, p + Vector2(0, 20), 34, Desenho.SOL, Desenho.TINTA, true)
			"Campanha":
				_placa(nome, p + Vector2(0, 18), 20, escuro, Desenho.VIDRADO)
			"Baralho": _placa(nome, p + Vector2(0, 18), 20, escuro, Desenho.VIDRADO)
			_: _placa(nome, p + Vector2(0, 20), 20, escuro, Desenho.VIDRADO)
	tela.draw_string(Menus.LETRA, Vector2(24, 704), "Versão " + str(ProjectSettings.get_setting("application/config/version")), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(Desenho.VIDRADO, 0.75))
	# a dificuldade, bordada na toalha
	var i := 0
	for qual in Menus.MARES:
		var r := Rect2(640 - 219 + i * 148, 644, 142, 62)
		var sim := i == 0
		tela.draw_style_box(Desenho.placa(Desenho.SOL if sim else Color(Desenho.TINTA, 0.82), 12), r)
		var tinta := Desenho.TINTA if sim else Desenho.VIDRADO
		var forca: float = Menus.MARES[qual][2]
		var onda := PackedVector2Array()
		for k in 49:
			var g := k / 48.0 * TAU * 2.0 + 0.6
			onda.append(r.position + Vector2(20 + k / 48.0 * (r.size.x - 40), 18 - (sin(g) + forca * 0.35 * sin(g * 2.0 + 0.9)) * (2.5 + 6.0 * forca)))
		tela.draw_polyline(onda, tinta, 3.0, true)
		_letra(Menus.TITULO, Menus.MARES[qual][0], r.position + Vector2(r.size.x / 2, 44), 21, tinta)
		i += 1
	if a.has("falas"):
		_balao("Afonso! Já para casa!", Vector2(846, 212), Vector2(972, 296))
		_balao("Xeque, minha mãe.", Vector2(444, 212), Vector2(340, 300))

func _balao(t: String, centro: Vector2, boca: Vector2) -> void:
	var w := Menus.LETRA.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x
	var x := clampf(boca.x, centro.x - w / 2 + 14, centro.x + w / 2 - 14)
	tela.draw_style_box(Desenho.placa(Desenho.CARTA, 16, Color.TRANSPARENT, 6), Rect2(centro - Vector2(w / 2 + 18, 25), Vector2(w + 36, 50)))
	tela.draw_colored_polygon([Vector2(x - 12, centro.y + 24), Vector2(x + 12, centro.y + 24), boca], Desenho.CARTA)
	_letra(Menus.LETRA, t, centro, 24, Desenho.TINTA)
