extends SceneTree
## Joga pela interface com rato simulado e tira imagens para rever.
var n := 0
var j: Node
func _initialize() -> void:
	j = load("res://cenas/principal.tscn").instantiate()
	Preparacao.imediata = true
	root.add_child(j)
func _rato(q: Vector2, baixo: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = baixo
	e.position = q
	e.global_position = q
	root.push_input(e)
func _foto(nome: String) -> void:
	root.get_texture().get_image().save_png("/tmp/foto_%s.png" % nome)
func _process(_d: float) -> bool:
	n += 1
	if n == 9:
		_foto("menu0")
		j.menus.aprender()
	if n == 11:
		_foto("aprender")
		j._menu_inicial()
	if n == 14:
		_foto("menu")
		j.menus.escolher_baralho()
		var e: EscolhaBaralho = j.menus.painel.get_meta("escolha")
		var sai: String = e.escolhidas[0]
		var entra: String = e.fora[0]
		e._cartas[sai].pressed.emit()
		e._cartas[entra].pressed.emit()
		print("trocar cartas: ", e.escolhidas[0] == entra and e.fora[0] == sai and Baralhos.valido(j.menus.baralho))
		e._cartas[sai].pressed.emit()
		e._cartas[entra].pressed.emit()
		print("voltar a trocar: ", e.escolhidas[0] == sai)
	if n == 18:
		_foto("baralho")
	if n == 19:
		j._comecar("vivo")
	if n == 22:
		j.arena.cenario._vista = 0.0
		j.arena.cenario.avancar(0.0, 1.0)
		j.p.mao = [["craque", "viriato", "adamastor", "caravela"], ["galo", "fadista", "mister", "sardinhas"]]
		j.p.energia = [10.0, 10.0]
		var antes: int = j.p.tropas.size()
		_rato(j.mao.retangulo(0).get_center(), true)
		_rato(j.arena.ecra(Vector2(12, 3)), false)
		print("arrastar criou tropas: ", j.p.tropas.size() > antes)
		antes = j.p.tropas.size()
		j.p.energia[0] = 10.0
		_rato(j.mao.retangulo(1).get_center(), true)
		_rato(j.mao.retangulo(1).get_center(), false)
		_rato(j.arena.ecra(Vector2(12, 10)), true)
		print("carregar e carregar criou tropas: ", j.p.tropas.size() > antes)
		antes = j.p.tropas.size()
		j.p.energia[0] = 10.0
		j._escolher(0)
		_rato(j.arena.ecra(Vector2(25, 7)), true)
		print("campo inimigo recusado: ", j.p.tropas.size() == antes)
		for i in 4:
			for l in 2:
				j.p.energia[l] = 10.0
				j.p.jogar(l, i, Partida.espelho(l, Vector2(8 + i * 1.6, 4 + i * 2)))
		for l in 2:
			for q in [["mister", 9.0, 5.0], ["galo", 11.0, 6.5], ["fadista", 10.0, 9.0], ["sardinhas", 12.5, 8.0], ["viriato", 12.8, 4.6], ["sardinhas", 13.2, 9.0]]:
				j.p._nova(q[0], Cartas.CARTAS[q[0]], l, Partida.espelho(l, Vector2(q[1], q[2])))
	if n > 22 and n < 200:
		for k in 3:
			j._process(1.0 / 30)
	if n == 30: _foto("a")
	if n == 60:
		for l in 2:
			j.p.carris.append({"pos": Vector2(11 if l == 0 else 21, 4 + l * 5), "antes": Vector2(11, 4), "lado": l, "rumo": 1.0 if l == 0 else -1.0, "falta": 10.0, "d": Cartas.CARTAS.eletrico, "feitos": {}, "quem": "eletrico", "pingo": 0.0})
	if n == 66: _foto("c")
	if n == 130: _foto("b")
	if n == 196:
		j.notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
		print("mudar de janela faz pausa: ", not j.a_jogar and j.menus.aberto())
		j.menus.opcoes(j._pausa)
	if n == 198:
		_foto("opcoes")
		j._continuar()
	if n == 200:
		j._pausa()
	if n == 204:
		_foto("pausa")
		j._continuar()
		for u in j.p.tropas:
			if u.tipo == "castelo" and u.lado == 1: u.vida = 0
	if n == 212:
		_foto("fim")
		return true
	return false
