extends Node
## Liga tudo: menus, rato e teclado, e o relógio da partida.

var p: Partida
var ia: Adversario
var nivel := "calmo"
var a_jogar := false
var resto := 0.0
var premida := Vector2.ZERO
var arrasta := false
var preparacao := Preparacao.new()
var qualidade := Qualidade.new()
var painel: Control
var baralho: Array = Baralhos.ler()
var tema := Theme.new()
var titulo: Font = preload("res://fontes/titulo.woff2")
var letra: Font = preload("res://fontes/texto.woff2")

@onready var sons: Sons = $Sons
@onready var arena: Arena = $Arena
@onready var mao := $Interface/Mao

func _ready() -> void:
	tema.default_font = letra
	tema.default_font_size = 24
	for estado in ["normal", "hover", "pressed", "focus"]:
		var s := StyleBoxFlat.new()
		s.bg_color = {"normal": Desenho.COBALTO, "hover": Desenho.EQUIPA[0], "pressed": Desenho.FUNDO, "focus": Color.TRANSPARENT}[estado]
		s.set_content_margin_all(12)
		s.set_corner_radius_all(6)
		if estado != "focus":  # rebordo de peça vidrada
			s.border_width_bottom = 5 if estado != "pressed" else 0
			s.border_color = s.bg_color.darkened(0.45)
		if estado == "focus":
			s.set_border_width_all(4)
			s.border_color = Desenho.OCRE
		tema.set_stylebox(estado, "Button", s)
	var parado := StyleBoxFlat.new()
	parado.bg_color = Desenho.PEDRA
	parado.set_content_margin_all(12)
	parado.set_corner_radius_all(6)
	tema.set_stylebox("disabled", "Button", parado)
	tema.set_color("font_disabled_color", "Button", Desenho.VIDRADO)
	for c in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color"]:
		tema.set_color(c, "Button", Desenho.VIDRADO)
	tema.set_color("font_color", "Label", Desenho.FUNDO)
	p = Partida.new(1, [Cartas.BARALHO, Cartas.BARALHO])
	arena.p = p
	$Interface/Barras.arena = arena
	var opcoes := ConfigFile.new()
	if opcoes.load(Sons.FICHEIRO) == OK and bool(opcoes.get_value("ecra", "inteiro", false)):
		_por_ecra_inteiro(true)
	add_child(qualidade)
	qualidade.montar(arena.cenario)
	qualidade.rotulo.add_theme_font_override("font", letra)
	$Interface.add_child(qualidade.rotulo)
	qualidade.baixou.connect(func(): mao.avisar("Baixei os gráficos para correr fluido"))
	_menu_inicial()
	if DisplayServer.get_name() != "headless":
		add_child(preparacao)
		preparacao.montar(arena, letra)

func _abrir(cabeca: String, textos: Array, botoes: Array, a_esquerda := false) -> void:
	_fechar()
	painel = Moldura.new()
	painel.theme = tema
	painel.custom_minimum_size.x = 560
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 9)
	painel.add_child(v)
	var h := Label.new()
	h.text = cabeca
	h.add_theme_font_override("font", titulo)
	h.add_theme_font_size_override("font_size", 46)
	h.add_theme_color_override("font_color", Desenho.COBALTO)
	v.add_child(h)
	for x in textos:
		var l := Label.new()
		l.text = x
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.add_theme_font_size_override("font_size", 20)
		l.custom_minimum_size.x = 490
		v.add_child(l)
	var linha: HBoxContainer = null
	for b in botoes:
		var bt := Button.new()
		bt.text = b[0]
		bt.pressed.connect(sons.tocar.bind("clique"))
		bt.pressed.connect(b[1])
		if b.size() < 3:
			v.add_child(bt)
			continue
		if linha == null:  # os botões secundários ficam lado a lado
			linha = HBoxContainer.new()
			linha.add_theme_constant_override("separation", 9)
			v.add_child(linha)
		bt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		linha.add_child(bt)
	$Menus.add_child(painel)
	painel.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT if a_esquerda else Control.PRESET_CENTER)
	if a_esquerda:
		painel.position.x = 36
	painel.grow_horizontal = Control.GROW_DIRECTION_END if a_esquerda else Control.GROW_DIRECTION_BOTH
	painel.grow_vertical = Control.GROW_DIRECTION_BOTH
	(v.get_child(1 + textos.size()) as Button).grab_focus()

func _fechar() -> void:
	if painel != null:
		painel.queue_free()
		painel = null

func _menu_inicial() -> void:
	a_jogar = false
	qualidade.relatar()
	mao.p = null
	sons.musica("menu")
	p = Partida.new(1, [Cartas.BARALHO, Cartas.BARALHO])
	arena.limpar()
	arena.p = p
	mao.queue_redraw()
	arena.carta = ""
	$Interface/Barras.visiveis = false
	arena.cenario.enquadrar(true)
	_montra()
	_abrir("Maré Brava", [
		"Duelo de torres à beira-rio, entre azulejos e telhados.",
		"Versão " + str(ProjectSettings.get_setting("application/config/version")),
	], [
		["Jogar com mar calmo (fácil)", _comecar.bind("calmo")],
		["Jogar com mar vivo (médio)", _comecar.bind("vivo")],
		["Jogar com mar bravo (difícil)", _comecar.bind("bravo")],
		["Como se joga", _menu_ajuda],
		["Baralho", _menu_baralho, true],
		["Opções", _menu_opcoes.bind(_menu_inicial), true],
		["Sair", get_tree().quit, true],
	], true)

## Algumas figuras em pose, ao lado do menu.
func _montra() -> void:
	for x in [["adamastor", 0, 22.2, 6.6, -75], ["craque", 0, 19.6, 10.6, -65], ["padeira", 1, 23.6, 10.9, -110], ["galo", 0, 21.5, 12.2, -60], ["viriato", 1, 25.2, 8.2, -115], ["fadista", 0, 18.6, 7.6, -65]]:
		var u := p._nova(x[0], Cartas.CARTAS[x[0]], x[1], Vector2(x[2], x[3]))
		u.pose = deg_to_rad(x[4])

func _menu_ajuda() -> void:
	_abrir("Como se joga", [
		"Derruba o castelo do adversário ou acaba com mais torres derrubadas. São 3 minutos, mais minuto e meio com energia a dobrar.",
		"Arrasta uma carta para o teu lado do campo, ou carrega nela e depois no sítio. As tropas atacam sozinhas.",
		"O castelo só começa a defender depois de cair uma das guaritas.",
		"Na maré baixa abre-se um banco de areia a meio do rio.",
		"Se houver empate no fim, perde quem tiver a torre com menos vida.",
		"Teclas: 1 a 4 escolhem cartas, Esc faz pausa, M corta o som e F11 põe em ecrã inteiro.",
	], [["Voltar", _menu_inicial]])

func _menu_baralho() -> void:
	_fechar()
	var e := EscolhaBaralho.new()
	e.theme = tema
	e.montar(baralho, mao.retratos)
	e.guardado.connect(func(novo: Array):
		baralho = novo
		Baralhos.guardar(novo)
		_menu_inicial())
	e.cancelado.connect(_menu_inicial)
	painel = e
	$Menus.add_child(e)

func _comecar(qual: String) -> void:
	_fechar()
	nivel = qual
	var sorte := RandomNumberGenerator.new()
	sorte.randomize()
	p = Partida.new(randi(), [baralho, Adversario.baralho(sorte)], [1.0, Adversario.NIVEIS[qual].ganho])
	ia = Adversario.new(p, 1, qual)
	arena.p = p
	arena.limpar()
	mao.p = p
	$Interface/Barras.visiveis = true
	arena.cenario.enquadrar(false)
	_escolher(-1)
	resto = 0.0
	sons.musica("partida")
	a_jogar = true

func _pausa() -> void:
	a_jogar = false
	_abrir("Pausa", [], [["Continuar", _continuar], ["Recomeçar", func(): _comecar(nivel)], ["Opções", _menu_opcoes.bind(_pausa)], ["Menu inicial", _menu_inicial]])

func _menu_opcoes(voltar: Callable) -> void:
	_abrir("Opções", [], [["Voltar", func():
		sons.guardar()
		voltar.call()]])
	var v: VBoxContainer = painel.get_child(0)
	var lugar := 1
	for x in [["Música", "Musica"], ["Efeitos", "Efeitos"]]:
		var l := Label.new()
		l.text = x[0]
		var s := HSlider.new()
		s.max_value = 1.0
		s.step = 0.05
		s.value = sons.volume[x[1]]
		s.custom_minimum_size = Vector2(490, 36)
		s.value_changed.connect(func(valor: float):
			sons.mudar(x[1], valor)
			if x[1] == "Efeitos":
				sons.tocar("remate"))
		for n in [l, s]:
			v.add_child(n)
			v.move_child(n, lugar)
			lugar += 1
	var c := CheckButton.new()
	c.text = "Sem som (tecla M)"
	c.button_pressed = sons.mudo
	c.add_theme_color_override("font_color", Desenho.VIDRADO)
	c.toggled.connect(sons.calar)
	v.add_child(c)
	v.move_child(c, lugar)
	var g := Button.new()
	g.text = "Gráficos: " + Qualidade.NOMES[qualidade.nivel]
	g.pressed.connect(func():
		qualidade.escolher((qualidade.nivel + 1) % 3)
		g.text = "Gráficos: " + Qualidade.NOMES[qualidade.nivel])
	v.add_child(g)
	v.move_child(g, lugar)
	var h := CheckButton.new()
	h.text = "Mostrar imagens por segundo"
	h.button_pressed = qualidade.mostrar
	h.add_theme_color_override("font_color", Desenho.VIDRADO)
	h.toggled.connect(qualidade.por_contador)
	v.add_child(h)
	v.move_child(h, lugar + 1)
	var placa := Label.new()
	placa.text = "Placa gráfica: " + qualidade.placa()
	placa.add_theme_font_size_override("font_size", 16)
	v.add_child(placa)
	v.move_child(placa, lugar + 2)
	var f := CheckButton.new()
	f.text = "Ecrã inteiro (tecla F11)"
	f.button_pressed = _ecra_inteiro()
	f.add_theme_color_override("font_color", Desenho.VIDRADO)
	f.toggled.connect(_por_ecra_inteiro)
	v.add_child(f)
	v.move_child(f, lugar + 3)

func _ecra_inteiro() -> bool:
	return get_window().mode == Window.MODE_FULLSCREEN

func _por_ecra_inteiro(sim: bool) -> void:
	get_window().mode = Window.MODE_FULLSCREEN if sim else Window.MODE_WINDOWED
	var f := ConfigFile.new()
	f.load(Sons.FICHEIRO)  # se ainda não existir, começa vazio
	f.set_value("ecra", "inteiro", sim)
	f.save(Sons.FICHEIRO)

## Faz pausa se o jogador mudar para outra janela.
func _notification(que: int) -> void:
	if que == NOTIFICATION_APPLICATION_FOCUS_OUT and a_jogar:
		_pausa()

func _continuar() -> void:
	_fechar()
	a_jogar = true

func _final() -> void:
	a_jogar = false
	qualidade.relatar()
	var cabeca: String = {0: "Ganhaste!", 1: "Perdeste", -1: "Empate"}[p.vencedor]
	sons.tocar("vitoria" if p.vencedor == 0 else "derrota")
	sons.musica("menu")
	var linhas := ["Torres derrubadas: tu %d, bot %d." % [p.pontos(0), p.pontos(1)]]
	if p.motivo == "vida":
		linhas.append("Decidiu a torre mais fraca: a tua com %d de vida, a do bot com %d." % [ceili(p.mais_fraca(0)), ceili(p.mais_fraca(1))])
	_abrir(cabeca, linhas,
		[["Jogar outra vez", func(): _comecar(nivel)], ["Menu inicial", _menu_inicial]])

func _process(dt: float) -> void:
	qualidade.a_medir = a_jogar
	if a_jogar:
		resto += minf(dt, 0.1)
		while resto >= Partida.PASSO and not p.acabou:
			resto -= Partida.PASSO
			ia.passo()
			p.passo()
			_ouvir()
		arena.fracao = clampf(resto / Partida.PASSO, 0, 1)
		if p.acabou:
			_escolher(-1)
			_final()
	arena.rato = get_viewport().get_mouse_position()
	if a_jogar or p.acabou or mao.p == null:
		arena.avancar(dt)
	mao.avancar(dt)

func _ouvir() -> void:
	for e in p.eventos:
		arena.acontecer(e)
		sons.acontecer(e)
		match e.tipo:
			"mare": mao.avisar("A maré baixou: há passagem ao meio" if e.baixa else "A maré subiu: o meio fechou")
			"prolongamento":
				mao.avisar("Minuto e meio final: energia a dobrar")
				sons.musica("final")
			"acordar": mao.avisar("O teu castelo entrou na defesa" if e.lado == 0 else "O castelo inimigo entrou na defesa")
	p.eventos.clear()

func _escolher(i: int) -> void:
	mao.escolhida = i
	arena.carta = p.mao[0][i] if i >= 0 else ""

func _largar(q: Vector2) -> void:
	var i: int = mao.escolhida
	var onde := arena.casa(q)
	if i < 0 or not Rect2(0, 0, Partida.L, Partida.A).has_point(onde):
		return
	if p.energia[0] < Cartas.CARTAS[p.mao[0][i]].custo:
		sons.tocar("erro")
		mao.avisar("Ainda não tens energia que chegue")
	elif p.jogar(0, i, onde):
		_escolher(-1)
	else:
		sons.tocar("erro")
		mao.avisar("Aí não podes pôr essa carta")

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo:
		if e.keycode == KEY_F11:
			_por_ecra_inteiro(not _ecra_inteiro())
		elif e.keycode == KEY_M:
			sons.calar(not sons.mudo)
			mao.avisar("Sem som" if sons.mudo else "Som ligado")
		elif e.keycode == KEY_ESCAPE:
			if a_jogar:
				_pausa()
			elif painel != null and mao.p != null and not p.acabou:
				sons.guardar()
				_continuar()
			elif painel is EscolhaBaralho:
				_menu_inicial()
		elif a_jogar and e.keycode >= KEY_1 and e.keycode < KEY_1 + p.mao[0].size():
			_escolher(e.keycode - KEY_1)
	if not a_jogar or not (e is InputEventMouseButton):
		return
	if e.button_index == MOUSE_BUTTON_RIGHT and e.pressed:
		_escolher(-1)
	elif e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed:
			var i: int = mao.carta_em(e.position)
			arrasta = i >= 0
			premida = e.position
			if i >= 0:
				_escolher(i)
			else:
				_largar(e.position)
		elif arrasta and e.position.distance_to(premida) > 12:
			arrasta = false
			_largar(e.position)
