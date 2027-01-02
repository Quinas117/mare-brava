extends SceneTree
## O mapa da campanha: confirma que bate certo com as taças de scripts/campanha.gd, que a caravela anda e que o 3D pára e volta.
## Sem ecrã: godot --headless --path . -s res://testes/mapa.gd
## Com fotografias: xvfb-run -a -s "-screen 0 1280x720x24" godot --path . -s res://testes/mapa.gd -- <pasta>
var j: Node
var falhas := 0
var pasta := ""
const FICHEIRO := "user://campanha_mapa.cfg"

func _initialize() -> void:
	Preparacao.imediata = true
	if not OS.get_cmdline_user_args().is_empty():
		pasta = OS.get_cmdline_user_args()[0]
	j = load("res://cenas/principal.tscn").instantiate()
	root.add_child(j)
	_correr()

func _ver(certo: bool, o_que: String) -> void:
	print("certo: " if certo else "FALHOU: ", o_que)
	if not certo:
		falhas += 1

func _foto(nome: String) -> void:
	if pasta == "":
		return
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%s.png" % [pasta, nome])

func _textos() -> String:
	return " | ".join(j.menus.painel.find_children("*", "Label", true, false).map(func(l: Label) -> String: return l.text))

func _por(tacas: int, recorde: int) -> void:
	j.progresso.recorde = recorde
	j.progresso.tacas = tacas

func _correr() -> void:
	await process_frame
	var c: Campanha = j.progresso
	c.ficheiro = FICHEIRO
	var m: Mapa = j.menus.mapa
	# os marcos do mapa são os da campanha
	var cartas := {}
	for s: Dictionary in MapaDados.SITIOS:
		if Cartas.CARTAS.has(s.id):
			cartas[s.tacas] = s.id
	_ver(cartas.size() == Campanha.PREMIOS.size() and Campanha.PREMIOS.keys().all(func(t: int) -> bool: return cartas.get(t) == Campanha.PREMIOS[t]), "cada carta está nas suas taças")
	var arenas := ["cais", "douro", "serra", "vulcao"].map(func(id: String) -> int: return MapaDados.SITIOS.filter(func(s: Dictionary) -> bool: return s.id == id)[0].tacas)
	_ver(arenas == Campanha.ARENAS, "cada arena está nas suas taças")
	_ver(MapaDados.TROCOS[0].de == 0 and MapaDados.TROCOS[-1].ate == Campanha.META, "o caminho vai do início à meta")
	var salto := 0.0
	for t in range(0, Campanha.META):
		if t != 249:  # às 250 há dois sítios, o Douro e o Porto
			salto = maxf(salto, Mapa.lugar(t).distance_to(Mapa.lugar(t + 1)))
	_ver(salto < 12.0, "a caravela não dá saltos (o maior passo são %.1f pontos)" % salto)
	_ver(not root.disable_3d and not m.visible, "no castelo o mapa não existe")
	# estados
	for x in [[0, 0], [110, 110], [235, 245], [435, 435], [800, 800], [1120, 1120], [1250, 1250]]:
		_por(x[0], x[1])
		j._campanha()
		await process_frame
		_ver(m.visible and root.disable_3d, "às %d taças vê-se o mapa e o 3D está parado" % x[0])
		var certos := MapaDados.SITIOS.all(func(s: Dictionary) -> bool: return m.ganho(s) == (c.recorde >= s.tacas) and m.seguinte(s) == (c.proximo() > 0 and c.proximo() == s.tacas))
		_ver(certos, "às %d taças: o que está ganho e o que vem a seguir" % x[0])
		_ver(j.menus.coluna.get_combined_minimum_size().y <= 232 and j.menus.coluna.get_combined_minimum_size().x <= 246, "às %d taças o texto cabe no papel (%s): %s" % [x[0], j.menus.coluna.get_combined_minimum_size(), _textos()])
		await _foto("campanha_%d" % x[0])
	# o nome de cada sítio, ao passar com o rato
	_por(435, 435)
	j._campanha()
	for s: Dictionary in MapaDados.SITIOS:
		if m._get_tooltip(s.letreiro) != m.descrever(s):
			_ver(false, "o rato no letreiro de %s diz: %s" % [s.id, m._get_tooltip(s.letreiro)])
	_ver(m._get_tooltip(Vector2(640, 20)) == "", "fora dos sítios não diz nada")
	# a viagem depois de ganhar
	_por(530, 530)
	j._comecar_campanha()
	_ver(not m.visible and not root.disable_3d, "a partida começa com o 3D de volta")
	j.p.vencedor = 0
	j._final()
	await process_frame
	_ver(m.vistas == 530.0 and not m.ganho(_sitio("varina")), "no fim, a caravela parte de onde estava")
	_ver(j.menus.coluna.get_combined_minimum_size().y <= 232, "ganhar cabe no papel (%s): %s" % [j.menus.coluna.get_combined_minimum_size(), _textos()])
	await create_timer(1.5).timeout
	await _foto("ganhar_a_meio")
	await create_timer(2.0).timeout
	_ver(m.vistas == 560.0 and m.ganho(_sitio("varina")), "e chega às 560, com a Varina acesa")
	await _foto("ganhar_no_fim")
	j.menus._primeiro.pressed.emit()
	_ver(m.visible, "a carta nova aparece por cima do mapa")
	await _foto("carta_nova")
	_por(560, 560)
	j._comecar_campanha()
	j.p.vencedor = 1
	j._final()
	await create_timer(3.5).timeout
	_ver(m.vistas == 545.0 and m.ganho(_sitio("varina")), "perder leva-a para trás, mas a carta fica")
	await _foto("perder")
	j._menu_inicial()
	_ver(not m.visible and not root.disable_3d, "ao voltar ao castelo o mapa vai-se embora")
	# com cortina, como no jogo
	Preparacao.imediata = false
	m.mostrar(c)
	await create_timer(0.1).timeout
	m.esconder()
	await create_timer(0.8).timeout
	_ver(not m.visible and not root.disable_3d, "abrir e fechar depressa não deixa o 3D parado")
	m.mostrar(c)
	await create_timer(0.6).timeout
	_ver(m.modulate.a == 1.0 and root.disable_3d, "com a cortina, o 3D só pára com o mapa todo à vista")
	m.esconder()
	await create_timer(0.8).timeout
	_ver(not m.visible and not root.disable_3d, "e volta quando ele se fecha")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(FICHEIRO))
	print("falhas: ", falhas)
	quit(1 if falhas > 0 else 0)

func _sitio(id: String) -> Dictionary:
	return MapaDados.SITIOS.filter(func(s: Dictionary) -> bool: return s.id == id)[0]
