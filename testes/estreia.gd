extends SceneTree
## Abre o jogo como da primeira vez: tem de vir a apresentação, a lição e o fim, e só depois o menu. Não volta a aparecer sozinha.
## Precisa de ecrã. Usa as opções do jogador, por isso correr com outra pasta de dados:
## XDG_DATA_HOME=/tmp/estreia godot --fixed-fps 10 --resolution 320x180 --path . -s res://testes/estreia.gd
var j: Node
var falhas := 0
var n := 0

func _initialize() -> void:
	RenderingServer.render_loop_enabled = false  # só conta a ordem das coisas; precisa de --fixed-fps
	DirAccess.remove_absolute(ProjectSettings.globalize_path(Sons.FICHEIRO))
	root.disable_3d = true
	_correr()

func _ver(certo: bool, o_que: String) -> void:
	print("certo: " if certo else "FALHOU: ", o_que)
	if not certo:
		falhas += 1

func _ate(que: Callable, limite: int) -> int:
	var de := n
	while not que.call() and n - de < limite:
		await process_frame
		n += 1
	return n - de

func _abrir() -> void:
	j = load("res://cenas/principal.tscn").instantiate()
	root.add_child(j)
	await _ate(func() -> bool: return not is_instance_valid(j.preparacao) or j.preparacao.is_queued_for_deletion(), 3000)

func _esc() -> void:
	var e := InputEventKey.new()
	e.keycode = KEY_ESCAPE
	e.pressed = true
	j._unhandled_input(e)

func _correr() -> void:
	await _abrir()
	_ver(j.filme != null and not j.menus.aberto(), "da primeira vez abre com a apresentação")
	var dura := await _ate(func() -> bool: return j.filme == null, 600)
	await process_frame
	await process_frame
	_ver(j.licao != null and j.a_jogar and j.balao.visible, "a apresentação dura %.1f s e segue-se a lição" % (dura / 10.0))
	j.p.torres(1)[2].vida = 0.0
	j.licao.parada = false
	j.licao._ir("cerco", 5)
	await _ate(func() -> bool: return j.filme != null, 100)
	_ver(j.filme != null and j.licao == null, "cai o castelo e vem o fim")
	dura = await _ate(func() -> bool: return j.filme == null, 300)
	_ver(j.menus.aberto() and j.arena.cenario.plano.is_empty(), "o fim dura %.1f s e abre o cartão" % (dura / 10.0))
	j.menus._primeiro.pressed.emit()
	_ver(j.a_jogar and j.licao == null and not j.p.licao, "Jogar começa uma partida normal")
	j._menu_inicial()
	j.menus.aprender()
	j.menus.ver_apresentacao.emit()
	await _ate(func() -> bool: return j.filme != null, 100)
	_esc()
	_ver(j.filme == null and j.licao != null, "Esc salta a apresentação")
	_esc()
	_ver(j.menus.aberto() and not j.a_jogar, "Esc na lição faz pausa")
	_esc()
	_ver(j.a_jogar and j.licao != null, "e volta a ela")
	j.sair_licao.pressed.emit()
	await _ate(func() -> bool: return j.menus.aberto(), 100)  # o castelo aparece por trás da água
	_ver(j.licao == null and j.menus.aberto(), "Sair da lição leva ao menu")
	j.free()
	await _abrir()
	_ver(j.filme == null and j.menus.aberto(), "da segunda vez abre no menu")
	print("falhas: ", falhas)
	quit(1 if falhas > 0 else 0)
