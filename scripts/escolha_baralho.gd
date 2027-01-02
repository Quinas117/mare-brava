class_name EscolhaBaralho
extends Control
## Ecrã do baralho: 8 cartas dentro, as outras de fora. Carrega numa de cada lado e elas trocam de lugar.

signal mudou(baralho: Array)

const COLUNA := 652.0
const ESCALA := 0.9
const PASSO := Vector2(142, 146)
const ESCALA_FORA := 0.7      # as de fora são mais e cabem seis por fila
const PASSO_FORA := Vector2(95, 112)
const TOPO := [66.0, 404.0]   # primeira fila do baralho e das cartas de fora

var escolhidas: Array = []
var fora: Array = []
var _cartas := {}
var _trancadas := {}  # na campanha: cartas por ganhar e as taças de cada uma
var _pegada := ""
var _vista := ""
var _retratos := {}
var _quadro: Texture2D  # o cenário grande da carta que se vê; os feitiços não o têm
var _media := Label.new()
var _aviso := Label.new()
var _nome := Label.new()
var _texto := Label.new()
var _factos := GridContainer.new()

func montar(atual: Array, retratos: Dictionary, trancadas := {}) -> void:
	_trancadas = trancadas
	escolhidas = atual.duplicate()
	fora = Cartas.CARTAS.keys().filter(func(id: String) -> bool: return not escolhidas.has(id) and not trancadas.has(id))
	fora.append_array(trancadas.keys())
	_retratos = retratos
	texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_rotulo("O teu baralho", Vector2(COLUNA, 14), 34, true)
	_media.position = Vector2(COLUNA + 312, 26)
	_media.size = Vector2(240, 28)
	_media.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_media.add_theme_font_size_override("font_size", 19)
	add_child(_media)
	_rotulo("De fora", Vector2(COLUNA, 362), 24, true)
	_aviso.position = Vector2(COLUNA + 112, 367)
	_aviso.size = Vector2(440, 28)
	_aviso.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_aviso.add_theme_font_size_override("font_size", 18)
	add_child(_aviso)
	_nome.position = Vector2(64, 356)
	_nome.add_theme_font_override("font", CartaMenu.TITULO)
	_nome.add_theme_font_size_override("font_size", 46)
	add_child(_nome)
	_texto.position = Vector2(64, 418)
	_texto.size = Vector2(500, 84)
	_texto.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_texto.add_theme_font_size_override("font_size", 21)
	add_child(_texto)
	_factos.position = Vector2(64, 500)
	_factos.columns = 4
	_factos.add_theme_constant_override("h_separation", 26)
	_factos.add_theme_constant_override("v_separation", 0)
	add_child(_factos)
	for id in escolhidas + fora:
		var c := CartaMenu.new(id, retratos)
		c.trancada = trancadas.get(id, 0)
		c.pressed.connect(_carregar.bind(id))
		c.mouse_entered.connect(_mostrar.bind(id))
		c.focus_entered.connect(_mostrar.bind(id))
		add_child(c)
		_cartas[id] = c
		c.scale = _tamanho(id)
		c.position = _lugar(id)
	_atualizar()
	_mostrar(escolhidas[0])

func focar() -> void:
	_cartas[escolhidas[0]].grab_focus()

func _rotulo(t: String, onde: Vector2, tam: int, titulo: bool) -> void:
	var l := Label.new()
	l.text = t
	l.position = onde
	l.add_theme_font_size_override("font_size", tam)
	if titulo:
		l.add_theme_font_override("font", CartaMenu.TITULO)
	add_child(l)

func _lugar(id: String) -> Vector2:
	var dentro := escolhidas.has(id)
	var i: int = escolhidas.find(id) if dentro else fora.find(id)
	var por_fila := 4 if dentro else 6
	var passo := PASSO if dentro else PASSO_FORA
	# a carta encolhe à volta do centro: desconta-se a margem para começar na coluna
	var margem := CartaMenu.TAMANHO * (1.0 - _tamanho(id).x) / 2
	return Vector2(COLUNA, TOPO[0 if dentro else 1]) + Vector2(i % por_fila, i / por_fila) * passo - margem

func _tamanho(id: String) -> Vector2:
	return Vector2.ONE * (ESCALA if escolhidas.has(id) else ESCALA_FORA)

func _carregar(id: String) -> void:
	if _trancadas.has(id):
		_pegar("")
		_aviso.text = "Ganhas esta carta às %d taças" % _trancadas[id]
	elif _pegada == "" or escolhidas.has(_pegada) == escolhidas.has(id):
		_pegar("" if _pegada == id else id)
	else:
		_trocar(_pegada, id)

func _pegar(id: String) -> void:
	if _pegada != "":
		_cartas[_pegada].pegada = false
	_pegada = id
	if id != "":
		_cartas[id].pegada = true
	_atualizar()

func _trocar(a: String, b: String) -> void:
	var entra := b if escolhidas.has(a) else a
	var sai := a if entra == b else b
	_pegar("")
	escolhidas[escolhidas.find(sai)] = entra
	fora[fora.find(entra)] = sai
	for id in [entra, sai]:
		var c: CartaMenu = _cartas[id]
		c.z_index = 1
		var tw := create_tween()
		tw.tween_property(c, "position", _lugar(id), 0.28).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		tw.parallel().tween_property(c, "scale", _tamanho(id), 0.28).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		tw.tween_callback(c.set.bind("z_index", 0))
	_atualizar()
	_mostrar(entra)
	mudou.emit(escolhidas)

func _atualizar() -> void:
	var soma := 0.0
	for id in escolhidas:
		soma += Cartas.CARTAS[id].custo
	_media.text = "Custo médio " + ("%.1f" % (soma / escolhidas.size())).replace(".", ",")
	if _pegada == "":
		_aviso.text = "Escolhe uma carta para a trocar"
	elif escolhidas.has(_pegada):
		_aviso.text = "Escolhe de fora a carta que entra"
	else:
		_aviso.text = "Escolhe do baralho a carta que sai"

func _mostrar(id: String) -> void:
	if id == _vista:
		return
	_vista = id
	_quadro = null if Cartas.feitico(id) else Realista.vista(id)
	var d: Dictionary = Cartas.CARTAS[id]
	_nome.text = d.nome
	_texto.text = d.texto
	for n in _factos.get_children():
		_factos.remove_child(n)
		n.queue_free()
	var factos := _numeros(d)
	for i in range(0, factos.size(), _factos.columns):  # em cada fila, os nomes e por baixo os números
		var fila := factos.slice(i, i + _factos.columns)
		for linha in 2:
			for k in _factos.columns:
				var l := Label.new()
				l.text = fila[k][linha] if k < fila.size() else ""
				l.add_theme_font_size_override("font_size", 16 if linha == 0 else 25)
				if linha == 0:
					l.custom_minimum_size.y = 30 if i > 0 else 0  # folga entre as duas filas
					l.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
					l.add_theme_color_override("font_color", Desenho.ESPUMA)
				else:
					l.add_theme_font_override("font", CartaMenu.TITULO)
				_factos.add_child(l)
	queue_redraw()

static func _numeros(d: Dictionary) -> Array:
	var lista := []
	if d.quantos > 1:
		lista.append(["Entram", str(d.quantos)])
	if d.has("vida"):
		lista.append(["Vida" if d.quantos == 1 else "Vida de cada", str(int(d.vida))])
	if d.has("dano"):
		lista.append(["Dano", str(int(d.dano))])
	if d.has("ritmo"):
		lista.append(["Ataca a cada", ("%.1f s" % d.ritmo).replace(".", ",").replace(",0", "")])
	if d.has("area"):
		lista.append(["Área", _casas(d.area)])
	if d.has("queima"):
		lista.append(["Queima", "%d por s" % d.queima])
		lista.append(["Duração", "%d s" % d.dura])
	if d.has("cura"):
		lista.append(["Cura", str(int(d.cura))])
	if d.get("tipo", "") in ["cura", "molho"]:
		lista.append(["Raio", _casas(d.raio)])
	if d.get("vel", 0.0) > 0:
		lista.append(["Passo", "Lento" if d.vel < 1.0 else ("Rápido" if d.vel >= 1.5 else "Normal")])
	if d.has("comprimento"):
		lista.append(["Percurso", "%d casas" % d.comprimento])
		lista.append(["Largura", _casas(d.raio * 2)])
	elif d.has("alcance"):
		lista.append(["Alcance", "De perto" if d.alcance < 1.0 else _casas(d.alcance)])
	return lista

static func _casas(n: float) -> String:
	return ("%.1f casas" % n).replace(".", ",").replace(",0", "")

func _draw() -> void:
	if _vista == "":
		return
	var r := Rect2(64, 40, 500, 300)
	if _quadro != null:
		draw_texture_rect(_quadro, r, false)
	else:
		draw_style_box(Desenho.placa(Color(Desenho.JANELA, 0.13), 26), r)
		CartaMenu.retrato(self, _retratos[_vista], Rect2(84, 54, 460, 276))
	CartaMenu.custo(self, Vector2(102, 78), Cartas.CARTAS[_vista].custo, 1.5)
