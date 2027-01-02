extends SceneTree
## Percorre o menu inicial como um jogador, com o rato e o teclado e com as passagens por trás da água:
## castelo, partida, castelo, campanha, castelo, lição. Precisa de ecrã e de uma pasta de dados à parte:
## XDG_DATA_HOME=/tmp/entrada godot --resolution 320x180 --path . -s res://testes/entrada.gd [-- <pasta para imagens>]
var j: Node
var falhas := 0
var pasta := ""

func _initialize() -> void:
	var f := ConfigFile.new()
	f.set_value("jogo", "apresentado", true)
	f.set_value("som", "mudo", true)
	f.save(Sons.FICHEIRO)
	if not OS.get_cmdline_user_args().is_empty():
		pasta = OS.get_cmdline_user_args()[0]
	_correr()

func _ver(certo: bool, o_que: String) -> void:
	print("%5.1f s  " % (Time.get_ticks_msec() / 1000.0), "certo: " if certo else "FALHOU: ", o_que)
	if not certo:
		falhas += 1

func _ate(que: Callable, segundos := 25.0) -> void:
	var fim := Time.get_ticks_msec() + segundos * 1000
	while not que.call() and Time.get_ticks_msec() < fim:
		await process_frame

func _foto(nome: String) -> void:
	if pasta != "":
		RenderingServer.render_loop_enabled = true
		for i in 3:
			await RenderingServer.frame_post_draw
		RenderingServer.render_loop_enabled = false
		root.get_texture().get_image().save_png("%s/%s.png" % [pasta, nome])
		print("  %s: %.2f milhões de triângulos, %d desenhos, %.0f MB de memória da placa" % [nome, Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6,
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0])

func _tecla(qual: int) -> void:
	for baixo in [true, false]:
		var e := InputEventKey.new()
		e.keycode = qual
		e.pressed = baixo
		root.push_input(e)

func _clique(onde: Vector2) -> void:
	var de := root.get_final_transform() * onde
	var m := InputEventMouseMotion.new()
	m.position = de
	m.global_position = de
	root.push_input(m)
	await process_frame
	for baixo in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.position = de
		e.global_position = de
		e.pressed = baixo
		root.push_input(e)
		await process_frame

func _peca(nome: String) -> Button:
	for b: Button in j.menus.painel.find_children("*", "Button", true, false):
		if b is Menus.BotaoPeca and b.nome == nome or b.text == nome:
			return b
	return null

func _no_castelo() -> bool:
	return j.castelo.a_vista and j.menus.aberto() and j.menus.painel.find_children("*", "Label", true, false)[0].text == "Maré Brava"

func _correr() -> void:
	# Sem placa gráfica cada imagem demora: só se desenham as que se guardam. Serve com a maré e os filmes, que andam com o relógio.
	RenderingServer.render_loop_enabled = false
	Engine.max_fps = 60
	j = load("res://cenas/principal.tscn").instantiate()
	root.add_child(j)
	await _ate(func() -> bool: return not is_instance_valid(j.preparacao) or j.preparacao.is_queued_for_deletion(), 60)
	_ver(_no_castelo() and not j.arena.visible and root.get_camera_3d() == j.castelo.camara, "o jogo abre no castelo")
	await _ate(func() -> bool: return j.menus.mare.cobertura < -0.1)
	_ver(root.gui_get_focus_owner() == _peca("Jogar") and j.castelo._escolhida == "Jogar", "com o Jogar escolhido")
	await _foto("menu")
	if OS.get_cmdline_user_args().has("so"):   # só a imagem do menu
		quit()
		return
	_tecla(KEY_RIGHT)
	await process_frame
	_ver(j.castelo._escolhida == "Baralho", "a seta passa ao Baralho, e é a Padeira que se mexe")
	# carregar na figura, não na placa
	var b := _peca("Aprender")
	await _clique(b.position + Vector2(b.size.x / 2, 30))
	_ver(j.menus.painel.find_children("*", "Label", true, false)[0].text == "Aprender" and j.castelo.a_vista, "carregar na figura do Mister abre Aprender")
	await _foto("aprender")
	_tecla(KEY_ESCAPE)
	_ver(_no_castelo(), "Esc volta ao tabuleiro")
	await _ate(func() -> bool: return j.menus.mare.cobertura < -0.1)
	await _clique(_peca("Jogar").get_global_rect().get_center())
	_tecla(KEY_ESCAPE)   # a água já vem a caminho: não pode estragar nada
	await _ate(func() -> bool: return j.a_jogar)
	_ver(j.a_jogar and not j.castelo.a_vista and j.arena.visible and root.get_camera_3d() == j.arena.cenario.camara, "o Galo começa a partida")
	_ver(j.arena.cenario.mundo.environment == j.arena.cenario.ar and j.castelo.process_mode == Node.PROCESS_MODE_DISABLED, "com a luz da arena e o castelo parado")
	_ver(j.sons.gaivotas, "e com as gaivotas")
	await _ate(func() -> bool: return j.menus.mare.cobertura < -0.1 and j.arena.cenario._vista == 0.0)
	await _foto("partida")
	_tecla(KEY_ESCAPE)
	_peca("Menu inicial").pressed.emit()
	await _ate(_no_castelo)
	_ver(_no_castelo() and not j.sons.gaivotas and not j.a_jogar, "sair da partida volta ao castelo")
	j.menus._primeiro.pressed.emit()   # duas ordens seguidas: vale a última
	j._campanha()
	await _ate(func() -> bool: return j.menus.aberto() and not j.castelo.a_vista)
	await _ate(func() -> bool: return j.menus.mare.cobertura < 0.67)
	_ver(not j.a_jogar and j.arena.visible and j.menus.mapa.aberto, "a Caravela abre a campanha, no mapa")
	await _foto("campanha")
	_tecla(KEY_ESCAPE)
	await _ate(_no_castelo)
	_ver(_no_castelo() and not root.disable_3d, "Esc volta da campanha ao castelo")
	j.menus.ver_licao.emit()
	await _ate(func() -> bool: return j.licao != null)
	_ver(j.licao != null and j.a_jogar and j.arena.visible and not j.castelo.a_vista, "a lição começa na arena")
	j.sair_licao.pressed.emit()
	await _ate(_no_castelo)
	_ver(_no_castelo() and j.licao == null, "e sair dela volta ao castelo")
	print("falhas: ", falhas)
	quit(1 if falhas > 0 else 0)
