extends SceneTree
## Corre partidas computador contra computador e procura erros de movimento:
## tropas encravadas, em cima da água com a maré cheia, e em vaivém à beira do canal.
## godot --headless --path . -s res://testes/percursos.gd -- [partidas] [primeira semente]
## Sai com código 1 se houver tropas encravadas ou na água, ou mais de um vaivém por cada 20 partidas.

const PARADO := 5.0    # segundos a tentar andar sem sair do sítio
const LONGE := 0.6     # casas que contam como sair do sítio
const VAIVEM := 9      # mudanças de sentido junto ao canal sem sair do sítio
const NA_AGUA := 1.0   # segundos seguidos com a água por cima dos pés

func _init() -> void:
	var arg := OS.get_cmdline_user_args()
	var partidas := int(arg[0]) if arg.size() > 0 else 20
	var base := int(arg[1]) if arg.size() > 1 else 0
	var encravadas := []
	var molhadas := []
	var vaivem := []
	for i in partidas:
		var r := RandomNumberGenerator.new()
		r.seed = base + i
		var ganho: float = Adversario.NIVEIS.bravo.ganho
		var p := Partida.new(base + i, [Adversario.baralho(r), Adversario.baralho(r)], [ganho, ganho])
		var ias := [Adversario.new(p, 0, "bravo"), Adversario.new(p, 1, "bravo")]
		var fichas := {}
		while not p.acabou:
			for ia in ias:
				ia.passo()
			p.passo()
			p.eventos.clear()
			var m := p.mare()
			for u in p.tropas:
				if u.edificio:
					continue
				if not fichas.has(u.id):
					fichas[u.id] = {"sitio": u.pos, "parado": 0.0, "pior": 0.0, "agua": 0.0, "molhada": 0.0, "sentido": Vector2.ZERO, "voltas": 0, "seguidas": 0, "tipo": u.tipo, "jogo": base + i, "t": 0.0, "quem": ""}
				var f: Dictionary = fichas[u.id]
				if not u.anda or u.pos.distance_to(f.sitio) > LONGE:
					f.sitio = u.pos
					f.parado = 0.0
					f.seguidas = 0
				else:
					f.parado += Partida.PASSO
					if f.parado > f.pior:
						f.pior = f.parado
						f.t = p.t
						f.quem = _a_frente(p, u)
				if not u.voa() and not u.puxado and Partida._margem(u.pos.x) == 0 and absf(u.pos.y - 7.0) < 2.0 and not m.baixa and m.nivel > 0.5:
					f.agua += Partida.PASSO
					f.molhada = maxf(f.molhada, f.agua)
				else:
					f.agua = 0.0
				var andou := u.pos - u.antes
				if u.anda and andou.length() > 0.01 and absf(u.pos.x - 16.0) < 3.0:
					if andou.dot(f.sentido) < 0:
						f.seguidas += 1
						f.voltas = maxi(f.voltas, f.seguidas)
					f.sentido = andou
		for f in fichas.values():
			if f.pior > PARADO:
				encravadas.append("%s %.0f s atrás de %s (jogo %d, aos %.0f s)" % [f.tipo, f.pior, f.quem, f.jogo, f.t])
			if f.molhada > NA_AGUA:
				molhadas.append("%s %.1f s (jogo %d)" % [f.tipo, f.molhada, f.jogo])
			if f.voltas >= VAIVEM:
				vaivem.append("%s %d voltas (jogo %d)" % [f.tipo, f.voltas, f.jogo])
	print("%d partidas" % partidas)
	for par in [["encravadas mais de %.0f s" % PARADO, encravadas], ["em cima da água", molhadas], ["em vaivém", vaivem]]:
		print("%s: %d" % [par[0], par[1].size()])
		for x in par[1]:
			print("  " + x)
	quit(0 if encravadas.is_empty() and molhadas.is_empty() and vaivem.size() <= ceili(partidas / 20.0) else 1)

func _a_frente(p: Partida, u: Tropa) -> String:
	for e in p.tropas:
		if e != u and e.voa() == u.voa() and e.pos.distance_to(u.pos) < u.raio + e.raio + 0.1:
			return e.tipo + (" amigo" if e.lado == u.lado else " inimigo")
	return "ninguém"
