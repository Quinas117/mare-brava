extends SceneTree
## O pôr do sol do minuto e meio final.
## Sem ecrã, confirma que só chega no prolongamento, que fica até ao fim e que a luz de dia volta exatamente igual, nas quatro arenas:
##   godot --headless --path . -s res://testes/tarde.gd
## Com ecrã, fotografa uma arena a várias horas (0 de dia, 1 com o sol em baixo):
##   godot --path . -s res://testes/tarde.gd -- pasta [--arena=1] [--horas=0,0.5,1] [--maximos] [--estragos]  (torres da direita a meia vida, da esquerda perto do fim)
const GENTE := [["craque", 0, 11.5, 10.0], ["padeira", 0, 13.0, 3.0], ["fadista", 1, 20.0, 3.0], ["viriato", 0, 9.0, 7.0], ["adamastor", 1, 21.5, 11.0], ["galo", 1, 23.5, 6.0]]
var n := 0
var j: Node
var pasta := "/tmp"
var horas: Array = [0.0, 1.0]
var arena := 0
var falhas := 0

func _initialize() -> void:
	Preparacao.imediata = true
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--arena="):
			arena = int(a.get_slice("=", 1))
		elif a.begins_with("--horas="):
			horas = Array(a.get_slice("=", 1).split_floats(","))
		elif not a.begins_with("--"):
			pasta = a
	j = load("res://cenas/principal.tscn").instantiate()
	root.add_child(j)

func _process(_d: float) -> bool:
	n += 1
	RenderingServer.render_loop_enabled = n >= 8  # o menu não interessa, e sem placa gráfica demora
	if n == 3:
		j.set_process(false)
	if n < 8:
		return false
	if DisplayServer.get_name() == "headless":
		_contas()
		quit(1 if falhas else 0)
		return true
	return _fotografar()

func _confirmar(certo: bool, que: String) -> void:
	if not certo:
		falhas += 1
		print("FALHOU: ", que)

func _luz() -> Array:
	var c: Cenario = j.arena.cenario
	var v := [c.sol.light_color, c.sol.light_energy, c.sol.rotation_degrees.snappedf(0.001)]
	for k in ["ambient_light_energy", "ambient_light_color", "ambient_light_sky_contribution", "background_energy_multiplier", "fog_light_color"]:
		v.append(c.ar.get(k))
	return v

func _andar(segundos: float) -> void:
	for i in roundi(segundos * 10):
		j.arena.avancar(0.1)

func _contas() -> void:
	j._comecar("calmo")
	var c: Cenario = j.arena.cenario
	for a in Arenas.DADOS.size():
		c.vestir(a)
		var dia := _luz()
		_andar(5)
		_confirmar(c.tarde == 0.0 and _luz() == dia, "de dia a luz não mexe (arena %d)" % a)
		j.p.prolongamento = true
		var antes: float = c.sol.rotation_degrees.x
		var salto := 0.0
		for s in roundi(Tarde.SOBE / 2):
			_andar(1.0)
			salto = maxf(salto, absf(c.sol.rotation_degrees.x - antes))
			antes = c.sol.rotation_degrees.x
		_confirmar(salto < 0.5, "o sol desce devagar: %.2f graus no segundo mais rápido (arena %d)" % [salto, a])
		_confirmar(absf(c.tarde - 0.5) < 0.02, "a meio da descida o sol vai a meio (arena %d)" % a)
		_andar(Tarde.SOBE / 2 + 1)
		_confirmar(c.tarde == 1.0 and _luz() != dia, "o sol chega abaixo (arena %d)" % a)
		for nivel in 3:  # uma descida de gráficos a meio não traz o dia de volta
			j.qualidade.nivel = nivel
			j.qualidade.aplicar()
			_confirmar(c.sol.light_color.is_equal_approx(Tarde.de(a, nivel == 2).sol) and c.ar.ambient_light_color.is_equal_approx(Tarde.de(a).sombra), "os gráficos %d respeitam a hora (arena %d)" % [nivel, a])
		j.qualidade.nivel = 1
		j.qualidade.aplicar()
		j.p.acabou = true
		_andar(5)
		_confirmar(c.tarde == 1.0, "fica fim de tarde depois do último golpe (arena %d)" % a)
		j._comecar("calmo")
		_andar(Tarde.DESCE + 0.2)
		_confirmar(c.tarde == 0.0 and _luz() == dia, "a partida seguinte começa de dia, com a luz igual (arena %d)" % a)
	j.p.t = Partida.DURACAO - 1.0
	for i in ceili(2.0 / Partida.PASSO):
		j.p.passo()
	j.arena.avancar(0.1)
	_confirmar(c.entardece and c.tarde > 0.0, "começa quando a energia dobra")
	_confirmar(Tarde.SOBE < Partida.EXTRA, "o sol chega abaixo antes de o tempo acabar")
	print("pôr do sol: %s" % ("tudo certo" if falhas == 0 else "%d falhas" % falhas))

func _fotografar() -> bool:
	var espera := 20 if j.qualidade.nivel == 2 else 3  # imagens até a luz assentar; nos máximos o ricochete demora mais
	if n == 8:
		j._comecar("vivo")
		j.p.eventos.clear()
		if arena > 0:
			j.arena.cenario.vestir(arena)
		j.arena.cenario._vista = 0.0
		for x in GENTE:
			j.p._nova(x[0], Cartas.CARTAS[x[0]], x[1], Vector2(x[2], x[3]))
		if OS.get_cmdline_user_args().has("--estragos"):
			for u in j.p.tropas:
				if u.torre:
					u.vida = u.d.vida * (0.5 if u.lado == 1 else 0.2)
	var i := (n - 8) / espera
	if i >= horas.size():
		return true
	j.arena.cenario.tarde = horas[i]
	j.arena.cenario._iluminar()
	j.p.prolongamento = horas[i] > 0
	j.arena.avancar(0.0)
	j.mao.avancar(0.0)
	if (n - 8) % espera == espera - 1:
		print("arena %d às %.2f: %d triângulos, %d desenhos" % [arena, horas[i], Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
		root.get_texture().get_image().save_png("%s/tarde_%d_%03d.png" % [pasta, arena, roundi(horas[i] * 100)])
	return false
