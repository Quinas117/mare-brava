class_name Festa
extends Node3D
## O fim da partida, antes do ecrã do resultado: quem ganhou festeja e quem perdeu baixa a cabeça.
## Se foi o jogador a ganhar, há papelinhos. É só imagem: as regras já acabaram.

const DURA := 3.2          # segundos até ao ecrã do resultado
const DURA_DERROTA := 2.0
const SALTAR := 0.8        # antes disto, um clique ainda é de quem estava a jogar
const PAPELINHOS := 900
const CORES := [Color("2f6fc4"), Color("f4f1e6"), Color("ffc857"), Color("d2352c"), Color("3f8f78"), Color("6fb4ec")]
const PAR := 4             # com menos gente do que isto, entram cartas do baralho a festejar
## Como festeja cada um. bracos: os que levanta ("l" é o esquerdo); alto: altura do salto; ritmo: segundos de cada salto;
## volta: dá uma volta no ar de tantos em tantos saltos. Quem falta aqui usa COMUM.
const COMUM := {"bracos": "lr", "alto": 0.34, "ritmo": 0.72, "volta": 0}
const MODOS := {
	"craque": {"alto": 0.46, "ritmo": 0.8, "volta": 3},
	"caretos": {"alto": 0.42, "ritmo": 0.62, "volta": 2},
	"adamastor": {"alto": 0.10, "ritmo": 1.15},
	"viriato": {"bracos": "r", "alto": 0.22},
	"sebastiao": {"bracos": "r", "alto": 0.16, "ritmo": 0.85},
	"baleeiro": {"bracos": "r", "alto": 0.24},
	"mister": {"bracos": "r", "alto": 0.30, "ritmo": 0.66},
	"varina": {"bracos": "r", "alto": 0.10},       # a outra mão segura a canastra
	"fadista": {"bracos": "", "alto": 0.05, "ritmo": 0.9},  # toca guitarra
	"galo": {"alto": 0.5, "ritmo": 0.8},
	"sardinhas": {"alto": 0.7, "ritmo": 0.66},
	"caravela": {"alto": 0.0, "ritmo": 1.4},
}

var vencedor := -1
var t := 0.0
var _papeis: MultiMeshInstance3D
var _material: ShaderMaterial
var _desde := {}  # quando começou cada tropa a festejar

func _init() -> void:
	var folha := PlaneMesh.new()
	folha.size = Vector2(0.2, 0.3)
	_material = Realista.sombreador("papelinhos.gdshader", {"cores": PackedColorArray(CORES)})
	_papeis = MultiMeshInstance3D.new()
	_papeis.multimesh = MultiMesh.new()
	_papeis.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	_papeis.multimesh.mesh = folha
	_papeis.multimesh.instance_count = PAPELINHOS
	for i in PAPELINHOS:
		_papeis.multimesh.set_instance_transform(i, Transform3D.IDENTITY)
	_papeis.material_override = _material
	_papeis.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_papeis.custom_aabb = AABB(Vector3(-20, -20, -20), Vector3(80, 60, 60))
	_papeis.hide()
	add_child(_papeis)

func a_festejar() -> bool:
	return vencedor >= 0

func comecar(p: Partida) -> void:
	vencedor = p.vencedor
	t = 0.0
	_desde.clear()
	p.tiros.clear()
	if vencedor == 0:
		_completar(p)
		var de := PackedVector3Array()
		for q in [Vector2(4, 1), Vector2(4, 13), Vector2(28, 1), Vector2(28, 13)]:
			de.append(Vector3(q.x, 0.5, q.y))
		_material.set_shader_parameter("canhoes", de)
		_material.set_shader_parameter("tempo", 0.0)
		_papeis.show()

func parar() -> void:
	vencedor = -1
	_desde.clear()
	_papeis.hide()

## Mostra os papelinhos num só sítio, para a placa os conhecer antes da primeira festa.
func ensaiar(q: Vector3) -> void:
	_material.set_shader_parameter("canhoes", PackedVector3Array([q, q, q, q]))
	_material.set_shader_parameter("tempo", 0.3)
	_papeis.show()

func avancar(p: Partida, dt: float) -> void:
	if not a_festejar():
		return
	t += dt
	_material.set_shader_parameter("tempo", t)
	for c in p.carris:  # o elétrico e o queijo acabam o caminho
		c.pos.x += c.rumo * c.d.rapidez * dt
		c.antes = c.pos
		c.falta -= c.d.rapidez * dt
	p.carris = p.carris.filter(func(c): return c.falta > 0)

## Uma vitória com o campo vazio não tinha quem a festejasse: entram cartas do baralho, das que já estão feitas.
func _completar(p: Partida) -> void:
	var ha := 0
	for u in p.tropas:
		if not u.torre and u.lado == vencedor:
			ha += 1
	var sitios := [Vector2(11.2, 4.6), Vector2(11.2, 9.4), Vector2(9.0, 7.0), Vector2(12.8, 7.0)]
	for id: String in p.mao[vencedor] + p.fila[vencedor]:
		var d: Dictionary = Cartas.CARTAS[id]
		if ha >= PAR:
			return
		if d.get("tipo", "tropa") != "tropa" or d.quantos > 1 or not Realista.ha_livre(id, vencedor):
			continue
		if p.tropas.any(func(u: Tropa) -> bool: return u.tipo == id and u.lado == vencedor):
			continue
		while not sitios.is_empty() and p.tropas.any(func(u: Tropa) -> bool: return u.pos.distance_to(sitios[0]) < 1.5):
			sitios.pop_front()
		if sitios.is_empty():
			return
		var u := p._nova(id, d, vencedor, sitios.pop_front())
		u.chegada = 1.0 + 0.18 * ha
		ha += 1

## Anima uma tropa. x é o que a arena guarda dela: nó, figura, rumo e marca.
func mostrar(u: Tropa, x: Dictionary, dt: float) -> void:
	u.chegada = 0.0 if u.a_renascer else maxf(0.0, u.chegada - dt)
	var ap: AnimationPlayer = x.fig.get_meta("anim")
	var chao := 0.17 if u.pos.x > 14.6 and u.pos.x < 17.4 and absf(u.pos.y - 7) > 2 and not u.voa() else 0.0
	x.no.show()
	x.no.position = Vector3(u.pos.x, chao, u.pos.y)
	x.marca.position.y = 0.03
	var bola: Node3D = x.fig.get_node_or_null("Bola")
	if bola != null:
		bola.show()
		bola.scale = Vector3.ONE
		bola.position = Realista.BOLA
	if not u.edificio:  # de frente para quem joga
		x.rumo = lerp_angle(x.rumo, -PI / 2, minf(1, dt * 6))
	x.no.rotation.y = x.rumo
	Realista.endireitar(x)
	x.erase("pancada")
	if u.chegada > 0:  # vinha a entrar quando a partida acabou
		x.no.position.y += Realista.altura(minf(1.0, u.chegada))
		x.no.visible = u.chegada <= 1.0
		_tocar(ap, "aterrar" if ap.has_animation("aterrar") else "parado", clampf(1.0 - u.chegada, 0, 1))
		ap.advance(0.0 if u.chegada > 1.0 else dt)
		return
	if not _desde.has(u.id):
		_desde[u.id] = t + fmod(u.id * 0.37, 1.0) * 0.35
	var q: float = t - _desde[u.id]
	var sk: Skeleton3D = x.fig.get_meta("ossos")
	var gente := sk != null and sk.find_bone("upperarm_l") >= 0
	x.fig.position = Vector3.ZERO
	x.fig.rotation = Vector3(0, PI / 2, 0)
	if u.lado != vencedor:
		_tocar(ap, "parado")
		ap.advance(dt)
		if gente:
			_desalento(x, sk, smoothstep(0.0, 0.7, q))
		return
	var modo: Dictionary = COMUM.merged(MODOS.get(u.tipo, {}), true)
	if u.tipo == "zepovinho" and q >= 0 and q < Partida.GESTO:  # primeiro, o que tem a dizer a quem perdeu
		_tocar(ap, "manguito")
		ap.advance(dt)
		return
	if u.tipo == "zepovinho":
		q -= Partida.GESTO
	_tocar(ap, {"fadista": "atacar", "galo": "correr"}.get(u.tipo, "parado"))
	if u.tipo == "fadista" and ap.current_animation_position > ap.current_animation_length - 0.05:
		ap.seek(0.0)
	ap.advance(dt)
	if q < 0:
		return
	var n := int(q / float(modo.ritmo))
	var k: float = fmod(q, modo.ritmo) / modo.ritmo
	var no_ar := clampf((k - 0.24) / 0.52, 0, 1)                       # encolhe-se, salta e amortece
	var encolhe := sin(PI * clampf(k / 0.24, 0, 1)) + 0.8 * sin(PI * clampf((k - 0.76) / 0.24, 0, 1))
	var salto: float = modo.alto * 4.0 * no_ar * (1.0 - no_ar)
	x.no.position.y += salto * x.fig.scale.x + (1.1 if u.voa() else 0.0)
	x.marca.position.y = 0.03 + chao - x.no.position.y  # o anel e a bola ficam no chão
	var volta := TAU * smoothstep(0.0, 1.0, no_ar) if modo.volta > 0 and n % modo.volta == modo.volta - 1 else 0.0
	x.no.rotation.y = x.rumo + volta
	if bola != null:
		bola.position = Basis(Vector3.UP, -volta) * (Realista.BOLA - Vector3(0, salto, 0))
	if gente:
		_alegria(x, sk, modo, minf(1.0, q / 0.3), k, encolhe * clampf(modo.alto / 0.3, 0.25, 1.0), no_ar)
	elif u.tipo == "sardinhas":  # saltam como fora de água
		x.fig.rotation.x = cos(PI * no_ar) * -0.7 if no_ar > 0 and no_ar < 1 else 0.0
	elif u.tipo == "caravela":
		x.fig.rotation.x = sin(q * TAU / modo.ritmo) * 0.10 * minf(1.0, q)

func _tocar(ap: AnimationPlayer, qual: String, onde := -1.0) -> void:
	if ap.current_animation != qual:
		ap.play(qual, 0.18)
		if onde > 0:
			ap.seek(onde)

## Vira um osso sem perder de vista a pose da animação, que endireitar() repõe na imagem seguinte.
func _virar(x: Dictionary, sk: Skeleton3D, i: int, giro: Quaternion) -> void:
	if not x.has("cedeu"):
		x.cedeu = {}
	if not x.cedeu.has(i):
		x.cedeu[i] = sk.get_bone_pose_rotation(i)
	var pai := sk.get_bone_global_pose(sk.get_bone_parent(i)).basis.get_rotation_quaternion()
	sk.set_bone_pose_rotation(i, pai.inverse() * giro * pai * sk.get_bone_pose_rotation(i))

## Aponta um osso, do seu começo até ao osso seguinte, na direção dada (em coordenadas da figura, que olha para +z).
func _apontar(x: Dictionary, sk: Skeleton3D, osso: String, ponta: String, para: Vector3, quanto: float) -> void:
	var i := sk.find_bone(osso)
	var agora := (sk.get_bone_global_pose(sk.find_bone(ponta)).origin - sk.get_bone_global_pose(i).origin).normalized()
	_virar(x, sk, i, Quaternion.IDENTITY.slerp(Quaternion(agora, para.normalized()), quanto))

func _inclinar(x: Dictionary, sk: Skeleton3D, osso: String, graus: float) -> void:
	_virar(x, sk, sk.find_bone(osso), Quaternion(Vector3.RIGHT, deg_to_rad(graus)))

func _alegria(x: Dictionary, sk: Skeleton3D, modo: Dictionary, entra: float, k: float, encolhe: float, no_ar: float) -> void:
	var ar := sin(PI * no_ar)
	_inclinar(x, sk, "spine_01", 12.0 * encolhe - 4.0 * ar)
	_inclinar(x, sk, "spine_03", -7.0 * entra)
	_inclinar(x, sk, "head", -10.0 * entra)
	var pa := sk.find_bone("pa")
	var mao := sk.find_bone("hand_r")
	var junto := sk.get_bone_global_pose(mao).affine_inverse() * sk.get_bone_global_pose(pa) if pa >= 0 else Transform3D.IDENTITY
	var onda := sin(TAU * k - 0.6)
	for s: String in modo.bracos:
		var fora := 1.0 if s == "l" else -1.0
		var abre := deg_to_rad(lerpf(35.0, 146.0 + 12.0 * onda, smoothstep(0.0, 1.0, entra)))  # 0 é caído, 180 é ao alto
		_apontar(x, sk, "upperarm_" + s, "lowerarm_" + s, Vector3(fora * sin(abre), -cos(abre), 0.28), minf(1.0, entra * 3.0))
		abre = minf(PI, abre + deg_to_rad(20.0 - 22.0 * onda))
		_apontar(x, sk, "lowerarm_" + s, "hand_" + s, Vector3(fora * sin(abre), -cos(abre), 0.22), minf(1.0, entra * 3.0))
	if pa >= 0:  # a pá vai na mão direita
		var g := sk.get_bone_global_pose(mao) * junto
		x.pa = sk.get_bone_pose(pa)
		sk.set_bone_pose(pa, sk.get_bone_global_pose(sk.get_bone_parent(pa)).affine_inverse() * g)
	var pe := sk.find_bone("foot_l")
	var antes := sk.get_bone_global_pose(pe).origin.y
	for s in ["l", "r"]:
		var a := 38.0 * encolhe + (24.0 if s == "l" else 12.0) * ar
		_inclinar(x, sk, "thigh_" + s, -a)
		_inclinar(x, sk, "calf_" + s, 2.0 * a)
		_inclinar(x, sk, "foot_" + s, -a + 25.0 * ar)
	if ar <= 0:  # os pés não saem do chão enquanto se encolhe
		x.fig.position.y = -(sk.get_bone_global_pose(pe).origin.y - antes) * x.fig.scale.y

func _desalento(x: Dictionary, sk: Skeleton3D, quanto: float) -> void:
	_inclinar(x, sk, "spine_01", 7.0 * quanto)
	_inclinar(x, sk, "spine_03", 12.0 * quanto)
	_inclinar(x, sk, "head", 24.0 * quanto)
