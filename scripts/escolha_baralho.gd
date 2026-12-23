class_name EscolhaBaralho
extends PanelContainer
## Ecrã com as 12 cartas. Carregar numa carta põe-na ou tira-a do baralho.

signal guardado(baralho: Array)
signal cancelado

var escolhidas: Array = []
var _botoes := {}
var _conta: Label
var _detalhe: Label
var _guardar: Button
const TITULO := preload("res://fontes/titulo.woff2")

func _estilo(fundo: Color, borda: Color, grossura: int) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = fundo
	s.border_color = borda
	s.set_border_width_all(grossura)
	return s

func montar(atual: Array, retratos: Dictionary) -> void:
	escolhidas = atual.duplicate()
	var s := _estilo(Desenho.VIDRADO, Desenho.OCRE, 6)
	s.set_content_margin_all(22)
	add_theme_stylebox_override("panel", s)
	set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	grow_horizontal = Control.GROW_DIRECTION_BOTH
	grow_vertical = Control.GROW_DIRECTION_BOTH
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	add_child(v)
	var topo := HBoxContainer.new()
	v.add_child(topo)
	var t := Label.new()
	t.text = "O teu baralho"
	t.add_theme_font_override("font", TITULO)
	t.add_theme_font_size_override("font_size", 40)
	t.add_theme_color_override("font_color", Desenho.COBALTO)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	topo.add_child(t)
	_conta = Label.new()
	topo.add_child(_conta)
	var grelha := GridContainer.new()
	grelha.columns = 6
	grelha.add_theme_constant_override("h_separation", 12)
	grelha.add_theme_constant_override("v_separation", 12)
	v.add_child(grelha)
	for id in Cartas.CARTAS:
		grelha.add_child(_carta(id, retratos[id]))
	_detalhe = Label.new()
	_detalhe.custom_minimum_size = Vector2(1000, 56)
	_detalhe.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_detalhe.add_theme_font_size_override("font_size", 21)
	v.add_child(_detalhe)
	var fundo := HBoxContainer.new()
	fundo.add_theme_constant_override("separation", 12)
	v.add_child(fundo)
	_guardar = Button.new()
	_guardar.text = "Guardar baralho"
	_guardar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_guardar.pressed.connect(func(): guardado.emit(escolhidas))
	fundo.add_child(_guardar)
	var voltar := Button.new()
	voltar.text = "Voltar sem guardar"
	voltar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	voltar.pressed.connect(func(): cancelado.emit())
	fundo.add_child(voltar)
	_atualizar()
	_mostrar(Cartas.CARTAS.keys()[0])

func _ready() -> void:
	_botoes.values()[0].grab_focus()

func _carta(id: String, retrato: Texture2D) -> Button:
	var d: Dictionary = Cartas.CARTAS[id]
	var b := Button.new()
	b.custom_minimum_size = Vector2(158, 172)
	b.pressed.connect(_trocar.bind(id))
	b.mouse_entered.connect(_mostrar.bind(id))
	b.focus_entered.connect(_mostrar.bind(id))
	var img := TextureRect.new()
	img.texture = retrato
	img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	img.position = Vector2(17, 8)
	img.size = Vector2(124, 124)
	img.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(img)
	var nome := Label.new()
	nome.text = d.nome
	nome.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	nome.position = Vector2(0, 134)
	nome.size = Vector2(158, 32)
	nome.add_theme_font_size_override("font_size", 21)
	b.add_child(nome)
	var custo := Label.new()
	custo.text = str(d.custo)
	custo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	custo.position = Vector2(8, 8)
	custo.size = Vector2(34, 34)
	custo.add_theme_font_override("font", TITULO)
	custo.add_theme_font_size_override("font_size", 24)
	custo.add_theme_stylebox_override("normal", _estilo(Desenho.OCRE, Desenho.FUNDO, 2))
	b.add_child(custo)
	_botoes[id] = b
	return b

func _trocar(id: String) -> void:
	if escolhidas.has(id):
		escolhidas.erase(id)
	elif escolhidas.size() < Cartas.TAMANHO_BARALHO:
		escolhidas.append(id)
	else:
		_detalhe.text = "Já tens %d cartas. Tira uma para poderes juntar esta." % Cartas.TAMANHO_BARALHO
		return
	_atualizar()
	_mostrar(id)

func _mostrar(id: String) -> void:
	var d: Dictionary = Cartas.CARTAS[id]
	_detalhe.text = "%s: %s" % [d.nome, d.texto]

func _atualizar() -> void:
	var soma := 0.0
	for id in escolhidas:
		soma += Cartas.CARTAS[id].custo
	_conta.text = "%d de %d cartas, custo médio %s" % [escolhidas.size(), Cartas.TAMANHO_BARALHO, ("%.1f" % (soma / maxi(1, escolhidas.size()))).replace(".", ",")]
	_guardar.disabled = escolhidas.size() != Cartas.TAMANHO_BARALHO
	for id in _botoes:
		var dentro: bool = escolhidas.has(id)
		var b: Button = _botoes[id]
		b.modulate = Color.WHITE if dentro else Color(1, 1, 1, 0.5)
		var s := _estilo(Color("d5e4f4") if dentro else Color("dfe3e6"), Desenho.COBALTO if dentro else Desenho.PEDRA, 5 if dentro else 2)
		for estado in ["normal", "hover", "pressed"]:
			b.add_theme_stylebox_override(estado, s)
