extends SceneTree
## Confirma, sem ecrã, a aterragem, a reação à pancada, as animações de golpe e a queda de todas as tropas.
## Corre com: godot --headless --path . -s res://testes/reacao.gd
const PESSOAS := ["craque", "padeira", "viriato", "sebastiao", "mister", "caretos", "fadista", "adamastor", "zepovinho", "forcados", "varina", "baleeiro"]
const OUTROS := ["galo", "sardinhas", "caravela"]
const DT := 1.0 / 30
var falhas := 0
var j: Node

func _ver(certo: bool, o_que: String) -> void:
	if not certo:
		print("FALHOU: ", o_que)
		falhas += 1

func _initialize() -> void:
	_correr()

func _ossos(f: Node3D) -> Array:
	var sk: Skeleton3D = f.get_meta("ossos")
	return Realista.ENCOLHE.keys().map(func(n): return sk.get_bone_pose_rotation(sk.find_bone(n)))

func _correr() -> void:
	await process_frame
	Preparacao.imediata = true
	j = load("res://cenas/principal.tscn").instantiate()
	root.add_child(j)
	for i in 4:
		await process_frame
	j._comecar("calmo")
	j.set_process(false)
	for tipo in PESSOAS + OUTROS:
		var u: Tropa = j.p._nova(tipo, Cartas.CARTAS[tipo], 0, Vector2(9, 7))
		u.edificio = tipo == "caravela"
		u.chegada = 1.0
		j.arena._mostrar(u, DT)
		var x: Dictionary = j.arena._tropas[u.id]
		var ap: AnimationPlayer = x.fig.get_meta("anim")
		if tipo in PESSOAS:
			_ver(ap.has_animation("aterrar") and is_equal_approx(ap.get_animation("aterrar").length, 1.0), tipo + ": falta aterrar")
			_ver(is_equal_approx(ap.get_animation("atacar").length, 1.0), tipo + ": o golpe não dura um segundo")
		var tamanho: Vector3 = Vector3.ONE * Realista.TAMANHO * Realista.ESCALA.get(tipo, 1.0)
		var alto := 9.0
		j.arena._nuvens.clear()
		while u.chegada > 0:
			u.chegada -= DT
			j.arena._mostrar(u, DT)
			_ver(x.no.position.y <= alto + 0.12, tipo + ": sobe a meio da queda")
			alto = x.no.position.y
			if u.chegada <= 1.0 - Realista.CHAO and tipo != "galo":
				_ver(alto < 0.01, tipo + ": ainda no ar depois de tocar no chão")
		_ver(j.arena._nuvens.is_empty() == u.voa(), tipo + ": pó errado ao aterrar")
		for i in 20:
			j.arena._mostrar(u, DT)
		_ver(x.fig.scale.is_equal_approx(tamanho), tipo + ": ficou achatado")
		# pancada: mexe-se e volta exatamente ao sítio
		var e: Tropa = j.p._nova("craque", Cartas.CARTAS.craque, 1, Vector2(12, 7))
		e.alvo = u
		var antes: Basis = x.fig.basis
		u.magoar(u.d.vida * 0.1)
		j.arena._mostrar(u, DT)
		u.dor -= DT
		j.arena._mostrar(u, DT)
		if tipo in PESSOAS:
			_ver(x.has("cedeu"), tipo + ": não sente a pancada")
			var sk: Skeleton3D = x.fig.get_meta("ossos")
			var cabeca := sk.global_transform * sk.get_bone_global_pose(sk.find_bone("head")).origin
			var com := cabeca.x
			Realista.endireitar(x)
			cabeca = sk.global_transform * sk.get_bone_global_pose(sk.find_bone("head")).origin
			_ver(com < cabeca.x - 0.01, tipo + ": cede para o lado errado")
		else:
			_ver(not x.fig.basis.is_equal_approx(antes), tipo + ": não sente a pancada")
			_ver((x.no.global_basis * x.fig.basis).y.x < -0.01, tipo + ": inclina-se para o lado errado")
		for i in 20:
			u.dor = maxf(0, u.dor - DT)
			j.arena._mostrar(u, DT)
		_ver(not x.has("cedeu") and not x.has("pancada"), tipo + ": a reação não acaba")
		_ver(x.fig.basis.is_equal_approx(antes), tipo + ": não voltou ao sítio")
		if tipo in PESSOAS:  # cem pancadas seguidas não o podem ir torcendo
			for i in 100:
				u.dor = 0.0
				j.arena._mostrar(u, DT)
				u.magoar(1.0)
				j.arena._mostrar(u, DT)
			u.dor = 0.0
			for i in 20:
				j.arena._mostrar(u, DT)
			var ap2: AnimationPlayer = x.fig.get_meta("anim")
			var agora := _ossos(x.fig)
			ap2.seek(ap2.current_animation_position, true)
			var certo := _ossos(x.fig)
			for i in agora.size():
				_ver(agora[i].angle_to(certo[i]) < 0.02, tipo + ": o tronco ficou torto")
		print("visto: ", tipo)
		for v in [u, e]:
			j.p.tropas.erase(v)
	for tipo in PESSOAS:
		_queda(tipo)
	print("falhas: ", falhas)
	quit(1 if falhas > 0 else 0)

## Ninguém entra no chão ao cair, os braços e o que levava acabam pousados, e a figura volta inteira quando é usada outra vez.
func _queda(tipo: String) -> void:
	var f := Realista.figura(tipo, 1)
	f.scale = Vector3.ONE
	root.add_child(f)
	var sk: Skeleton3D = f.get_meta("ossos")
	var ap: AnimationPlayer = f.get_meta("anim")
	var alto := func(n: String) -> float: return (sk.global_transform * sk.get_bone_global_pose(sk.find_bone(n))).origin.y
	ap.play("cair")
	for i in 34:
		ap.seek(i / 30.0, true)
		for n in ["foot_l", "foot_r", "calf_l", "calf_r", "hand_l", "hand_r", "lowerarm_l", "lowerarm_r", "head", "pelvis"]:
			_ver(alto.call(n) > 0.0, "%s: %s abaixo do chão aos %.2f s" % [tipo, n, i / 30.0])
	var limite := 0.4 if tipo == "adamastor" else 0.2
	for n in ["hand_l", "hand_r", "lowerarm_l", "lowerarm_r", "foot_l", "foot_r"]:
		_ver(alto.call(n) < limite, "%s: %s fica no ar" % [tipo, n])
	root.remove_child(f)
	Realista.recolher(f)
	f = Realista.figura(tipo, 1)
	sk = f.get_meta("ossos")
	for i in sk.get_bone_count():
		if sk.get_bone_name(i).begins_with("solta_"):
			_ver(sk.get_bone_pose(i).is_equal_approx(sk.get_bone_rest(i)), tipo + ": não voltou a pegar em " + sk.get_bone_name(i))
	Realista.recolher(f)
