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
	_ver(perdidas.is_empty(), "%s: as setas chegam às %d peças%s" % [nome, todas.size(), "" if perdidas.is_empty() else ", menos " + str(perdidas.map(func(c: Control) -> String: return c.accessibility_name + (c.text if c is Button else "") + str(c.get_global_rect())))])
	var ecra := Rect2(0, 0, 1280, 720)
	_ver(todas.all(func(c: Control) -> bool: return ecra.encloses(c.get_global_rect())), nome + " cabe no ecrã")

func _esc() -> void:
	var e := InputEventKey.new()
	e.keycode = KEY_ESCAPE
	e.pressed = true
	j._unhandled_input(e)

func _titulo() -> String:
	return j.menus.painel.find_children("*", "Label", true, false)[0].text.replace("\n", " ") if j.menus.aberto() else ""

## O caminho todo da campanha, com um ficheiro à parte para não mexer no progresso do jogador.
func _campanha(m: Menus) -> void:
	var onde := "user://campanha_menus.cfg"
	var c: Campanha = j.progresso
	c.ficheiro = onde
	c.recorde = 230
	c.tacas = 230
	c.baralho = Cartas.BARALHO.duplicate()
	j._campanha()
	await _setas("campanha")
	_ver(_titulo() == "Campanha" and j.arena.cenario.arena == 0, "a campanha abre na primeira arena")
	m.escolher_baralho_campanha()
	await _setas("baralho da campanha")
	var e: EscolhaBaralho = m.painel.get_meta("escolha")
	e._cartas.francesinha.pressed.emit()
	e._cartas.craque.pressed.emit()
	_ver(not c.baralho.has("francesinha"), "uma carta por ganhar não entra no baralho")
	e._cartas.sardinhas.pressed.emit()
	_ver(c.baralho.has("sardinhas") and not is_same(m.baralho, c.baralho), "uma carta ganha entra, só no baralho da campanha")
	_esc()
	_ver(_titulo() == "Campanha", "Esc volta do baralho à campanha")
	j._comecar_campanha()
	_ver(j.a_jogar and j.em_campanha and j.nivel == "vivo", "a partida da campanha começa com o bot da altura")
	_esc()
	await _setas("pausa da campanha")
	j.menus.desistir.emit()
	_ver(c.tacas == 215 and _titulo() == "Campanha", "desistir tira 15 taças")
	c.tacas = 230
	j._comecar_campanha()
	j.p.vencedor = 0
	j._final()
	await _setas("fim na campanha")
	_ver(c.tacas == 260, "ganhar dá 30 taças")
	var vistos := []
	for i in 3:
		m._primeiro.pressed.emit()
		await _setas("novidade %d" % (i + 1))
		vistos.append(m.painel.find_children("*", "Label", true, false)[0].text)
	_ver(vistos == ["Subiste de arena", "Carta nova", "Campanha"] and j.arena.cenario.arena == 1, "às 250 mostra a arena nova, a carta nova e volta à campanha")
	_esc()
	_ver(_titulo() == "Maré Brava" and j.arena.cenario.arena == 0, "Esc volta ao menu, na arena de sempre")
	j._comecar("calmo")
	j.p.vencedor = 0
	j._final()
	_ver(c.tacas == 260 and not j.em_campanha, "a partida normal não mexe nas taças")
	for subida in [[740, 2], [990, 3]]:
		c.tacas = subida[0]
		c.recorde = subida[0]
		j._campanha()
		j._comecar_campanha()
		j.p.vencedor = 0
		j._final()
		await _setas("fim às %d" % c.tacas)
		m._primeiro.pressed.emit()
		await _setas("subida à arena %d" % (subida[1] + 1))
		var letras: Array = m.painel.find_children("*", "Label", true, false).map(func(l: Label) -> String: return l.text)
		_ver(letras.has("Arena %d" % (subida[1] + 1)) and letras.has(Arenas.DADOS[subida[1]].nome) and j.arena.cenario.arena == subida[1], "às %d mostra %s" % [Campanha.ARENAS[subida[1]], Arenas.DADOS[subida[1]].nome])
		_ver(j.sons._ar.get_meta("nome") == Arenas.DADOS[subida[1]].som, "e ouve-se o ambiente dela")
		m._primeiro.pressed.emit()
		await _setas("campanha na arena %d" % (subida[1] + 1))
	c.tacas = 1240
	c.recorde = 1240
	j._campanha()
	j._comecar_campanha()
	j.p.vencedor = 0
	j._final()
	m._primeiro.pressed.emit()
	await _setas("meta")
	_ver(_titulo() == "1250 taças!" and c.completa(), "às 1250 aparece o aviso da arena que aí vem")
	m._primeiro.pressed.emit()
	await _setas("campanha completa")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(onde))

func _correr() -> void:
	await process_frame
	var m: Menus = j.menus
	await _setas("menu inicial")
	print("título em ", m.coluna.get_child(0).global_position)
	_esc()
	_ver(_titulo() == "Maré Brava", "Esc no menu inicial não faz nada")
	for x in [["aprender", m.aprender], ["opções", m.opcoes.bind(m.inicial)], ["baralho", m.escolher_baralho]]:
		x[1].call()
		await _setas(x[0])
		_esc()
		_ver(_titulo() == "Maré Brava", "Esc volta de " + x[0])
	m.cartas()
	await _setas("as cartas")
	_esc()
	_ver(_titulo() == "Aprender", "Esc volta das cartas a Aprender")
	_esc()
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
	await _campanha(m)
	print("falhas: ", falhas)
	quit(1 if falhas > 0 else 0)
