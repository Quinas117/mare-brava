class_name VerCartas
extends Control
## Página com as cartas todas: carrega-se numa para ver o que faz e ouvir o que diz.

const TOPO := Vector2(64, 92)
const PASSO := Vector2(115.5, 138)
const POR_FILA := 10
const ESCALA := 0.85
var _cartas := {}
var _vista := ""
var _nome := Label.new()
var _texto := Label.new()
var _factos := Label.new()

func montar(retratos: Dictionary, sons: Sons) -> void:
	texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var t := Label.new()
	t.text = "As cartas"
	t.position = Vector2(64, 14)
	t.add_theme_font_override("font", CartaMenu.TITULO)
	t.add_theme_font_size_override("font_size", 46)
	add_child(t)
	for l: Array in [[_nome, Vector2(64, 420), 40], [_factos, Vector2(64, 478), 20], [_texto, Vector2(64, 512), 25]]:
		l[0].position = l[1]
		l[0].size = Vector2(1130, 40)
		l[0].autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l[0].add_theme_font_size_override("font_size", l[2])
		add_child(l[0])
	_nome.add_theme_font_override("font", CartaMenu.TITULO)
	_factos.add_theme_color_override("font_color", Desenho.ESPUMA)
	var ids := Cartas.CARTAS.keys()
	for i in ids.size():
		var id: String = ids[i]
		var c := CartaMenu.new(id, retratos)
		c.scale = Vector2.ONE * ESCALA
		c.position = TOPO + Vector2(i % POR_FILA, i / POR_FILA) * PASSO - CartaMenu.TAMANHO * (1.0 - ESCALA) / 2
		c.mouse_entered.connect(_mostrar.bind(id))
		c.focus_entered.connect(_mostrar.bind(id))
		c.pressed.connect(sons.falar.bind(id))
		add_child(c)
		_cartas[id] = c
	_mostrar(ids[0])

func focar() -> void:
	_cartas.values()[0].grab_focus()

func _mostrar(id: String) -> void:
	if id == _vista:
		return
	_vista = id
	var d: Dictionary = Cartas.CARTAS[id]
	_nome.text = d.nome
	_texto.text = d.texto
	var partes := ["Custa %d de energia" % d.custo]
	for f in EscolhaBaralho._numeros(d):
		partes.append("%s %s" % [f[0], (f[1] as String).to_lower()])
	_factos.text = "   ·   ".join(partes)
