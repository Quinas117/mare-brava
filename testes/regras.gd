extends SceneTree
## Verifica as regras principais. Sai com código 1 se alguma falhar.
var falhas := 0

func _ver(ok: bool, nome: String) -> void:
	print(("ok      " if ok else "FALHOU  ") + nome)
	if not ok:
		falhas += 1

func _nova() -> Partida:
	var chao := ["craque", "padeira", "caretos", "adamastor", "viriato"]  # só tropas de chão
	return Partida.new(3, [chao, chao])

func _init() -> void:
	var p := _nova()
	p.energia[0] = 10.0
	var carta: String = p.mao[0][0]
	_ver(p.jogar(0, 0, Vector2(12, 3)), "jogar no meu lado")
	_ver(is_equal_approx(p.energia[0], 10.0 - Cartas.CARTAS[carta].custo), "a carta gasta energia")
	_ver(p.mao[0][0] != carta, "a carta jogada sai da mão")
	var voz := _nova()
	var ditas := 0
	for i in 3:  # a mesma carta três vezes, e a do outro lado uma
		voz.mao[0][0] = "craque"
		voz.energia[0] = 10.0
		voz.jogar(0, 0, Vector2(12, 3))
		ditas += voz.eventos.filter(func(e: Dictionary) -> bool: return e.tipo == "fala" and e.quem == "craque").size()
		voz.eventos.clear()
	_ver(ditas == 1, "cada carta só diz a fala na primeira vez que entra")
	voz.mao[1][0] = "craque"
	voz.energia[1] = 10.0
	voz.jogar(1, 0, Vector2(18, 3))
	_ver(voz.eventos.any(func(e: Dictionary) -> bool: return e.tipo == "fala"), "a mesma carta do adversário ainda diz a dela")
	p.energia[0] = 10.0
	_ver(not p.jogar(0, 0, Vector2(20, 3)), "recusa o lado inimigo")
	_ver(not p.jogar(0, 0, Vector2(6, 2.5)), "recusa em cima de uma torre")
	p.energia[0] = 0.0
	_ver(not p.jogar(0, 0, Vector2(12, 3)), "recusa sem energia")
	for u in p.torres(1):
		if u.tipo == "guarita" and u.pos.y < 7:
			u.vida = 0
	p.passo()
	_ver(p.pontos(0) == 1 and p.pode_por(0, Vector2(20, 3)) and not p.pode_por(0, Vector2(20, 11)), "derrubar uma guarita abre terreno só desse lado")

	p = _nova()
	var na_agua := false
	for i in 40:
		p.energia = [10.0, 10.0]
		p.jogar(0, i % 3, Vector2(12, 1 + i % 12))
		p.jogar(1, i % 3, Vector2(20, 1 + (i * 5) % 12))
		for k in 60:
			p.passo()
			for u in p.tropas:
				if u.pos.x > 15.01 and u.pos.x < 16.99 and not Partida.PASSAGENS.any(func(c): return absf(u.pos.y - c.y) <= c.meia + 0.01):
					na_agua = true
	_ver(not na_agua, "ninguém atravessa o rio fora das passagens")

	p = _nova()
	while not p.acabou:
		p.passo()
	_ver(p.vencedor == -1 and p.t > 269 and p.motivo == "vida", "sem jogadas dá empate depois do minuto e meio final")
	p = _nova()
	for u in p.torres(1):
		if u.tipo == "castelo":
			u.vida = 0
	p.passo()
	_ver(p.acabou and p.vencedor == 0, "derrubar o castelo ganha a partida")

	p = _nova()
	var c := p._nova("craque", Cartas.CARTAS.craque, 0, Vector2(20, 2.5))
	var torre: Tropa = p.torres(1).filter(func(u): return u.tipo == "guarita" and u.pos.y < 7)[0]
	while torre.vida == torre.d.vida and p.t < 20:
		c.vida = c.d.vida
		p.passo()
	_ver(torre.vida < torre.d.vida and c.pos.distance_to(torre.pos) > 4.5, "o Craque remata à torre de longe")
	p = _nova()
	c = p._nova("craque", Cartas.CARTAS.craque, 0, Vector2(12, 7))
	var rival := p._nova("adamastor", Cartas.CARTAS.adamastor, 1, Vector2(9, 5))
	for i in 60:
		p.passo()
	_ver(rival.vida < rival.d.vida and c.alvo == rival, "o Craque pára para enfrentar inimigos no caminho")
	p = _nova()
	var galo := p._nova("galo", Cartas.CARTAS.galo, 0, Vector2(14, 6))
	var padeira := p._nova("padeira", Cartas.CARTAS.padeira, 1, Vector2(14.5, 6))
	for i in 45:
		p.passo()
	_ver(galo.vida == galo.d.vida and padeira.alvo != galo, "quem não acerta no ar ignora o Galo")
	galo.vida = 0
	p.passo()
	_ver(is_equal_approx(galo.vida, galo.d.vida * galo.d.renasce) and galo.a_renascer, "o Galo levanta-se uma vez")
	for i in 40:
		p.passo()
	galo.vida = 0
	p.passo()
	_ver(not p.tropas.has(galo), "à segunda, o Galo cai de vez")
	p = _nova()
	p.mao[0][0] = "pastel"
	p.energia[0] = 10.0
	var ferido := p._nova("viriato", Cartas.CARTAS.viriato, 0, Vector2(10, 7))
	ferido.vida = 100
	_ver(p.jogar(0, 0, Vector2(10, 7)) and ferido.vida == 420.0, "o pastel de nata cura")
	p.mao[0][0] = "eletrico"
	p.energia[0] = 10.0
	var sardinha := p._nova("sardinhas", Cartas.CARTAS.sardinhas, 1, Vector2(24, 7))
	_ver(p.jogar(0, 0, Vector2(20, 7)), "o elétrico pode arrancar em qualquer lado")
	for i in 60:
		p.passo()
	_ver(sardinha.vida <= 0 and p.carris.is_empty(), "o elétrico atropela e desaparece")
	p = _nova()
	p.mao[0][0] = "caravela"
	p.energia[0] = 10.0
	_ver(p.jogar(0, 0, Vector2(11, 7)) and p.pontos(1) == 0, "a caravela entra em campo")
	for i in (int(Cartas.CARTAS.caravela.dura) + 1) * 30 + 5:
		p.passo()
	_ver(p.pontos(1) == 0 and not p.tropas.any(func(u): return u.tipo == "caravela"), "a caravela dura o tempo da ficha e não conta como torre")
	p = _nova()
	var m := p._nova("mister", Cartas.CARTAS.mister, 0, Vector2(9, 7))
	var v := p._nova("viriato", Cartas.CARTAS.viriato, 0, Vector2(10, 7))
	p.passo()
	p.passo()
	_ver(v.pressa > 0 and m.pressa == 0, "o Mister apressa as tropas à volta")
	p = _nova()
	var f := p._nova("fadista", Cartas.CARTAS.fadista, 0, Vector2(10, 7))
	v = p._nova("viriato", Cartas.CARTAS.viriato, 1, Vector2(13, 7))
	for i in 25:
		p.passo()
	_ver(v.lento > 0 and f.vida > 0, "a Fadista abranda")
	p = _nova()
	p.mao[0][0] = "francesinha"
	p.energia[0] = 10.0
	v = p._nova("viriato", Cartas.CARTAS.viriato, 1, Vector2(24, 6))
	galo = p._nova("galo", Cartas.CARTAS.galo, 1, Vector2(24, 8))
	var meu := p._nova("adamastor", Cartas.CARTAS.adamastor, 0, Vector2(23, 7))
	for u in [v, galo, meu]:
		u.chegada = 99.0
	_ver(p.jogar(0, 0, Vector2(24, 7)) and v.vida == v.d.vida, "a Francesinha cai em qualquer lado, mas demora a cair")
	for i in 20:
		p.passo()
	_ver(v.vida < v.d.vida - 175 and galo.vida < galo.d.vida - 175 and meu.vida == meu.d.vida and v.lento > 0 and v.queima > 0, "o molho queima e abranda inimigos no chão e no ar, e poupa os meus")
	for i in 100:
		p.passo()
	_ver(p.pocas.is_empty() and absf(v.vida - (v.d.vida - 180 - 105)) < 5, "o molho queima três segundos e acaba")
	p = _nova()
	var rei := p._nova("sebastiao", Cartas.CARTAS.sebastiao, 0, Vector2(10, 7))
	m = p._nova("mister", Cartas.CARTAS.mister, 1, Vector2(14, 7))
	v = p._nova("viriato", Cartas.CARTAS.viriato, 1, Vector2(12.5, 7))
	p.passo()
	var antes_nevoa := rei.vida
	rei.magoar(100)
	_ver(rei.nevoa > 0 and rei.vida == antes_nevoa, "Dom Sebastião some e ninguém lhe acerta")
	while rei.nevoa > 0:
		p.passo()
	_ver(rei.pos.x > m.pos.x and rei.alvo == m, "reaparece atrás do inimigo mais recuado")
	for i in 30:
		p.passo()
	_ver(m.vida < m.d.vida and rei.salto > 0, "ataca-o logo e espera antes de sumir outra vez")
	p = _nova()
	var ze := p._nova("zepovinho", Cartas.CARTAS.zepovinho, 0, Vector2(10, 7))
	var gigante := p._nova("adamastor", Cartas.CARTAS.adamastor, 1, Vector2(12.5, 7))
	var longe := p._nova("viriato", Cartas.CARTAS.viriato, 1, Vector2(24, 2.5))
	p.passo()
	p.passo()
	_ver(gigante.alvo == ze and gigante.provocado > 0 and longe.alvo != ze, "o manguito chama quem está perto, até o Adamastor, e só esses")
	var onde_ze := ze.pos
	for i in 20:
		p.passo()
	_ver(ze.gesto > 0 and not ze.anda and ze.pos.distance_to(onde_ze) < 0.5, "o Zé Povinho pára enquanto faz o manguito")
	for i in 100:
		p.passo()
	_ver(gigante.provocado <= 0 and gigante.alvo != ze and ze.vida < ze.d.vida, "passada a fúria, o Adamastor volta às torres")
	ze.salto = 0.0
	p.passo()
	p.passo()
	ze.vida = 0
	p.passo()
	p.passo()
	_ver(gigante.provocado <= 0 and gigante.alvo != ze, "se o Zé Povinho cair, ninguém fica à procura dele")
	p = _nova()
	p.mao[0][0] = "forcados"
	p.energia[0] = 10.0
	_ver(p.jogar(0, 0, Vector2(9, 7)), "os Forcados entram em campo")
	var grupo := p.tropas.filter(func(u): return u.tipo == "forcados")
	v = p._nova("viriato", Cartas.CARTAS.viriato, 1, Vector2(12, 7))
	while v.preso <= 0 and p.t < 6:
		p.passo()
	var seguram := grupo.filter(func(u): return u.segura == v)
	var preso_em := v.pos
	var golpes := v.espera
	for i in 45:
		p.passo()
	_ver(grupo.size() == 4 and seguram.size() == 1 and v.preso > 0 and v.espera == golpes and v.pos.distance_to(preso_em) < 1.0 and v.vida < v.d.vida, "o primeiro Forcado prende o inimigo e os outros batem-lhe")
	seguram[0].vida = 0
	p.passo()
	p.passo()
	_ver(v.preso <= 0, "se cair quem o agarra, o inimigo solta-se")
	for i in 60:
		p.passo()
	_ver(v.preso <= 0 and v.vida > 0, "cada grupo só faz uma pega")
	p = _nova()
	var peixeira := p._nova("varina", Cartas.CARTAS.varina, 0, Vector2(9, 7))
	for i in 178:
		p.passo()
	_ver(not p.tropas.any(func(u): return u.tipo == "sardinhas"), "a Varina leva seis segundos a soltar a primeira sardinha")
	for i in 6:
		p.passo()
	var peixes := p.tropas.filter(func(u): return u.tipo == "sardinhas")
	_ver(peixes.size() == 1 and peixes[0].lado == 0 and peixes[0].pos.distance_to(peixeira.pos) < 1.5, "a sardinha salta para o lado dela")
	peixeira.vida = 0
	for i in 200:
		p.passo()
	_ver(p.tropas.filter(func(u): return u.tipo == "sardinhas").size() <= 1, "sem Varina não há mais sardinhas")
	p = _nova()
	p.mao[0][0] = "queijo"
	p.energia[0] = 10.0
	v = p._nova("viriato", Cartas.CARTAS.viriato, 1, Vector2(12, 7))
	galo = p._nova("galo", Cartas.CARTAS.galo, 1, Vector2(12, 7.2))
	meu = p._nova("viriato", Cartas.CARTAS.viriato, 0, Vector2(11, 7.3))
	for u in p.tropas:  # nem as torres se metem
		u.chegada = 99.0
	_ver(p.jogar(0, 0, Vector2(8, 7)) and p.carris.size() == 1, "o Queijo da Serra joga-se em qualquer lado")
	for i in 50:
		p.passo()
	_ver(p.carris.is_empty() and v.vida == v.d.vida - Cartas.CARTAS.queijo.dano and absf(v.pos.x - 12) < 0.5 and galo.vida == galo.d.vida and meu.vida == meu.d.vida, "o Queijo bate uma vez em quem anda no chão, sem o levar à frente, e poupa os meus")
	_ver(v.lento > 0 and meu.lento <= 0 and galo.lento <= 0, "o rasto abranda só os inimigos no chão")
	for i in 110:
		p.passo()
	_ver(p.rastos.is_empty(), "o rasto desaparece")
	p = _nova()
	var arpoador := p._nova("baleeiro", Cartas.CARTAS.baleeiro, 0, Vector2(13.8, 7))
	var perto_dele := p._nova("caretos", Cartas.CARTAS.caretos, 1, Vector2(16.0, 6))
	gigante = p._nova("adamastor", Cartas.CARTAS.adamastor, 1, Vector2(18.5, 7.4))
	for i in 11:
		p.passo()
	_ver(arpoador.fisga == gigante and not gigante.puxado and not arpoador.anda, "o Baleeiro pára, arma o braço e escolhe o inimigo mais afastado")
	for i in 4:
		p.passo()
	_ver(gigante.puxado and gigante.vida == gigante.d.vida - 90, "o arpão acerta e magoa")
	for i in 20:
		p.passo()
	_ver(not gigante.puxado and gigante.pos.distance_to(arpoador.pos) < 2.2 and gigante.pos.x <= Partida.MARGEM_E + 0.1 and perto_dele.vida <= perto_dele.d.vida, "puxa-o por cima do rio até ao pé dele, em chão firme")
	_ver(arpoador.salto > 7 and arpoador.fisga == null, "espera antes de lançar outra vez")
	p = _nova()
	arpoador = p._nova("baleeiro", Cartas.CARTAS.baleeiro, 0, Vector2(13.8, 7))
	v = p._nova("viriato", Cartas.CARTAS.viriato, 1, Vector2(18.5, 7))
	while not v.puxado and p.t < 3:
		p.passo()
	arpoador.vida = 0
	for i in 25:
		p.passo()
	_ver(not v.puxado and Partida._margem(v.pos.x) != 0 and v.vida > 0, "se o Baleeiro cair a meio, o inimigo não fica na água")
	p = _nova()
	arpoador = p._nova("baleeiro", Cartas.CARTAS.baleeiro, 0, Vector2(20.5, 2.5))
	for i in 60:
		p.passo()
	_ver(arpoador.fisga == null and p.torres(1).all(func(u): return u.pos.x > 24), "não puxa torres")
	p = _nova()
	var alvo_fixo := p._nova("viriato", Cartas.CARTAS.viriato, 1, Vector2(5.5, 7))
	alvo_fixo.chegada = 99.0
	for u in p.tropas:
		if u.tipo == "guarita":
			u.espera = 999.0
	for i in 60:
		p.passo()
	_ver(alvo_fixo.vida == alvo_fixo.d.vida, "o castelo não defende com as duas guaritas de pé")
	p.torres(0).filter(func(u): return u.tipo == "guarita")[0].vida = 0
	for i in 60:
		p.passo()
	_ver(alvo_fixo.vida < alvo_fixo.d.vida, "o castelo defende depois de cair uma guarita")
	p = _nova()
	p.t = 179.9
	p.torres(1).filter(func(u): return u.tipo == "guarita")[0].vida = 0
	_ver(not p.energia_dupla(), "energia normal no tempo normal")
	for i in 10:
		p.passo()
	_ver(p.energia_dupla() and not p.acabou and p.tempo_restante() > 89, "o minuto e meio final começa sempre, com energia a dobrar")
	p.t = 269.99
	p.passo()
	_ver(p.vencedor == 0 and p.motivo == "torres", "no fim ganha quem derrubou mais torres")
	p = _nova()
	p.torres(0)[0].vida = 500
	p.torres(1)[2].vida = 501
	p.t = 269.99
	p.passo()
	_ver(p.vencedor == 1 and p.motivo == "vida", "empatados em torres, perde quem tem a torre com menos vida")
	p = _nova()
	gigante = p._nova("adamastor", Cartas.CARTAS.adamastor, 0, Vector2(13, 2.5))
	var outro := p._nova("adamastor", Cartas.CARTAS.adamastor, 1, Vector2(19, 2.5))
	for i in 12 * 30:
		p.passo()
	_ver(gigante.pos.x > 18 and outro.pos.x < 14, "dois Adamastores de frente numa ponte passam um pelo outro")
	p = _nova()
	gigante = p._nova("adamastor", Cartas.CARTAS.adamastor, 0, Vector2(9, 2.5))
	m = p._nova("mister", Cartas.CARTAS.mister, 1, Vector2(12, 2.5))
	for i in 9 * 30:
		m.vida = m.d.vida
		p.passo()
	_ver(gigante.pos.x > 13.5, "o Adamastor afasta para o lado quem está à frente")
	for x in [15.7, 16.3]:
		p = _nova()
		p.t = 31.9  # a maré sobe aos 32 s
		v = p._nova("viriato", Cartas.CARTAS.viriato, 0, Vector2(x, 7))
		var salto_maior := 0.0
		for i in 30:
			p.passo()
			salto_maior = maxf(salto_maior, v.pos.distance_to(v.antes))
		_ver(not p.mare_baixa() and (v.pos.x <= Partida.MARGEM_E if x < 16 else v.pos.x >= Partida.MARGEM_D) and salto_maior < 0.13, "a maré a subir leva quem está no meio para a margem mais próxima (%.1f)" % x)
	p = _nova()
	arpoador = p._nova("baleeiro", Cartas.CARTAS.baleeiro, 0, Vector2(13.8, 5))
	v = p._nova("viriato", Cartas.CARTAS.viriato, 1, Vector2(18, 5))
	while not v.puxado and p.t < 3:
		p.passo()
	for i in 30:
		p.passo()
	_ver(not v.puxado and v.pos.x <= Partida.MARGEM_E + 0.1, "a corda do Baleeiro atravessa o rio mesmo longe das pontes")
	p = _nova()  # o alvo está parado numa ponte e a tropa do outro lado do campo
	v = p._nova("viriato", Cartas.CARTAS.viriato, 1, Vector2(16, 2.5))
	v.chegada = 99.0
	var corredor := p._nova("caretos", Cartas.CARTAS.caretos, 0, Vector2(14.5, 6))
	corredor.alvo = v
	var voltas := 0
	var sentido := 0.0
	for i in 5 * 30:
		p.passo()
		var dx := corredor.pos.x - corredor.antes.x
		if corredor.anda and absf(dx) > 0.01:
			voltas += int(sentido * dx < 0)
			sentido = signf(dx)
	_ver(voltas < 3 and v.vida < v.d.vida, "quem persegue um inimigo numa ponte vai direito a essa ponte")
	p = _nova()  # caso visto a jogar: o Craque entre o castelo e uma Caravela encostada
	c = p._nova("craque", Cartas.CARTAS.craque, 1, Vector2(30.813, 5.888))
	var barco := p._nova("caravela", Cartas.CARTAS.caravela, 1, Vector2(30.03, 4.99))
	barco.edificio = true
	for i in 8 * 30:
		p.passo()
	_ver(c.pos.x < 28, "ninguém fica entalado entre dois edifícios")
	# o enchimento das cartas e da energia acompanha cada passo até ao fim, sem parar no último ponto
	var parte: Callable = load("res://scripts/mao.gd").parte
	var certo := true
	for custo in range(1, 11):
		for k in range(1, custo * 78):  # 78 passos dão um ponto de energia
			var falta := 1.0 - k / (custo * 78.0)
			for caso in [[Rect2(300, 570, 108, 138), 14, Vector2(1, falta)], [Rect2(300, 570, 108, 138), 3, Vector2(1, falta)], [Rect2(804, 675, 22.4, 18), 5, Vector2(maxf(falta, 0.01), 1)]]:
				var pontos: PackedVector2Array = parte.callv(caso)
				var fim: Vector2 = caso[0].position + caso[0].size * caso[2]
				var y := 0.0
				var x := 0.0
				for q in pontos:
					x = maxf(x, q.x)
					y = maxf(y, q.y)
				certo = certo and (absf(x - fim.x) if caso[1] == 5 else absf(y - fim.y)) < 0.01 and not Geometry2D.triangulate_polygon(pontos).is_empty()
	_ver(certo, "as cartas enchem sem parar até ficarem disponíveis")
	quit(1 if falhas else 0)
