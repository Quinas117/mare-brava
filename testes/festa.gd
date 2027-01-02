extends SceneTree
## Confirma a festa do fim da partida: quem festeja, os papelinhos, o salto à frente e as taças.
## Sem ecrã: godot --headless --path . -s res://testes/festa.gd
## Com fotografias: godot --resolution 1280x720 --path . -s res://testes/festa.gd -- <pasta> [ganha|perde|vazia] [perto] [--arena=1]
const CAMPO := [["craque", 0, 20.5, 10.0], ["padeira", 0, 23.0, 3.0], ["viriato", 0, 19.5, 6.5], ["galo", 0, 22.0, 8.0], ["fadista", 0, 11.0, 4.0], ["mister", 0, 12.0, 9.6],
	["sebastiao", 0, 24.5, 8.6], ["baleeiro", 0, 25.0, 5.6], ["varina", 0, 9.0, 7.0], ["zepovinho", 0, 21.0, 4.4], ["adamastor", 0, 26.0, 11.2],
	["caretos", 0, 18.6, 3.0], ["caretos", 0, 18.6, 4.4], ["forcados", 0, 18.6, 11.6], ["sardinhas", 0, 13.6, 4.0], ["sardinhas", 0, 13.6, 5.2], ["caravela", 0, 8.0, 11.4],
	["viriato", 1, 23.0, 11.6], ["fadista", 1, 12.6, 12.0], ["caretos", 1, 10.0, 9.6]]
var j: Node
var falhas := 0

func _initialize() -> void:
	seed(3)
	Preparacao.imediata = true
	j = load("res://cenas/principal.tscn").instantiate()
	root.add_child(j)
	_correr()

func _ver(certo: bool, o_que: String) -> void:
	print("ok    " if certo else "FALHA ", o_que)
	falhas += 0 if certo else 1

func _partida(quem: int, tropas: Array) -> void:
	j._comecar("calmo")
	j.p.tropas = j.p.torres(0) + j.p.torres(1)
	for x in tropas:
		j.p._nova(x[0], Cartas.CARTAS[x[0]], x[1], Vector2(x[2], x[3]))
	j.arena.cenario._vista = 0.0
	j._process(0.05)
	for u in j.p.torres(1 - quem):
		if u.tipo == "castelo":
			u.vida = 0.0

func _andar(segundos: float) -> void:
	for i in roundi(segundos * 30):
		j._process(1.0 / 30)

func _tecla(k: Key) -> void:
	var e := InputEventKey.new()
	e.keycode = k
	e.pressed = true
	j._unhandled_input(e)

func _correr() -> void:
	for i in 3:
		await process_frame
	j.set_process(false)
	var a := OS.get_cmdline_user_args()
	if not a.is_empty():
		await _fotografar(a)
		return
	j.progresso = Campanha.new("user://festa_teste.cfg")  # as taças do jogador ficam em paz
	j.menus.progresso = j.progresso
	Preparacao.imediata = false
	j.castelo.mostrar(false)
	var f: Festa = j.arena.festa

	_partida(0, CAMPO)
	_andar(0.2)
	_ver(j.p.acabou and j.p.vencedor == 0 and f.a_festejar() and not j.menus.aberto(), "ganhar começa a festa antes do ecrã do resultado")
	_ver(f._papeis.visible, "há papelinhos quando o jogador ganha")
	var pes := INF
	var cabeca := {}
	for i in 60:
		j._process(1.0 / 30)
		for u in j.p.tropas:
			if u.torre:
				continue
			var x: Dictionary = j.arena._tropas[u.id]
			var sk: Skeleton3D = x.fig.get_meta("ossos")
			if sk.find_bone("foot_l") >= 0:
				for osso in ["foot_l", "foot_r"]:
					pes = minf(pes, (sk.global_transform * sk.get_bone_global_pose(sk.find_bone(osso))).origin.y - (0.17 if u.pos.x > 14.6 and u.pos.x < 17.4 else 0.0))
				cabeca[u.id] = maxf(cabeca.get(u.id, 0.0), x.no.position.y)
	_ver(pes > 0.05, "ninguém enfia os pés no chão (%.2f)" % pes)
	_ver(j.p.tropas.all(func(u: Tropa) -> bool: return not cabeca.has(u.id) or (cabeca[u.id] > 0.05) == (u.lado == 0)), "salta quem ganhou, e só quem ganhou")
	_ver(j.p.tropas.all(func(u: Tropa) -> bool: return u.torre or j.arena._tropas[u.id].malhas.all(func(m: MeshInstance3D) -> bool: return m.material_overlay == null)), "ninguém fica com o clarão da última pancada")
	_andar(1.5)
	_ver(j.menus.aberto() and f.a_festejar(), "ao fim de uns três segundos aparece o resultado, e a festa continua por trás")
	j._parar()
	_ver(not f.a_festejar() and not f._papeis.visible, "sair limpa a festa")

	_partida(0, CAMPO)
	_andar(0.3)
	_tecla(KEY_SPACE)
	_ver(not j.menus.aberto(), "uma tecla logo no início não salta a festa")
	_andar(0.7)
	_tecla(KEY_ESCAPE)
	_ver(j.menus.aberto() and j._festa == 0.0 and j.mao.p != null, "mais tarde, o Esc salta para o resultado e fica lá")

	_partida(0, [])
	_andar(0.2)
	_ver(j.p.tropas.filter(func(u: Tropa) -> bool: return not u.torre and u.lado == 0).size() >= 3, "sem ninguém em campo, entram cartas do baralho")
	_partida(1, CAMPO)
	_andar(0.2)
	_ver(f.a_festejar() and not f._papeis.visible, "perder não traz papelinhos")
	_andar(2.2)
	_ver(j.menus.aberto(), "e o resultado vem mais cedo")

	_partida(0, CAMPO)
	j.p.torres(0)[2].vida = 0.0
	_andar(0.2)
	_ver(j.p.vencedor == -1 and j.menus.aberto() and not f.a_festejar(), "o empate não tem festa")

	j.em_campanha = true
	j.progresso.tacas = 100
	_partida(0, CAMPO)
	j.em_campanha = true
	_andar(0.2)
	_ver(j.progresso.tacas == 130 and not j.menus.aberto(), "as taças contam logo no começo da festa")
	j.propagate_notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
	_ver(j.progresso.tacas == 130, "fechar a janela a meio da festa não as tira")
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://festa_teste.cfg"))
	print("%d falhas" % falhas)
	quit(1 if falhas else 0)

func _fotografar(a: PackedStringArray) -> void:
	var qual: String = a[1] if a.size() > 1 else "ganha"
	_partida(1 if qual == "perde" else 0, [] if qual == "vazia" else CAMPO)
	j.castelo.mostrar(false)
	for x in a:
		if x.begins_with("--arena="):
			j.arena.cenario.vestir(int(x.get_slice("=", 1)))
	_andar(0.05)
	j.arena.festa.comecar(j.p)
	j.menus.fechar()
	j.menus.hide()
	j.get_node("Interface").visible = false
	for i in 7:
		_andar(0.45 if i else 0.3)
		if a.has("perto"):
			j.arena.cenario.camara.fov = 24.0
			j.arena.cenario.camara.look_at_from_position(Vector3(22, 13, 27), Vector3(21.5, 1.2, 7))
		for k in 2:
			await process_frame
		root.get_texture().get_image().save_png("%s/%s%s-%d.png" % [a[0], qual, "-perto" if a.has("perto") else "", i])
	quit()
