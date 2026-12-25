extends SceneTree
## Confirma, sem ecrã, que todos os menus se percorrem com as setas e que o Esc volta atrás.
## Corre com: godot --headless --path . -s res://testes/menus.gd
var j: Node
var falhas := 0

func _initialize() -> void:
	Preparacao.imediata = true
	j = load("res://cenas/principal.tscn").instantiate()
	root.add_child(j)
	_correr()

func _ver(certo: bool, o_que: String) -> void:
	print("certo: " if certo else "FALHOU: ", o_que)
	if not certo:
		falhas += 1

## Parte da peça com foco e segue as setas até não haver peças novas.
func _setas(nome: String) -> void:
	await process_frame
	await process_frame
	var inicio := root.gui_get_focus_owner()
	_ver(inicio != null, nome + " abre com uma peça escolhida")
	if inicio == null:
		return
	var vistas := {inicio: true}
	var fila: Array[Control] = [inicio]
	while not fila.is_empty():
		var c: Control = fila.pop_back()
		for lado in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
			var v := c.find_valid_focus_neighbor(lado)
			if v != null and not vistas.has(v):
				vistas[v] = true
				fila.append(v)
	var todas: Array = j.menus.painel.find_children("*", "Control", true, false).filter(func(c: Control) -> bool: return c.focus_mode == Control.FOCUS_ALL)
	var perdidas := todas.filter(func(c: Control) -> bool: return not vistas.has(c))
	_ver(perdidas.is_empty(), "%s: as setas chegam às %d peças" % [nome, todas.size()])
	var ecra := Rect2(0, 0, 1280, 720)
	_ver(todas.all(func(c: Control) -> bool: return ecra.encloses(c.get_global_rect())), nome + " cabe no ecrã")

func _esc() -> void:
	var e := InputEventKey.new()
	e.keycode = KEY_ESCAPE
	e.pressed = true
	j._unhandled_input(e)

func _titulo() -> String:
	return j.menus.painel.find_children("*", "Label", true, false)[0].text.replace("\n", " ") if j.menus.aberto() else ""

func _correr() -> void:
	await process_frame
	var m: Menus = j.menus
	await _setas("menu inicial")
	print("título em ", m.coluna.get_child(0).global_position)
	_esc()
	_ver(_titulo() == "Maré Brava", "Esc no menu inicial não faz nada")
	for x in [["ajuda", m.ajuda], ["opções", m.opcoes.bind(m.inicial)], ["baralho", m.escolher_baralho]]:
		x[1].call()
		await _setas(x[0])
		_esc()
		_ver(_titulo() == "Maré Brava", "Esc volta de " + x[0])
	m.opcoes(m.inicial)
	var vozes: HSlider = m.painel.find_children("*", "HSlider", true, false)[2]
	var volume := vozes.value
	for v in [0.2, 0.4, 0.6, volume]:
		vozes.value = v
	_ver(j.sons._bocas.filter(func(b: AudioStreamPlayer) -> bool: return b.playing).size() == 1, "arrastar o volume das vozes faz ouvir uma fala, sem as amontoar")
	_esc()
	j._comecar("vivo")
	_ver(not m.aberto() and j.a_jogar, "começar fecha o menu")
	_esc()
	await _setas("pausa")
	m.opcoes(m.pausa.bind(j.p))
	_esc()
	_ver(_titulo() == "Pausa" and not j.a_jogar, "Esc nas opções volta à pausa")
	_esc()
	_ver(j.a_jogar and not m.aberto(), "Esc na pausa continua a partida")
	j.p.vencedor = 1
	j.a_jogar = false
	m.final(j.p)
	await _setas("fim")
	_esc()
	_ver(_titulo() == "Maré Brava", "Esc no fim volta ao menu inicial")
	print("falhas: ", falhas)
	quit(1 if falhas > 0 else 0)
