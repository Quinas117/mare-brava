class_name Menus
extends CanvasLayer
## Todos os menus, sobre a maré que entra pela esquerda.
## Para juntar um ecrã: _abrir(), pôr as peças em `coluna` e chamar _mostrar().

signal jogar(nivel: String)
signal continuar
signal inicio
signal abrir_campanha
signal jogar_campanha
signal desistir
signal ver_licao
signal ver_apresentacao
signal subir(menu: Callable)  # passar à arena nova e só depois abrir este menu

const X := 64.0
const LARGURA := 420.0
const MARES := {"calmo": ["Calmo", "Fácil", 0.0], "vivo": ["Vivo", "Médio", 0.45], "bravo": ["Bravo", "Difícil", 1.0]}
const TITULO := preload("res://fontes/titulo.woff2")
const LETRA := preload("res://fontes/texto.woff2")

var painel: Control        # ecrã aberto, ou null
var coluna: VBoxContainer
var mare := Mare.new()
var nivel := "calmo"
var baralho: Array = Baralhos.ler()
var progresso: Campanha
var sons: Sons
var qualidade: Qualidade
var castelo: Castelo
var retratos := {}
var _tema := Theme.new()
var _voltar := Callable()  # o que o Esc faz neste ecrã
var _primeiro: Control
var _ate := Mare.FORA      # até onde vai a água neste ecrã

func _ready() -> void:
	add_child(mare)
	_fazer_tema()
	var o := ConfigFile.new()
	if o.load(Sons.FICHEIRO) == OK:
		var lido := str(o.get_value("jogo", "mar", nivel))
		if MARES.has(lido):
			nivel = lido
	mare.agitacao = MARES[nivel][2]

# --- ecrãs -----------------------------------------------------------------

## As peças do tabuleiro são os botões; as placas com os nomes ficam por baixo delas. Ver Castelo.PECAS.
func inicial() -> void:
	_abrir(Mare.FORA, inicial_sair)
	mare.agitar(MARES[nivel][2])
	painel.add_child(Veu.new())
	painel.add_child(titulo_do_jogo())
	var faz := {"Campanha": func(): abrir_campanha.emit(), "Baralho": escolher_baralho, "Aprender": aprender, "Opções": opcoes.bind(inicial),
		"Sair": get_tree().quit, "Jogar": func(): jogar.emit(nivel)}
	var b := {}
	for nome: String in faz:   # o Jogar no fim, para ficar por cima do elétrico
		var x := BotaoPeca.new(nome, castelo.no_ecra(nome), progresso if nome == "Campanha" else null)
		_som(x)
		x.pressed.connect(faz[nome])
		x.focus_entered.connect(castelo.escolher.bind(nome))
		x.mouse_entered.connect(x.grab_focus)
		painel.add_child(x)
		b[nome] = x
	_primeiro = b["Jogar"]
	var mares := HBoxContainer.new()
	mares.position = Vector2(417, 642)
	mares.size = Vector2(446, 66)
	mares.add_theme_constant_override("separation", 8)
	painel.add_child(mares)
	var grupo := ButtonGroup.new()
	for qual in MARES:
		var x := BotaoMar.new(qual, true)
		x.button_group = grupo
		x.button_pressed = qual == nivel
		x.pressed.connect(_escolher_mar.bind(qual))
		x.focus_entered.connect(castelo.escolher.bind(""))
		_som(x)
		mares.add_child(x)
		b[qual] = x
	var grelha := [["Campanha", "Jogar", "Baralho"], ["Aprender", "Opções", "Sair"], MARES.keys()]
	for l in 3:
		for c in 3:
			var de: Control = b[grelha[l][c]]
			de.focus_neighbor_left = de.get_path_to(b[grelha[l][(c + 2) % 3]])
			de.focus_neighbor_right = de.get_path_to(b[grelha[l][(c + 1) % 3]])
			de.focus_neighbor_top = de.get_path_to(b[grelha[(l + 2) % 3][c]])
			de.focus_neighbor_bottom = de.get_path_to(b[grelha[(l + 1) % 3][c]])
	var v := _texto("Versão " + str(ProjectSettings.get_setting("application/config/version")), 16)
	v.reparent(painel)
	v.autowrap_mode = TextServer.AUTOWRAP_OFF
	v.position = Vector2(24, 686)
	v.modulate.a = 0.75
	_mostrar()

## Também o usa a cortina do arranque, para o nome do jogo não saltar quando a água se vai embora.
static func titulo_do_jogo() -> Label:
	var l := Label.new()
	l.text = "Maré Brava"
	l.add_theme_font_override("font", TITULO)
	l.add_theme_font_size_override("font_size", 104)
	l.add_theme_color_override("font_color", Desenho.CARTA)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.position = Vector2(0, 0)
	l.size = Vector2(1280, 150)
	return l

## No menu inicial o Esc não faz nada, para ninguém fechar o jogo sem querer.
func inicial_sair() -> void:
	pass

func escolher_baralho() -> void:
	_baralho(baralho, {}, inicial, func(novo: Array):
		baralho = novo
		Baralhos.guardar(baralho))

func escolher_baralho_campanha() -> void:
	_baralho(progresso.baralho, progresso.trancadas(), campanha, func(novo: Array):
		progresso.baralho = novo
		progresso.guardar())

func _baralho(atual: Array, trancadas: Dictionary, voltar: Callable, mudar: Callable) -> void:
	_abrir(Mare.CHEIA, voltar)
	var e := EscolhaBaralho.new()
	e.montar(atual, retratos, trancadas)
	e.mudou.connect(func(novo: Array):
		mudar.call(novo.duplicate())
		sons.tocar("carta"))
	painel.add_child(e)
	var b := _botao("Voltar", voltar)
	b.reparent(painel)
	b.position = Vector2(X, 636)
	b.size = Vector2(180, 52)
	painel.set_meta("escolha", e)
	_mostrar()
	e.focar()

func aprender() -> void:
	_abrir(0.62, inicial)
	coluna.size.x = 640
	coluna.add_theme_constant_override("separation", 12)
	_titulo("Aprender", 52)
	_primeiro = _botao("Jogar a lição", func(): ver_licao.emit(), "Principal")
	_fila([["As cartas", cartas], ["Ver a apresentação", func(): ver_apresentacao.emit()]])
	_espaco(2)
	for x in [
		["Ganhar", "Derruba o castelo do bot, ou acaba com mais torres derrubadas. Em caso de empate, perde quem tiver a torre mais fraca."],
		["Jogar cartas", "Arrasta uma carta para o teu lado do campo. As tropas andam e atacam sozinhas."],
		["Castelo", "Só começa a defender depois de cair uma das guaritas do mesmo lado."],
		["Maré baixa", "Abre um banco de areia a meio do rio, por onde as tropas podem passar."],
		["Tempo", "São 3 minutos e depois mais minuto e meio, com energia a dobrar."],
	]:
		var linha := HBoxContainer.new()
		linha.add_theme_constant_override("separation", 20)
		var nome := _texto(x[0], 21)
		nome.add_theme_color_override("font_color", Desenho.ESPUMA)
		nome.custom_minimum_size.x = 124
		nome.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		nome.reparent(linha)
		var t := _texto(x[1], 21)
		t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		t.reparent(linha)
		coluna.add_child(linha)
	_espaco(2)
	var teclas := HBoxContainer.new()
	teclas.add_theme_constant_override("separation", 8)
	for x in [["1 a 4", "carta"], ["Esc", "pausa"], ["M", "som"], ["F11", "ecrã inteiro"]]:
		var tecla := Label.new()
		tecla.text = x[0]
		tecla.add_theme_font_size_override("font_size", 18)
		tecla.add_theme_color_override("font_color", Desenho.TINTA)
		tecla.add_theme_stylebox_override("normal", _caixa(Desenho.CARTA, 7, 10, 3))
		teclas.add_child(tecla)
		var faz := Label.new()
		faz.text = x[1] + "   "
		faz.add_theme_font_size_override("font_size", 20)
		teclas.add_child(faz)
	coluna.add_child(teclas)
	_espaco(4)
	var b := _botao("Voltar", inicial)
	b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	b.custom_minimum_size.x = 180
	_mostrar()

## O que cada carta faz.
func cartas() -> void:
	_abrir(Mare.CHEIA, aprender)
	var v := VerCartas.new()
	v.montar(retratos, sons)
	painel.add_child(v)
	var b := _botao("Voltar", aprender)
	b.reparent(painel)
	b.position = Vector2(X, 636)
	b.size = Vector2(180, 52)
	_mostrar()
	v.focar()

func pausa_licao() -> void:
	var seguir := func(): continuar.emit()
	_abrir(0.445, seguir)
	_titulo("Pausa", 84)
	_espaco(6)
	_primeiro = _botao("Continuar", seguir, "Principal")
	_botao("Recomeçar a lição", func(): ver_licao.emit())
	_botao("Opções", opcoes.bind(pausa_licao))
	_botao("Sair da lição", func(): inicio.emit())
	_mostrar()

func fim_licao() -> void:
	_abrir(0.55, func(): inicio.emit())
	coluna.size.x = 560
	_titulo("Já sabes jogar", 64)
	_espaco(2)
	_texto("O que é verdade", 27).add_theme_color_override("font_color", Desenho.SOL)
	_texto(Guiao.VERDADE, 23)
	_espaco(6)
	_primeiro = _botao("Jogar", func(): jogar.emit(nivel), "Principal")
	_botao("Menu inicial", func(): inicio.emit())
	_mostrar()

func opcoes(voltar: Callable) -> void:
	var sair := func():
		sons.guardar()
		voltar.call()
	_abrir(0.56, sair)
	coluna.size.x = 500
	_titulo("Opções", 52)
	for x in [["Música", "Musica"], ["Efeitos", "Efeitos"], ["Vozes", "Vozes"]]:
		var s := HSlider.new()
		s.max_value = 1.0
		s.step = 0.05
		s.value = sons.volume[x[1]]
		s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		s.value_changed.connect(func(valor: float):
			sons.mudar(x[1], valor)
			if x[1] == "Efeitos":
				sons.tocar("remate")
			elif x[1] == "Vozes" and not sons.a_falar():
				sons.falar("craque"))
		_linha(x[0], s)
		if _primeiro == null:
			_primeiro = s
	_interruptor("Sem som", sons.mudo, sons.calar)
	var niveis := HBoxContainer.new()
	niveis.add_theme_constant_override("separation", 6)
	var grupo := ButtonGroup.new()
	for i in Qualidade.NOMES.size():
		var b := Button.new()
		b.text = (Qualidade.NOMES[i] as String).capitalize()
		b.toggle_mode = true
		b.button_group = grupo
		b.button_pressed = i == qualidade.nivel
		b.theme_type_variation = "Opcao"
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.pressed.connect(qualidade.escolher.bind(i))
		_som(b)
		niveis.add_child(b)
	_linha("Gráficos", niveis)
	_interruptor("Ecrã inteiro", ecra_inteiro(), por_ecra_inteiro)
	_interruptor("Mostrar imagens por segundo", qualidade.mostrar, qualidade.por_contador)
	var placa := _texto("Placa gráfica: " + qualidade.placa(), 16)
	placa.modulate.a = 0.7
	_espaco(2)
	var b := _botao("Voltar", sair)
	b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	b.custom_minimum_size.x = 180
	_mostrar()

func pausa(p: Partida, da_campanha := false) -> void:
	var seguir := func(): continuar.emit()
	_abrir(0.445, seguir)
	_titulo("Pausa", 84)
	_coroas(p, false)
	_espaco(6)
	_primeiro = _botao("Continuar", seguir, "Principal")
	var voltar := pausa.bind(p, da_campanha)
	if not da_campanha:
		_botao("Recomeçar", _confirmar.bind("Recomeçar?", "A partida que tens a meio perde-se.", "Recomeçar", func(): jogar.emit(nivel), voltar))
	_botao("Opções", opcoes.bind(voltar))
	if not da_campanha:
		_botao("Menu inicial", func(): inicio.emit())
	else:
		var perde := progresso.perda()
		var quantas := "%d taça%s" % [perde, "" if perde == 1 else "s"]
		_botao("Desistir e perder " + quantas if perde > 0 else "Desistir",
			_confirmar.bind("Desistir?", "A partida conta como derrota.\nPerdes %s." % quantas if perde > 0 else "A partida conta como derrota.\nNão perdes taças.", "Desistir", func(): desistir.emit(), voltar))
	_mostrar()

## Pergunta antes de deitar fora uma partida. O que não estraga nada é o que fica escolhido, e o Esc volta atrás.
func _confirmar(pergunta: String, texto: String, sim: String, faz: Callable, voltar: Callable) -> void:
	_abrir(0.445, voltar)
	_titulo(pergunta, 68)
	_texto(texto, 23)
	_espaco(6)
	_primeiro = _botao("Voltar à pausa", voltar, "Principal")
	_botao(sim, faz)
	_mostrar()

func final(p: Partida) -> void:
	_abrir(0.5, func(): inicio.emit())
	coluna.size.x = 480
	_titulo({0: "Ganhaste!", 1: "Perdeste", -1: "Empate"}[p.vencedor], 84)
	_coroas(p, true)
	if p.motivo == "vida":
		_texto("Decidiu a torre mais fraca: a tua ficou com %d de vida e a do bot com %d." % [ceili(p.mais_fraca(0)), ceili(p.mais_fraca(1))], 21)
	_espaco(6)
	_primeiro = _botao("Jogar outra vez", func(): jogar.emit(nivel), "Principal")
	_botao("Menu inicial", func(): inicio.emit())
	_mostrar()

# --- campanha --------------------------------------------------------------

func campanha() -> void:
	_abrir(0.66, func(): inicio.emit())
	coluna.size.x = 680
	_titulo("Campanha", 64)
	var e := Estrada.new(progresso, retratos)
	coluna.add_child(e)
	if progresso.completa():
		_breve()
	else:
		var falta := progresso.proximo()
		var o_que := "chegares à meta"
		if Campanha.PREMIOS.has(falta):
			o_que = "ganhares a carta %s" % Cartas.CARTAS[Campanha.PREMIOS[falta]].nome
		elif falta < Campanha.META:
			o_que = "subires à Arena %d" % (progresso.arena() + 2)
		_texto("Faltam %d taças para %s.\nGanhar dá %d, perder tira %d." % [falta - progresso.tacas, o_que, Campanha.VITORIA, Campanha.DERROTA], 21)
	_primeiro = _botao("Jogar em mar %s" % MARES[progresso.nivel()][0].to_lower(), func(): jogar_campanha.emit(), "Principal")
	mare.agitar(MARES[progresso.nivel()][2])
	var r := BaralhoResumo.new(progresso.baralho, retratos)
	r.titulo = "O teu baralho da campanha"
	_som(r)
	r.pressed.connect(escolher_baralho_campanha)
	coluna.add_child(r)
	var b := _botao("Voltar", func(): inicio.emit())
	b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	b.custom_minimum_size.x = 180
	_mostrar()

func _breve() -> void:
	var l := _texto("Nova arena em breve", 34)
	l.add_theme_font_override("font", TITULO)
	l.add_theme_color_override("font_color", Desenho.SOL)
	_texto("Chegaste às %d taças, o máximo por agora. Podes continuar a jogar, que já não as perdes." % Campanha.META, 21)

## Fim de uma partida da campanha. r é o que Campanha.acabar() devolveu.
func final_campanha(p: Partida, r: Dictionary) -> void:
	var seguir := novidades.bind(r)
	_abrir(0.66, seguir)
	coluna.size.x = 680
	_titulo({0: "Ganhaste!", 1: "Perdeste", -1: "Empate"}[p.vencedor], 76)
	_coroas(p, true)
	var mudou: int = r.depois - r.antes
	var l := _texto("%s taças" % ("+%d" % mudou if mudou > 0 else str(mudou)) if mudou != 0 else "As taças ficam iguais", 34)
	l.add_theme_font_override("font", TITULO)
	l.add_theme_color_override("font_color", Desenho.SOL if mudou > 0 else Desenho.VIDRADO)
	var e := Estrada.new(progresso, retratos)
	coluna.add_child(e)
	e.andar(r.antes, r.depois)
	var ha_novas: bool = r.arena >= 0 or r.meta or not r.cartas.is_empty()
	_primeiro = _botao("Continuar" if ha_novas else "Jogar outra vez", seguir if ha_novas else func(): jogar_campanha.emit(), "Principal")
	if not ha_novas:
		_botao("Ver a campanha", func(): abrir_campanha.emit())
	_mostrar()

## Mostra, uma de cada vez, as coisas novas: a arena, as cartas e a meta. No fim volta ao ecrã da campanha.
func novidades(r: Dictionary) -> void:
	var resto := r.duplicate(true)
	if r.arena >= 0:
		resto.arena = -1
		subir.emit(_arena_nova.bind(r.arena, novidades.bind(resto)))
	elif not r.cartas.is_empty():
		var id: String = resto.cartas.pop_front()
		_carta_nova(id, novidades.bind(resto))
	elif r.meta:
		resto.meta = false
		_meta(novidades.bind(resto))
	else:
		abrir_campanha.emit()

func _arena_nova(qual: int, seguir: Callable) -> void:
	var nome: String = Arenas.DADOS[qual].nome
	var larg := TITULO.get_string_size(nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 52).x
	_abrir(maxf(0.445, (X + larg + 130) / 1280), seguir)  # a água vai até onde o nome precisar
	_texto("Subiste de arena", 26).add_theme_color_override("font_color", Desenho.ESPUMA)
	_titulo("Arena %d" % (qual + 1), 92)
	_titulo(nome, 52).add_theme_color_override("font_color", Desenho.SOL)
	_texto("Chegaste às %d taças. A partir daqui já não desces desta arena, mesmo que percas." % Campanha.ARENAS[qual], 21)
	_espaco(6)
	_primeiro = _botao("Continuar", seguir, "Principal")
	sons.tocar("vitoria")
	_mostrar()

func _carta_nova(id: String, seguir: Callable) -> void:
	_abrir(0.5, seguir)
	coluna.size.x = 480
	_texto("Carta nova", 26).add_theme_color_override("font_color", Desenho.ESPUMA)
	var moldura := Control.new()
	moldura.custom_minimum_size = CartaMenu.TAMANHO * 1.7
	var c := CartaMenu.new(id, retratos)
	c.focus_mode = Control.FOCUS_NONE
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.pivot_offset = Vector2.ZERO
	c.scale = Vector2.ONE * 1.7
	moldura.add_child(c)
	coluna.add_child(moldura)
	_titulo(Cartas.CARTAS[id].nome, 52)
	_texto(Cartas.CARTAS[id].texto, 21)
	_primeiro = _botao("Continuar", seguir, "Principal")
	sons.falar(id)
	_mostrar()

func _meta(seguir: Callable) -> void:
	_abrir(0.5, seguir)
	coluna.size.x = 480
	_titulo("%d taças!" % Campanha.META, 84)
	_breve()
	_espaco(6)
	_primeiro = _botao("Continuar", seguir, "Principal")
	_mostrar()

## Enche o ecrã de água, para se trocar de arena por trás.
func tapar() -> void:
	_largar_painel()
	mare.correr(Mare.CHEIA, 0.45)

## Continua a onda do ecrã de espera, que acabou com a água a tapar tudo.
func descobrir() -> void:
	mare.cobertura = Mare.CHEIA
	mare.correr(_ate if aberto() else Mare.FORA, 1.1)

func fechar() -> void:
	_largar_painel()
	mare.correr(Mare.FORA, 0.8)

func aberto() -> bool:
	return painel != null

func recuar() -> void:
	if painel != null and _voltar.is_valid():
		_voltar.call()

func ecra_inteiro() -> bool:
	return get_window().mode == Window.MODE_FULLSCREEN

func por_ecra_inteiro(sim: bool) -> void:
	get_window().mode = Window.MODE_FULLSCREEN if sim else Window.MODE_WINDOWED
	guardar("ecra", "inteiro", sim)

func guardar(parte: String, nome: String, valor: Variant) -> void:
	var f := ConfigFile.new()
	f.load(Sons.FICHEIRO)  # se ainda não existir, começa vazio
	f.set_value(parte, nome, valor)
	f.save(Sons.FICHEIRO)

func _escolher_mar(qual: String) -> void:
	nivel = qual
	mare.agitar(MARES[qual][2])
	guardar("jogo", "mar", qual)

# --- peças -----------------------------------------------------------------

func _largar_painel() -> void:
	if painel != null:
		painel.queue_free()
		painel = null
	_primeiro = null

func _abrir(ate: float, voltar: Callable) -> void:
	_largar_painel()
	_voltar = voltar
	_ate = ate
	painel = Control.new()
	painel.theme = _tema
	painel.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(painel)
	coluna = VBoxContainer.new()
	coluna.add_theme_constant_override("separation", 14)
	coluna.position = Vector2(X, 0)
	coluna.size = Vector2(LARGURA, 720)
	coluna.alignment = BoxContainer.ALIGNMENT_CENTER
	painel.add_child(coluna)
	mare.correr(ate)

## O texto só aparece quando a água já lá está.
func _mostrar() -> void:
	painel.modulate.a = 0.0
	painel.create_tween().tween_property(painel, "modulate:a", 1.0, 0.22).set_delay(0.12)
	if _primeiro != null:
		_primeiro.grab_focus()

func _titulo(t: String, tam: int) -> Label:
	var l := _texto(t, tam)
	l.autowrap_mode = TextServer.AUTOWRAP_OFF
	l.add_theme_font_override("font", TITULO)
	l.add_theme_color_override("font_color", Desenho.CARTA)
	return l

func _texto(t: String, tam: int) -> Label:
	var l := Label.new()
	l.text = t
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override("font_size", tam)
	coluna.add_child(l)
	return l

func _espaco(altura: float) -> void:
	var c := Control.new()
	c.custom_minimum_size.y = altura
	coluna.add_child(c)

func _som(b: BaseButton) -> void:
	b.pressed.connect(func(): sons.tocar("clique"))

func _botao(t: String, faz: Callable, tipo := "") -> Button:
	var b := Button.new()
	b.text = t
	b.theme_type_variation = tipo
	_som(b)
	b.pressed.connect(faz)
	coluna.add_child(b)
	return b

func _fila(botoes: Array) -> void:
	var f := HBoxContainer.new()
	f.add_theme_constant_override("separation", 10)
	for x in botoes:
		var b := _botao(x[0], x[1], "Pequeno")
		b.reparent(f)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	coluna.add_child(f)
	for i in range(1, f.get_child_count()):  # as setas nem sempre acham sozinhas o botão do lado
		var de: Control = f.get_child(i - 1)
		var ate: Control = f.get_child(i)
		de.focus_neighbor_right = de.get_path_to(ate)
		ate.focus_neighbor_left = ate.get_path_to(de)

func _linha(nome: String, peca: Control) -> void:
	var f := HBoxContainer.new()
	f.custom_minimum_size.y = 44
	var l := Label.new()
	l.text = nome
	l.custom_minimum_size.x = 120
	f.add_child(l)
	peca.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	f.add_child(peca)
	coluna.add_child(f)

func _interruptor(nome: String, ligado: bool, faz: Callable) -> void:
	var b := Interruptor.new()
	b.text = nome
	b.button_pressed = ligado
	b.toggled.connect(faz)
	_som(b)
	coluna.add_child(b)

func _coroas(p: Partida, a_cair: bool) -> void:
	var c := Placar.new()
	c.pontos = [p.pontos(0), p.pontos(1)]
	coluna.add_child(c)
	if a_cair:
		c.contar()

# --- tema ------------------------------------------------------------------

static func _caixa(cor: Color, raio: int, lados: float, altos: float) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = cor
	s.set_corner_radius_all(raio)
	s.corner_detail = 10
	s.content_margin_left = lados
	s.content_margin_right = lados
	s.content_margin_top = altos
	s.content_margin_bottom = altos
	return s

static func _bola(tam: int, cor: Color) -> ImageTexture:
	var i := Image.create_empty(tam, tam, false, Image.FORMAT_RGBA8)
	for x in tam:
		for y in tam:
			var d := Vector2(x + 0.5, y + 0.5).distance_to(Vector2.ONE * tam / 2.0)
			i.set_pixel(x, y, Color(cor, clampf(tam / 2.0 - d, 0, 1)))
	return ImageTexture.create_from_image(i)

func _fazer_tema() -> void:
	_tema.default_font = LETRA
	_tema.default_font_size = 23
	_tema.set_color("font_color", "Label", Desenho.VIDRADO)
	var foco := _caixa(Color.TRANSPARENT, 18, 0, 0)
	foco.draw_center = false
	foco.set_border_width_all(3)
	foco.border_color = Desenho.CARTA
	foco.set_expand_margin_all(5)
	_tipo("Button", 23, 13, 14, [Color(1, 1, 1, 0.10), Color(1, 1, 1, 0.20), Color(1, 1, 1, 0.06)], Desenho.VIDRADO, foco)
	_tipo("Principal", 34, 14, 16, [Desenho.SOL, Color("ffdb8f"), Color("eaa92f")], Desenho.TINTA, foco)
	_tipo("Pequeno", 20, 10, 14, [Color(1, 1, 1, 0.10), Color(1, 1, 1, 0.20), Color(1, 1, 1, 0.06)], Desenho.VIDRADO, foco)
	_tipo("Opcao", 19, 9, 12, [Color(1, 1, 1, 0.10), Color(1, 1, 1, 0.20), Desenho.SOL], Desenho.VIDRADO, foco)
	_tema.set_color("font_pressed_color", "Opcao", Desenho.TINTA)
	_tema.set_color("font_hover_pressed_color", "Opcao", Desenho.TINTA)
	_tema.set_font("font", "Principal", TITULO)
	var calha := _caixa(Color(1, 1, 1, 0.16), 5, 0, 5)
	var cheia := _caixa(Desenho.ESPUMA, 5, 0, 5)
	_tema.set_stylebox("slider", "HSlider", calha)
	_tema.set_stylebox("grabber_area", "HSlider", cheia)
	_tema.set_stylebox("grabber_area_highlight", "HSlider", cheia)
	_tema.set_stylebox("focus", "HSlider", foco)
	_tema.set_icon("grabber", "HSlider", _bola(26, Desenho.CARTA))
	_tema.set_icon("grabber_highlight", "HSlider", _bola(26, Desenho.SOL))

func _tipo(nome: String, letra: int, altos: float, raio: int, cores: Array, tinta: Color, foco: StyleBox) -> void:
	if nome != "Button":
		_tema.set_type_variation(nome, "Button")
	for i in 3:
		_tema.set_stylebox(["normal", "hover", "pressed"][i], nome, _caixa(cores[i], raio, 14, altos))
	_tema.set_stylebox("hover_pressed", nome, _caixa(cores[2], raio, 14, altos))
	_tema.set_stylebox("focus", nome, foco)
	_tema.set_font_size("font_size", nome, letra)
	for c in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color", "font_hover_pressed_color"]:
		_tema.set_color(c, nome, tinta)

# --- desenhos próprios -----------------------------------------------------

## Escurece o cimo do ecrã, para se ler o nome do jogo por cima das janelas.
class Veu extends Control:
	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		set_anchors_preset(PRESET_FULL_RECT)

	func _draw() -> void:
		var cheio := Color(Desenho.TINTA, 0.80)
		var nada := Color(Desenho.TINTA, 0.0)
		draw_polygon([Vector2.ZERO, Vector2(size.x, 0), Vector2(size.x, 210), Vector2(0, 210)], [cheio, cheio, nada, nada])

## Uma peça do tabuleiro: carrega-se nela ou na placa com o nome. A figura é desenhada em 3D, no castelo.
class BotaoPeca extends Button:
	## Meia largura e altura da figura por cima da base, em píxeis.
	const TAMANHOS := {"Jogar": [75, 165], "Campanha": [64, 150], "Baralho": [55, 140], "Aprender": [60, 104], "Opções": [60, 68], "Sair": [45, 104]}
	var nome := ""
	var _c: Campanha
	var _letra := 20
	var _placa: Rect2

	func _init(n: String, base: Vector2, c: Campanha) -> void:
		nome = n
		_c = c
		flat = true
		_letra = 34 if nome == "Jogar" else 20
		accessibility_name = nome if c == null else "Campanha, %d taças" % c.tacas
		for e in ["normal", "hover", "pressed", "hover_pressed", "focus"]:
			add_theme_stylebox_override(e, StyleBoxEmpty.new())
		var larg := TITULO.get_string_size(nome, HORIZONTAL_ALIGNMENT_LEFT, -1, _letra).x + _letra * 1.1
		var meia: float = maxf(TAMANHOS[nome][0], larg / 2 + 6)
		var alta: float = TAMANHOS[nome][1]
		var placa := _letra * 1.4 + (0.0 if c == null else 21.0)
		var de := -7.0 if nome == "Jogar" else 5.0
		position = (base - Vector2(meia, alta)).round()
		size = Vector2(meia * 2, alta + de + placa + 6).round()
		_placa = Rect2(meia - larg / 2, alta + de, larg, placa)
		for s: Signal in [focus_entered, focus_exited, button_down, button_up]:
			s.connect(queue_redraw)

	func _draw() -> void:
		var sol := nome == "Jogar"
		if has_focus():
			draw_style_box(Desenho.placa(Color.TRANSPARENT, 16, Desenho.CARTA), _placa.grow(5))
		var fundo := Desenho.SOL if sol else Color(Desenho.TINTA, 0.90)
		if button_pressed or is_pressed():
			fundo = fundo.darkened(0.12)
		elif has_focus() and not sol:
			fundo = Color(Desenho.TINTA.lightened(0.12), 0.95)
		draw_style_box(Desenho.placa(Color("fff0c4") if sol else Color(Desenho.SOL, 0.85), int(_letra * 0.45), Color.TRANSPARENT, 5), _placa)
		draw_style_box(Desenho.placa(Color(fundo, 1.0), int(_letra * 0.45) - 2), _placa.grow(-2))
		var tinta := Desenho.TINTA if sol else Desenho.VIDRADO
		draw_string(TITULO, _placa.position + Vector2(0, _letra * 1.05), nome, HORIZONTAL_ALIGNMENT_CENTER, _placa.size.x, _letra, tinta)
		if _c != null:
			var t := str(_c.tacas)
			var larg := TITULO.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
			var x := _placa.get_center().x - (larg + 22) / 2
			Desenho.taca(self, Vector2(x + 7, _placa.end.y - 12), Desenho.SOL, 0.6)
			draw_string(TITULO, Vector2(x + 22, _placa.end.y - 8), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, Desenho.SOL)

## Escolha do mar: a onda desenhada mostra a dificuldade.
class BotaoMar extends Button:
	var qual := ""
	var _baixo := false   # a versão do menu inicial, por cima da toalha
	var _t := 0.0

	func _init(q: String, baixo := false) -> void:
		qual = q
		_baixo = baixo
		toggle_mode = true
		theme_type_variation = "Opcao"
		custom_minimum_size = Vector2(0, 66 if baixo else 104)
		if baixo:
			add_theme_stylebox_override("normal", Menus._caixa(Color(Desenho.TINTA, 0.82), 12, 14, 4))
			add_theme_stylebox_override("hover", Menus._caixa(Color(Desenho.TINTA.lightened(0.12), 0.9), 12, 14, 4))
		size_flags_horizontal = SIZE_EXPAND_FILL
		accessibility_name = "Mar %s, %s" % [MARES[q][0].to_lower(), MARES[q][1].to_lower()]
		toggled.connect(func(_sim: bool): queue_redraw())

	func _process(dt: float) -> void:
		if button_pressed:  # só mexe a onda escolhida
			_t += dt * (1.5 + 2.5 * MARES[qual][2])
			queue_redraw()

	func _draw() -> void:
		var forca: float = MARES[qual][2]
		var tinta := Desenho.TINTA if button_pressed else Desenho.VIDRADO
		var onda := PackedVector2Array()
		for i in 49:
			var x := i / 48.0
			var a := x * TAU * 2.0 + _t
			# cristas mais altas e inclinadas quanto mais bravo o mar
			var y := sin(a) + forca * 0.35 * sin(a * 2.0 + 0.9)
			onda.append(Vector2(20 + x * (size.x - 40), 16 - y * (2.5 + 5.0 * forca)) if _baixo else Vector2(16 + x * (size.x - 32), 27 - y * (3.0 + 9.0 * forca)))
		draw_polyline(onda, tinta, 3.0 if _baixo else 4.0, true)
		if _baixo:
			draw_string(TITULO, Vector2(0, 43), MARES[qual][0], HORIZONTAL_ALIGNMENT_CENTER, size.x, 20, tinta)
			draw_string(LETRA, Vector2(0, 59), MARES[qual][1], HORIZONTAL_ALIGNMENT_CENTER, size.x, 15, tinta)
			return
		draw_string(TITULO, Vector2(0, 72), MARES[qual][0], HORIZONTAL_ALIGNMENT_CENTER, size.x, 25, tinta)
		draw_string(LETRA, Vector2(0, 93), MARES[qual][1], HORIZONTAL_ALIGNMENT_CENTER, size.x, 18, tinta)

## Botão do baralho, com as oito cartas em miniatura.
class BaralhoResumo extends Button:
	var titulo := "O teu baralho"
	var _baralho: Array
	var _retratos: Dictionary

	func _init(b: Array, r: Dictionary) -> void:
		_baralho = b
		_retratos = r
		custom_minimum_size.y = 90
		texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		accessibility_name = "Mudar o baralho"

	func _draw() -> void:
		draw_string(LETRA, Vector2(16, 28), titulo, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Desenho.VIDRADO)
		draw_string(LETRA, Vector2(0, 28), "Mudar", HORIZONTAL_ALIGNMENT_RIGHT, size.x - 16, 20, Desenho.SOL)
		var passo := (size.x - 26) / _baralho.size()
		for i in _baralho.size():
			var r := Rect2(13 + i * passo + 2, 39, passo - 4, 44)
			draw_style_box(Desenho.placa(Desenho.CARTA, 3, Desenho.COBALTO) if Cartas.feitico(_baralho[i]) else Desenho.placa(Desenho.JANELA, 8), r)
			CartaMenu.retrato(self, _retratos[_baralho[i]], r.grow(-3))

## O caminho das taças da arena em que se está, com as cartas no sítio onde se ganham. Por baixo, todas as arenas.
class Estrada extends Control:
	const Y := 92.0
	const MARGEM := 26.0
	var vistas := 0.0:
		set(v):
			vistas = v
			queue_redraw()
	var _de := 0             # taças em que começa e acaba o troço que se vê
	var _ate := 0
	var _c: Campanha
	var _retratos: Dictionary

	func _init(c: Campanha, retratos: Dictionary) -> void:
		_c = c
		_retratos = retratos
		vistas = c.tacas
		_troco(c.arena())
		custom_minimum_size.y = 178
		texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

	func _troco(qual: int) -> void:
		_de = Campanha.ARENAS[qual]
		_ate = Campanha.fim_da_arena(qual)

	## Mostra as taças a mudar. Se se subiu de arena, vê-se a chegada ao fim da anterior.
	func andar(de: int, ate: int) -> void:
		vistas = de
		if ate > de and de < _de:
			_troco(Campanha.ARENAS.find(_de) - 1)
		var tw := create_tween()
		tw.tween_interval(0.9)
		tw.tween_property(self, "vistas", float(ate), 0.8).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

	func _x(t: float) -> float:
		return MARGEM + (size.x - MARGEM * 2) * clampf((t - _de) / (_ate - _de), 0, 1)

	func _draw() -> void:
		draw_style_box(Desenho.placa(Color(1, 1, 1, 0.16), 7), Rect2(_x(_de) - 7, Y - 7, _x(_ate) - _x(_de) + 14, 14))
		draw_style_box(Desenho.placa(Desenho.SOL, 7), Rect2(_x(_de) - 7, Y - 7, _x(vistas) - _x(_de) + 14, 14))
		var topo := maxf(vistas, _c.recorde if vistas == _c.tacas else 0.0)
		for t in Campanha.PREMIOS:
			if t <= _de and _de > 0 or t > _ate:
				continue
			var id: String = Campanha.PREMIOS[t]
			var ganha: bool = topo >= t
			var r := Rect2(_x(t) - 23, 14, 46, 58)
			var feitico := Cartas.feitico(id)
			draw_style_box(Desenho.placa(Desenho.CARTA, 3, Desenho.COBALTO) if feitico else Desenho.placa(Desenho.JANELA, 9), r)
			CartaMenu.retrato(self, _retratos[id], r.grow(-4))
			if not ganha:
				draw_style_box(Desenho.placa(Color(Desenho.TINTA, 0.6), 3 if feitico else 9), r)
			draw_circle(Vector2(_x(t), Y), 5, Desenho.TINTA if ganha else Desenho.VIDRADO, true, -1, true)
			draw_string(LETRA, Vector2(_x(t) - 30, Y + 27), str(t), HORIZONTAL_ALIGNMENT_CENTER, 60, 17, Desenho.SOL if ganha else Desenho.VIDRADO)
		var fim := Vector2(_x(_ate), Y)
		if not Campanha.PREMIOS.has(_ate):
			Desenho.taca(self, fim + Vector2(0, -48), Desenho.SOL if topo >= _ate else Color(Desenho.VIDRADO, 0.45), 1.7)
			draw_string(LETRA, fim + Vector2(-30, 27), str(_ate), HORIZONTAL_ALIGNMENT_CENTER, 60, 17, Desenho.VIDRADO)
		if _de > 0:
			draw_string(LETRA, Vector2(_x(_de) - 20, Y + 27), str(_de), HORIZONTAL_ALIGNMENT_LEFT, 60, 17, Desenho.SOL)
		var larg := (size.x - 24) / Campanha.ARENAS.size()
		for i in Campanha.ARENAS.size():
			var x := 12 + larg * i
			var brilho := 1.0 if Campanha.ARENAS[i] == _de else (0.8 if topo >= Campanha.ARENAS[i] else 0.5)
			draw_rect(Rect2(x + 4, Y + 40, larg - 8, 3), Desenho.SOL if brilho == 1.0 else Color(Desenho.ESPUMA, brilho))
			draw_string(LETRA, Vector2(x, Y + 62), "Arena %d" % (i + 1), HORIZONTAL_ALIGNMENT_CENTER, larg, 16, Color(Desenho.VIDRADO, brilho))
			draw_string(LETRA, Vector2(x, Y + 81), Arenas.DADOS[i].nome.substr(2), HORIZONTAL_ALIGNMENT_CENTER, larg, 16, Color(Desenho.VIDRADO, brilho))
		# as taças que se têm agora, na ponta do caminho
		var s := str(roundi(vistas))
		var w := TITULO.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x + 16
		var b := Rect2(clampf(_x(vistas) - w / 2, 0, size.x - w), Y - 12, w, 24)
		draw_style_box(Desenho.placa(Desenho.SOL, 12, Desenho.TINTA), b.grow(2))
		draw_string(TITULO, b.position + Vector2(0, 19), s, HORIZONTAL_ALIGNMENT_CENTER, w, 19, Desenho.TINTA)

class Interruptor extends Button:
	func _init() -> void:
		toggle_mode = true
		alignment = HORIZONTAL_ALIGNMENT_LEFT
		theme_type_variation = "Interruptor"
		custom_minimum_size.y = 44
		for estado in ["normal", "hover", "pressed", "hover_pressed"]:
			add_theme_stylebox_override(estado, StyleBoxEmpty.new())

	func _draw() -> void:
		var r := Rect2(size.x - 60, size.y / 2 - 15, 60, 30)
		draw_style_box(Desenho.placa(Desenho.ESPUMA if button_pressed else Color(1, 1, 1, 0.18), 15), r)
		draw_circle(Vector2(r.end.x - 15 if button_pressed else r.position.x + 15, r.get_center().y), 11, Desenho.TINTA if button_pressed else Desenho.CARTA, true, -1, true)

## Torres derrubadas de cada lado, em coroas.
class Placar extends Control:
	var pontos := [0, 0]
	var vistas := 6.0:  # quantas coroas já caíram no sítio, para a animação do fim
		set(v):
			vistas = v
			queue_redraw()

	func _init() -> void:
		custom_minimum_size.y = 104

	func contar() -> void:
		vistas = 0.0
		var tw := create_tween()
		tw.tween_interval(0.45)
		tw.tween_property(self, "vistas", float(maxi(pontos[0], pontos[1])), 0.28 * maxi(1, maxi(pontos[0], pontos[1])))

	func _draw() -> void:
		for lado in 2:
			var y := 26 + lado * 52
			draw_circle(Vector2(10, y), 10, Desenho.EQUIPA[lado], true, -1, true)
			draw_string(LETRA, Vector2(32, y + 9), ["Tu", "Bot"][lado], HORIZONTAL_ALIGNMENT_LEFT, -1, 28, Desenho.VIDRADO)
			for i in 3:
				var c := Vector2(120 + i * 56, y)
				Desenho.coroa(self, c, Color(Desenho.VIDRADO, 0.18), 1.9)
				var k := clampf(vistas - i, 0, 1) if i < pontos[lado] else 0.0
				if k > 0:
					Desenho.coroa(self, c, Color(Desenho.SOL, k), 1.9 * lerpf(1.7, 1.0, k))
