extends Node
## Só para cópias de medir, com outro nome de projeto: posto como autoload, percorre o jogo sozinho e escreve o que demorou em user://medidas.txt.
var j: Node
var antes := 0
var tempos: Array[float] = []
var c0 := []
var f: FileAccess
func _init() -> void:
	var o := ConfigFile.new()
	if o.load("user://opcoes.cfg") != OK:
		o.set_value("som", "mudo", true)
		o.set_value("jogo", "apresentado", true)
		o.set_value("graficos", "nivel", 2)
		o.set_value("graficos", "afinacao", 2)
		o.set_value("ecra", "inteiro", true)
		o.save("user://opcoes.cfg")
	AudioServer.set_bus_mute(0, true)
func _escreve(t: String) -> void:
	f = FileAccess.open("user://medidas.txt", FileAccess.READ_WRITE if FileAccess.file_exists("user://medidas.txt") else FileAccess.WRITE)
	f.seek_end()
	f.store_line("%.1f | %6.1f s | %s" % [Time.get_unix_time_from_system(), Time.get_ticks_msec() / 1000.0, t])
	f.close()
func _comp() -> Array:
	var r := []
	for i in [Performance.PIPELINE_COMPILATIONS_CANVAS, Performance.PIPELINE_COMPILATIONS_MESH, Performance.PIPELINE_COMPILATIONS_SURFACE, Performance.PIPELINE_COMPILATIONS_DRAW, Performance.PIPELINE_COMPILATIONS_SPECIALIZATION]:
		r.append(int(Performance.get_monitor(i)))
	return r
func _process(_d: float) -> void:
	Engine.max_fps = 0
	AudioServer.set_bus_mute(0, true)
	var t := Time.get_ticks_usec()
	if antes: tempos.append((t - antes) / 1000.0)
	antes = t
func _fecha(nome: String) -> void:
	var l := tempos.duplicate(); tempos.clear()
	if l.is_empty(): return
	var soma := 0.0
	for x in l: soma += x
	l.sort()
	var c := _comp()
	var d := []
	for i in 5: d.append(c[i] - (c0[i] if c0 else 0))
	c0 = c
	_escreve("%-34s %5.0f imagens/s, pior %6.0f ms, 2.a pior %5.0f, acima de 30 ms: %d | preparados %s | placa %.0f MB, %.2f M triangulos" % [nome, l.size() / soma * 1000, l[-1], l[-2] if l.size() > 1 else 0.0, l.filter(func(x): return x > 30).size(), d, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6])
func _espera(s: float) -> void:
	await get_tree().create_timer(s).timeout
func _foto(nome: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("user://%s.png" % nome)
	antes = 0   # gravar a imagem demora e não conta
func _ver(certo: bool, o_que: String) -> void:
	_escreve(("certo: " if certo else "FALHOU: ") + o_que)
func _ate(que: Callable) -> void:
	var fim := Time.get_ticks_msec() + 15000
	while not que.call() and Time.get_ticks_msec() < fim: await get_tree().process_frame
## Carrega numa peça do tabuleiro com o rato, sem mexer no cursor do computador.
func _clique(nome: String) -> void:
	for b in j.menus.painel.find_children("*", "Button", true, false):
		if b is Menus.BotaoPeca and b.nome == nome:
			for passo in 3:
				var e: InputEventMouse = InputEventMouseMotion.new() if passo == 0 else InputEventMouseButton.new()
				e.position = get_tree().root.get_final_transform() * (b.position + Vector2(b.size.x / 2, 40))
				e.global_position = e.position
				if passo:
					e.button_index = MOUSE_BUTTON_LEFT
					e.pressed = passo == 1
				Input.parse_input_event(e)
				await get_tree().process_frame
				await get_tree().process_frame
			return  # o menu pode ter mudado, e com ele os botões
func _esc() -> void:
	for baixo in [true, false]:
		var e := InputEventKey.new()
		e.keycode = KEY_ESCAPE
		e.pressed = baixo
		Input.parse_input_event(e)
		await get_tree().process_frame
func _titulo() -> String:
	return j.menus.painel.find_children("*", "Label", true, false)[0].text if j.menus.aberto() else ""
func _no_castelo() -> bool:
	return j.castelo.a_vista and _titulo() == "Maré Brava"
## O menu do castelo: os botões com o rato, o Esc, e o que pesa.
func _castelo() -> void:
	_ver(_no_castelo(), "abre no castelo")
	await _foto("1-menu")
	await _espera(7); await _foto("2-menu-hesita"); await _espera(4); await _foto("3-menu-ralha")
	tempos.clear()
	await _espera(18); _fecha("castelo, um ciclo inteiro")
	for x in [["Aprender", "Aprender"], ["Opções", "Opções"]]:
		await _clique(x[0]); await _espera(1.2)
		_ver(_titulo() == x[1], "a peça %s abre %s" % x)
		await _foto("4-" + x[0].validate_filename().replace("ç", "c").replace("õ", "o"))
		await _esc(); await _espera(0.8)
		_ver(_no_castelo(), "Esc volta ao castelo")
	tempos.clear()
	var m: Environment = j.castelo.ambiente
	for k in ["ssao_enabled", "glow_enabled"]:
		m.set(k, false); await _espera(1); tempos.clear(); await _espera(1.5); _fecha("castelo sem " + k); m.set(k, true)
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED; await _espera(1); tempos.clear(); await _espera(1.5); _fecha("castelo sem suavizar contornos"); get_viewport().msaa_3d = Viewport.MSAA_4X
	await _espera(1); tempos.clear()
	await _clique("Campanha"); await _ate(func() -> bool: return _titulo() == "Campanha"); _fecha("castelo para a campanha (1.a vez)")
	_ver(_titulo() == "Campanha" and not j.castelo.a_vista, "a Caravela abre a campanha"); await _espera(1.2); await _foto("5-campanha")
	tempos.clear(); await _espera(3); _fecha("campanha")
	j.menus.jogar_campanha.emit(); await _ate(func() -> bool: return j.a_jogar); await _espera(2); _fecha("do mapa para a partida")
	_ver(j.a_jogar and j.em_campanha and not get_tree().root.disable_3d, "o mapa dá lugar à partida")
	j._desistir(); await _ate(func() -> bool: return j.menus.mapa.aberto and j.menus.aberto()); await _espera(1.5); _fecha("da partida para o mapa")
	await _esc(); await _ate(_no_castelo); await _espera(1.5); _fecha("campanha para o castelo")
	_ver(_no_castelo(), "Esc volta da campanha ao castelo")
	await _clique("Jogar"); await _ate(func() -> bool: return j.a_jogar); await _espera(2); _fecha("castelo para a partida")
	_ver(j.a_jogar and not j.castelo.a_vista, "o Galo começa a partida"); await _foto("6-partida")
	await _esc(); await _espera(0.5)
	_ver(_titulo() == "Pausa", "Esc faz pausa")
	tempos.clear(); j._menu_inicial(); await _ate(_no_castelo); await _espera(1.5); _fecha("partida para o castelo")
	_ver(_no_castelo(), "e daí volta-se ao castelo"); await _foto("7-menu-outra-vez"); tempos.clear()
## Torres a partir-se, pôr do sol e festa, uma coisa de cada vez, numa partida posta perto do fim.
func _minuto_final(a: int) -> void:
	await j._comecar("bravo")
	if a: Preparacao.trocar(j.arena, a)
	var ia := Adversario.new(j.p, 0, "bravo")
	await _espera(1); tempos.clear()
	for i in 60:
		if i == 10: _fecha("arena %d: de dia, torres inteiras" % a); await _foto("9-arena%d-dia" % a)
		if i in [10, 13]:  # as duas fases de estragos
			for u in j.p.tropas:
				if u.torre: u.vida = minf(u.vida, u.d.vida * (0.5 if i == 10 else 0.24))
		if i == 16: _fecha("arena %d: torres a partir-se" % a); j.p.t = maxf(j.p.t, Partida.DURACAO - 0.1); j.arena.cenario.tarde = 0.7  # o resto da descida vê-se em meio minuto
		for u in j.p.tropas:  # que ninguém ganhe antes de tempo
			if u.torre and i > 13: u.vida = maxf(u.vida, u.d.vida * 0.2)
		await _espera(0.7)
		if not j.a_jogar and not j.p.acabou: j._continuar()
		for k in 21: ia.passo()
	_fecha("arena %d: sol a descer, torres partidas" % a); await _foto("9-arena%d-tarde" % a)
	if a == 3:  # o castelo azul partido fica escuro: duas luzes mais claras, para escolher pela imagem
		var c: Cenario = j.arena.cenario
		for k in [0.5, 1.0]:
			c._iluminar()
			c.sol.light_color = c.sol.light_color.lerp(Color("ffe0c0"), 0.5 * k)
			c.ar.background_energy_multiplier *= 1.0 + 1.8 * k
			c.ar.ambient_light_sky_contribution *= 1.0 + k
			c.ar.ambient_light_energy *= 1.0 + 0.5 * k
			await _espera(2); await _foto("9-arena3-tarde-clara%d" % roundi(k * 2))
		c._iluminar()
	_ver(j.arena.cenario.tarde > 0.9, "o sol chegou abaixo (%.2f)" % j.arena.cenario.tarde)
	for u in j.p.tropas:
		if u.torre and u.lado == 1: u.vida = 0
	await _ate(func() -> bool: return j.arena.festa.a_festejar())
	await _espera(1.2); _fecha("arena %d: festa, começo" % a); await _foto("9-arena%d-festa" % a)
	_ver(j.arena.festa.a_festejar() and not j.menus.aberto(), "a festa vem antes do resultado")
	await _ate(func() -> bool: return j.menus.aberto()); _fecha("arena %d: festa até ao resultado" % a)
	_ver(j.menus.aberto(), "aparece o resultado")
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_escreve("=== abriu %s, som %s, argumentos %s %s" % [ProjectSettings.get_setting("application/config/name"), AudioServer.get_driver_name(), OS.get_cmdline_args(), OS.get_cmdline_user_args()])
	await get_tree().process_frame
	j = get_tree().current_scene
	_escreve("som mudo %s" % j.sons.mudo)
	var prim: bool = j.preparacao._primeira
	while is_instance_valid(j.preparacao) and not j.preparacao.is_queued_for_deletion() and not j.preparacao._tarefas.is_empty(): await get_tree().process_frame
	_fecha("cortina: construir")
	while is_instance_valid(j.preparacao) and not j.preparacao.is_queued_for_deletion():
		if prim and int(Time.get_ticks_msec() / 1000.0) % 5 == 0: _fecha("cortina: placa (1.a vez)")
		await get_tree().process_frame
	_fecha("cortina: placa")
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	await _espera(3); _fecha("menu, primeiros 3 s")
	await _espera(5); _fecha("menu maximos")
	await _castelo()
	j.menus.escolher_baralho(); await _espera(2); _fecha("abrir baralho")
	j.menus.cartas(); await _espera(2); _fecha("abrir cartas")
	j.menus.inicial(); await _espera(1); _fecha("menu")
	for a in [1, 2, 3, 0]:
		var t := Time.get_ticks_msec()
		if a: await j._na_arena(a, j.menus.campanha)
		else: await j._menu_inicial()
		_fecha("troca para a arena %d (%d ms)" % [a, Time.get_ticks_msec() - t])
		await _espera(2); _fecha("arena %d" % a)
	for n in [1, 0, 2, 1, 2]:
		j.qualidade.escolher(n); await _espera(4); _fecha("graficos %s" % Qualidade.NOMES[n])
		await _espera(2); _fecha("   depois"); await _foto("8-graficos-%d" % n)
	await j._comecar("bravo")
	tempos.clear()
	var ia := Adversario.new(j.p, 0, "bravo")
	for i in 40:
		await _espera(1)
		if not j.a_jogar and not j.p.acabou: j._continuar()
		for k in 30: ia.passo()
		if i == 19: _fecha("partida maximos, 20 s")
	_fecha("partida maximos, 40 s")
	for a in [0, 3]: await _minuto_final(a)
	await j._comecar("bravo"); await _espera(2); tempos.clear()
	j.qualidade.baixar(); j.qualidade.baixar(); j.qualidade.baixar(); await _espera(2); _fecha("partida, desce contornos")
	j.qualidade.baixar(); await _espera(3); _fecha("partida, desce para equilibrados")
	for i in 3: j.qualidade.baixar()
	await _espera(3); _fecha("partida, desce para leves")
	j.qualidade.escolher(2)
	j._menu_inicial(); await _espera(6); _fecha("menu final")
	_escreve("=== fim")
	await _espera(4)
	get_tree().quit()
