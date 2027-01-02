extends Node
## Liga tudo: menus, rato e teclado, e o relógio da partida.

## Figuras ao lado dos menus da campanha: carta, equipa, sítio e rumo.
const MONTRA := [["adamastor", 0, 21.6, 6.4, -75], ["craque", 0, 19.6, 10.6, -65], ["padeira", 1, 23.7, 11.2, -112], ["galo", 0, 21.5, 12.2, -60], ["viriato", 1, 24.6, 7.6, -115], ["fadista", 0, 18.6, 7.6, -65]]

var p: Partida
var ia: Adversario
var nivel := "calmo"
var a_jogar := false
var em_campanha := false
var licao: Licao      # só durante a lição
var filme: Filme      # só durante a apresentação ou o fim da lição
var balao := preload("res://scripts/balao.gd").new()
var sair_licao: Saltar
var progresso := Campanha.new()
var resto := 0.0
var _festa := 0.0     # segundos que faltam para o ecrã do resultado
var _resultado: Callable  # abre esse ecrã
var _pedido := 0      # a última troca de arena pedida
var premida := Vector2.ZERO
var arrasta := false
var preparacao := Preparacao.new()
var qualidade := Qualidade.new()
var castelo: Castelo  # a cena do menu inicial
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
	castelo = Castelo.new(arena)
	add_child(castelo)
	Castelo.pedir()
	add_child(qualidade)
	qualidade.castelo = castelo.ambiente
	menus.castelo = castelo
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
	menus.ver_licao.connect(_licao)
	menus.ver_apresentacao.connect(_apresentacao)
	$Interface.add_child(balao)
	sair_licao = Saltar.new("Sair da lição", _menu_inicial)
	$Interface.add_child(sair_licao)
	sair_licao.hide()
	var ecra := DisplayServer.get_name() != "headless"
	var estreia: bool = ecra and not Preparacao.imediata and not bool(opcoes.get_value("jogo", "apresentado", false))
	if estreia:
		_parar()
	else:
		menus.inicial()
	castelo.mudou.connect(_ouvir_castelo)
	if not ecra:
		castelo.montar()
		castelo.mostrar(true)
	else:
		add_child(preparacao)
		preparacao.castelo = castelo
		preparacao.fica_no_castelo = not estreia
		preparacao.pronta.connect(_apresentar if estreia else menus.descobrir)
		preparacao.montar(arena, letra)

func _menu_inicial() -> void:
	_parar()
	_pedido += 1
	if not castelo.a_vista:
		if not Preparacao.imediata:
			var pedido := _pedido
			menus.tapar()
			await get_tree().create_timer(0.5).timeout
			if pedido != _pedido:  # entretanto pediu-se outra coisa
				return
		arena.limpar()
		arena.cenario.vestir(0)
		arena.cenario.largar_outras()
		castelo.mostrar(true)
		await _assentar()
	menus.inicial()

## Umas imagens com o ecrã tapado, para a luz da cena nova assentar e a água não dar soluços.
func _assentar() -> void:
	if not Preparacao.imediata:
		for i in 12:
			await get_tree().process_frame

## Passa do castelo para a arena, por trás da água. Falso se entretanto se pediu outra coisa.
func _sair_do_castelo() -> bool:
	if not castelo.a_vista:
		return true
	_pedido += 1
	var pedido := _pedido
	if not Preparacao.imediata:
		menus.tapar()
		await get_tree().create_timer(0.5).timeout
		if pedido != _pedido:
			return false
	castelo.mostrar(false)
	await _assentar()
	return pedido == _pedido

func _ouvir_castelo(sim: bool) -> void:
	if is_instance_valid(preparacao) and preparacao.is_processing():  # ainda atrás da cortina
		return
	sons.ambiente(arena.cenario.arena)
	if sim:  # dentro do castelo ouve-se o mar, mas não as gaivotas
		sons.gaivotas = false

func _campanha() -> void:
	_parar()
	_na_arena(progresso.arena(), menus.campanha, true)

## Acaba a partida que houver.
func _parar() -> void:
	a_jogar = false
	_festa = 0.0
	qualidade.relatar()
	_largar_licao()
	mao.p = null
	sons.musica("menu")
	p = Partida.new(1, [Cartas.BARALHO, Cartas.BARALHO])
	arena.limpar()
	arena.p = p
	arena.carta = ""
	$Interface.visible = false
	$Interface/Barras.visiveis = false
	arena.cenario.enquadrar(true)

## Mostra um menu por cima de uma arena. Se for preciso trocá-la, a maré tapa o ecrã enquanto muda.
func _na_arena(qual: int, menu: Callable, com_figuras := false) -> void:
	_pedido += 1
	var pedido := _pedido
	if castelo.a_vista or arena.cenario.arena != qual:
		if Preparacao.imediata:
			castelo.mostrar(false)
			arena.cenario.vestir(qual)
		else:
			var nova := arena.cenario.arena != qual
			if nova:
				Realista.pedir(qual)
			Gente.pedir(MONTRA.map(func(x: Array) -> String: return x[0]))
			menus.tapar()
			await get_tree().create_timer(0.5).timeout
			while nova and Realista.a_ler(qual) or Gente.a_ler(MONTRA.map(func(x: Array) -> String: return x[0])):
				await get_tree().process_frame
			if pedido != _pedido:  # entretanto pediu-se outra
				return
			castelo.mostrar(false)
			if nova:
				await Preparacao.trocar(arena, qual)
			else:
				await _assentar()
			if pedido != _pedido:
				return
		arena.cenario.largar_outras()
		sons.ambiente(qual)
	if com_figuras:
		_montra()
	menu.call()

## Algumas figuras em pose, ao lado dos menus que têm a arena por trás.
func _montra() -> void:
	for x in MONTRA:
		var u := p._nova(x[0], Cartas.CARTAS[x[0]], x[1], Vector2(x[2], x[3]))
		u.pose = deg_to_rad(x[4])

# --- apresentação e lição --------------------------------------------------

## A apresentação e, a seguir, a lição. Vê-se sozinha da primeira vez que se abre o jogo.
func _apresentar() -> void:
	_palco(Partida.new(1, [Cartas.BARALHO, Cartas.BARALHO]))
	p.licao = true
	menus.descobrir()
	_filmar(Guiao.ABERTURA, func():
		menus.guardar("jogo", "apresentado", true)
		_licao())

func _apresentacao() -> void:
	menus.tapar()
	await get_tree().create_timer(0.5).timeout
	_apresentar()

## Deixa só a arena à vista, com as torres da partida nova.
func _palco(nova: Partida) -> void:
	a_jogar = false
	_largar_licao()
	mao.p = null
	arena.carta = ""
	arena.limpar()
	arena.cenario.vestir(0)
	if castelo.a_vista:
		castelo.mostrar(false)
	sons.gaivotas = true
	p = nova
	arena.p = p
	$Interface.visible = false
	$Interface/Barras.visiveis = false

func _filmar(planos: Array, depois: Callable) -> void:
	filme = Filme.new(arena, sons, planos)
	add_child(filme)
	filme.acabou.connect(func():
		filme = null
		arena.cenario.plano = []
		depois.call())

func _licao() -> void:
	if not await _sair_do_castelo():
		return
	em_campanha = false
	var nova := Licao.new()
	_palco(nova.p)
	menus.fechar()
	licao = nova
	mao.p = p
	mao.escolhida = -1
	sair_licao.show()
	$Interface.visible = true
	$Interface/Barras.visiveis = true
	arena.cenario.enquadrar(false)
	resto = 0.0
	sons.musica("partida")
	licao.disse.connect(func(nome: String):
		sons.dizer(nome)
		balao.saltar())
	licao.apontou.connect(func(onde: Vector2, raio: float): arena._abrir_anel(Vector3(onde.x, 0, onde.y), raio, Desenho.SOL, 1.0))
	licao.comecar()
	a_jogar = true

func _largar_licao() -> void:
	licao = null
	arena.parada = false
	mao.brilha = ""
	balao.hide()
	sair_licao.hide()
	sons.calar_dizer()

## O castelo cai, D. Teresa rende-se e fica o cartão com o que é verdade.
func _fim_licao() -> void:
	a_jogar = false
	_largar_licao()
	sons.tocar("vitoria")
	sons.musica("menu")
	$Interface.visible = false
	var desta := p
	await get_tree().create_timer(1.8).timeout
	menus.tapar()
	await get_tree().create_timer(0.5).timeout
	if p != desta:  # entretanto começou outra coisa
		return
	p.tropas = p.torres(0) + p.torres(1)
	arena.recolher_tropas()
	mao.p = null
	menus.descobrir()
	Gente.pedir(MONTRA.map(func(x: Array) -> String: return x[0]))
	_filmar(Guiao.FECHO, func():
		_parar()
		_montra()
		menus.fim_licao())

func _comecar(qual: String) -> void:
	em_campanha = false
	_iniciar(qual, menus.baralho, Cartas.CARTAS.keys())

func _comecar_campanha() -> void:
	em_campanha = true
	_iniciar(progresso.nivel(), progresso.baralho, progresso.cartas_do_bot())

func _iniciar(qual: String, baralho: Array, do_bot: Array) -> void:
	if not await _sair_do_castelo():
		return
	_largar_licao()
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
	sons.suspender(true)
	if licao != null:
		menus.pausa_licao()
	else:
		menus.pausa(p, em_campanha)

## Faz pausa se o jogador mudar para outra janela.
func _notification(que: int) -> void:
	if que == NOTIFICATION_APPLICATION_FOCUS_OUT and a_jogar:
		_pausa()
	elif que == NOTIFICATION_WM_CLOSE_REQUEST and _a_meio_da_campanha():
		em_campanha = false  # para só contar uma vez
		progresso.acabar(1)

## Também com a partida em pausa.
func _a_meio_da_campanha() -> bool:
	return em_campanha and mao.p != null and not p.acabou

func _continuar() -> void:
	menus.fechar()
	$Interface.visible = true
	sons.suspender(false)
	a_jogar = true

func _final() -> void:
	a_jogar = false
	qualidade.relatar()
	sons.tocar("vitoria" if p.vencedor == 0 else "derrota")
	sons.musica("menu")
	$Interface.visible = false
	# as taças contam já, para não se perderem se a janela se fechar a meio da festa
	_resultado = menus.final_campanha.bind(p, progresso.acabar(p.vencedor)) if em_campanha else menus.final.bind(p)
	if p.vencedor < 0 or Preparacao.imediata:
		_resultado.call()
		return
	arena.festa.comecar(p)
	_festa = Festa.DURA if p.vencedor == 0 else Festa.DURA_DERROTA

## Mostra o resultado. As tropas continuam a festejar por trás da água.
func _acabar_festa() -> void:
	_festa = 0.0
	_resultado.call()

## Um clique ou uma tecla passa a festa à frente, mas não logo: podia ser ainda uma carta a ser jogada.
func _saltar_festa(e: InputEvent) -> bool:
	var quer: bool = e is InputEventMouseButton and e.pressed or e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_ESCAPE, KEY_ENTER, KEY_KP_ENTER, KEY_SPACE]
	if not quer or arena.festa.t < Festa.SALTAR:
		return false
	_acabar_festa()
	return true

## Sair a meio de uma partida da campanha conta como derrota, pelo menu ou a fechar a janela.
func _desistir() -> void:
	progresso.acabar(1)
	_campanha()

func _process(dt: float) -> void:
	qualidade.a_medir = a_jogar
	if a_jogar:
		if licao != null:
			_seguir_licao(dt)
		if licao == null or not licao.parada:
			resto += minf(dt, 0.1)
		while resto >= Partida.PASSO and not p.acabou:
			resto -= Partida.PASSO
			if licao == null:
				ia.passo()
			p.passo()
			_ouvir()
		arena.fracao = clampf(resto / Partida.PASSO, 0, 1)
		if p.acabou:
			_escolher(-1)
			if licao != null:
				_fim_licao()
			else:
				_final()
	elif _festa > 0:
		_festa -= dt
		if _festa <= 0:
			_acabar_festa()
	arena.rato = get_viewport().get_mouse_position()
	if castelo.a_vista:
		castelo.avancar(dt)
	elif a_jogar or p.acabou or mao.p == null:
		arena.avancar(dt)
	mao.avancar(dt)

func _seguir_licao(dt: float) -> void:
	licao.avancar(dt)
	arena.parada = licao.parada
	mao.brilha = licao.brilha
	balao.mostrar(licao.fala, licao.numero)

func _ouvir() -> void:
	for e in p.eventos:
		arena.acontecer(e)
		sons.acontecer(e)
		match e.tipo:
			"mare": mao.avisar("A maré baixou: há passagem ao meio" if e.baixa else "A maré subiu: o meio fechou")
			"prolongamento":
				mao.avisar("Minuto e meio final: energia a dobrar")
				sons.musica("final")
			"acordar":
				if licao == null:  # na lição di-lo D. Afonso Henriques
					mao.avisar("O teu castelo entrou na defesa" if e.lado == 0 else "O castelo inimigo entrou na defesa")
	p.eventos.clear()

func _escolher(i: int) -> void:
	mao.escolhida = i
	arena.carta = p.mao[0][i] if i >= 0 else ""

func _largar(q: Vector2) -> void:
	var i: int = mao.escolhida
	var onde := arena.casa(q)
	if i < 0 or mao.carta_em(q) >= 0:  # voltar a pousá-la na mão não é engano
		return
	if not Rect2(0, 0, Partida.L, Partida.A).has_point(onde):
		sons.tocar("erro")
		mao.avisar("Larga a carta dentro do campo")
	elif p.energia[0] < Cartas.CARTAS[p.mao[0][i]].custo:
		sons.tocar("erro")
		mao.avisar("Ainda não tens energia que chegue")
	elif licao != null and licao.recusa(p.mao[0][i], onde) != "":
		sons.tocar("erro")
		mao.avisar(licao.recusa(p.mao[0][i], onde))
	elif _jogar(i, onde):
		_escolher(-1)
	else:
		sons.tocar("erro")
		mao.avisar("Aí não podes pôr essa carta")

func _jogar(i: int, onde: Vector2) -> bool:
	var qual: String = p.mao[0][i]
	if not p.jogar(0, i, onde):
		return false
	if licao != null:
		licao.jogou(qual, onde)
	return true

## Carta da mão a que corresponde a tecla, em cima das letras ou no teclado numérico; -1 se nenhuma.
func _casa_da_tecla(tecla: int) -> int:
	for primeira in [KEY_1, KEY_KP_1]:
		if tecla >= primeira and tecla < primeira + 4:
			return tecla - primeira
	return -1

func _unhandled_input(e: InputEvent) -> void:
	if filme != null and e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_ESCAPE, KEY_ENTER, KEY_KP_ENTER, KEY_SPACE]:
		filme.acabar()
		return
	if _festa > 0 and _saltar_festa(e):
		return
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
		elif a_jogar:
			var i := _casa_da_tecla(e.keycode)
			if i >= 0 and i < p.mao[0].size():
				_escolher(-1 if i == mao.escolhida else i)  # a mesma tecla outra vez larga a carta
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
