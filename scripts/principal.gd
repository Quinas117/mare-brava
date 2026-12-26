extends Node
## Liga tudo: menus, rato e teclado, e o relógio da partida.

var p: Partida
var ia: Adversario
var nivel := "calmo"
var a_jogar := false
var em_campanha := false
var progresso := Campanha.new()
var resto := 0.0
var premida := Vector2.ZERO
var arrasta := false
var preparacao := Preparacao.new()
var qualidade := Qualidade.new()
var letra: Font = preload("res://fontes/texto.woff2")

@onready var sons: Sons = $Sons
@onready var arena: Arena = $Arena
@onready var mao := $Interface/Mao
@onready var menus: Menus = $Menus

func _ready() -> void:
	p = Partida.new(1, [Cartas.BARALHO, Cartas.BARALHO])
	arena.p = p
	$Interface/Barras.arena = arena
	var opcoes := ConfigFile.new()
	if opcoes.load(Sons.FICHEIRO) == OK and bool(opcoes.get_value("ecra", "inteiro", false)):
		menus.por_ecra_inteiro(true)
	add_child(qualidade)
	qualidade.montar(arena.cenario)
	qualidade.rotulo.add_theme_font_override("font", letra)
	$Interface.add_child(qualidade.rotulo)
	qualidade.baixou.connect(func(): mao.avisar("Baixei os gráficos para correr fluido"))
	menus.sons = sons
	menus.qualidade = qualidade
	menus.retratos = mao.retratos
	menus.jogar.connect(_comecar)
	menus.continuar.connect(_continuar)
	menus.inicio.connect(_menu_inicial)
	menus.progresso = progresso
	menus.abrir_campanha.connect(_campanha)
	menus.jogar_campanha.connect(_comecar_campanha)
	menus.desistir.connect(_desistir)
	menus.subir.connect(func(menu: Callable): _na_arena(progresso.arena(), menu))
	_menu_inicial()
	if DisplayServer.get_name() != "headless":
		add_child(preparacao)
		preparacao.pronta.connect(menus.descobrir)
		preparacao.montar(arena, letra)

func _menu_inicial() -> void:
	_parar()
	_na_arena(0, menus.inicial)

func _campanha() -> void:
	_parar()
	_na_arena(progresso.arena(), menus.campanha)

## Acaba a partida que houver e põe as figuras em pose por trás dos menus.
func _parar() -> void:
	a_jogar = false
	qualidade.relatar()
	mao.p = null
	sons.musica("menu")
	p = Partida.new(1, [Cartas.BARALHO, Cartas.BARALHO])
	arena.limpar()
	arena.p = p
	arena.carta = ""
	$Interface.visible = false
	$Interface/Barras.visiveis = false
	arena.cenario.enquadrar(true)
	_montra()

## Mostra um menu por cima de uma arena. Se for preciso trocá-la, a maré tapa o ecrã enquanto muda.
func _na_arena(qual: int, menu: Callable) -> void:
	if arena.cenario.arena != qual:
		if not Preparacao.imediata:
			menus.tapar()
			await get_tree().create_timer(0.5).timeout
		arena.cenario.vestir(qual)
		sons.gaivotas = Arenas.DADOS[qual].gaivotas
	menu.call()

## Algumas figuras em pose, ao lado do menu.
func _montra() -> void:
	for x in [["adamastor", 0, 21.6, 6.4, -75], ["craque", 0, 19.6, 10.6, -65], ["padeira", 1, 23.7, 11.2, -112], ["galo", 0, 21.5, 12.2, -60], ["viriato", 1, 24.6, 7.6, -115], ["fadista", 0, 18.6, 7.6, -65]]:
		var u := p._nova(x[0], Cartas.CARTAS[x[0]], x[1], Vector2(x[2], x[3]))
		u.pose = deg_to_rad(x[4])

func _comecar(qual: String) -> void:
	em_campanha = false
	_iniciar(qual, menus.baralho, Cartas.CARTAS.keys())

func _comecar_campanha() -> void:
	em_campanha = true
	_iniciar(progresso.nivel(), progresso.baralho, progresso.cartas_do_bot())

func _iniciar(qual: String, baralho: Array, do_bot: Array) -> void:
	menus.fechar()
	$Interface.visible = true
	nivel = qual
	var sorte := RandomNumberGenerator.new()
	sorte.randomize()
	p = Partida.new(randi(), [baralho, Adversario.baralho(sorte, do_bot)], [1.0, Adversario.NIVEIS[qual].ganho])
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
	$Interface.visible = false
	menus.pausa(p, em_campanha)

## Faz pausa se o jogador mudar para outra janela.
func _notification(que: int) -> void:
	if que == NOTIFICATION_APPLICATION_FOCUS_OUT and a_jogar:
		_pausa()

func _continuar() -> void:
	menus.fechar()
	$Interface.visible = true
	a_jogar = true

func _final() -> void:
	a_jogar = false
	qualidade.relatar()
	sons.tocar("vitoria" if p.vencedor == 0 else "derrota")
	sons.musica("menu")
	$Interface.visible = false
	if em_campanha:
		menus.final_campanha(p, progresso.acabar(p.vencedor))
	else:
		menus.final(p)

## Sair a meio de uma partida da campanha conta como derrota.
func _desistir() -> void:
	progresso.acabar(1)
	_campanha()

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
			menus.por_ecra_inteiro(not menus.ecra_inteiro())
		elif e.keycode == KEY_M:
			sons.calar(not sons.mudo)
			mao.avisar("Sem som" if sons.mudo else "Som ligado")
		elif e.keycode == KEY_ESCAPE:
			if a_jogar:
				_pausa()
			else:
				menus.recuar()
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
