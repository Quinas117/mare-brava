extends SceneTree
## Confirma, sem ecrã, que todos os sons existem, que as versões vão variando e que os sons importantes nunca ficam calados.
## Corre com: godot --headless --path . -s res://testes/sons.gd
var falhas := 0

func _initialize() -> void:
	_correr()

func _ver(certo: bool, o_que: String) -> void:
	print("certo: " if certo else "FALHOU: ", o_que)
	if not certo:
		falhas += 1

func _tocam(s: Sons, f: String) -> int:
	return s._vozes.filter(func(v: AudioStreamPlayer) -> bool: return v.playing and v.stream == s._efeitos[f]).size()

func _a_falar(s: Sons) -> Array:
	return s._bocas.filter(func(b: AudioStreamPlayer) -> bool: return b.playing)

func _correr() -> void:
	var s := Sons.new()
	root.add_child(s)
	await process_frame
	_ver(s._efeitos.values().all(func(x: AudioStream) -> bool: return x != null), "os %d ficheiros de efeitos abrem" % s._efeitos.size())
	_ver(s._musicas.values().all(func(x: AudioStreamOggVorbis) -> bool: return x != null and x.loop), "as músicas abrem e repetem")
	for quem in Cartas.CARTAS.keys() + Cartas.TORRES.keys():
		if not Sons.VERSOES.has(Sons.GOLPES.get(quem, "toque")):
			_ver(false, "golpe de " + quem)
	var antes := ""
	var repetiu := false
	for i in 200:
		var agora := s._escolher("canhao", Sons.VERSOES.canhao)
		repetiu = repetiu or agora == antes
		antes = agora
	_ver(not repetiu, "nunca repete a mesma versão duas vezes seguidas")
	s.acontecer({"tipo": "golpe", "pos": Vector2(2, 3), "quem": "guarita", "forte": false})
	_ver(s._vozes.any(func(v: AudioStreamPlayer) -> bool: return v.playing and v.bus == "Esquerda"), "um golpe à esquerda ouve-se à esquerda")
	for v in s._vozes:
		v.stream = s._efeitos["vitoria"]
		v.set_meta("importante", false)
		v.play()
	s.tocar("carta")
	_ver(_tocam(s, "carta1") + _tocam(s, "carta2") + _tocam(s, "carta3") == 0, "com as vozes ocupadas, um som pequeno espera")
	s.acontecer({"tipo": "torre", "pos": Vector2(30, 7), "quem": "castelo", "lado": 1})
	_ver(_tocam(s, "torre_cai1") + _tocam(s, "torre_cai2") == 1, "com as vozes ocupadas, a queda de uma torre ouve-se")
	_ver(Cartas.CARTAS.keys().all(func(c: String) -> bool: return Sons.FALAS.has(c)) and s._falas.values().all(func(x: AudioStream) -> bool: return x != null), "todas as cartas têm falas e os %d ficheiros abrem" % s._falas.size())
	var p := Partida.new(1, [Cartas.BARALHO, Cartas.BARALHO])
	p.energia = [10.0, 10.0]
	var carta: String = p.mao[0][0]
	_ver(p.jogar(0, 0, Vector2(8, 7)), "a carta entra em campo")
	for e in p.eventos:
		s.acontecer(e)
	_ver(_a_falar(s).size() == 1 and _a_falar(s)[0].stream in [s._falas[carta + "1"], s._falas[carta + "2"]], "a carta que entrou diz uma fala sua")
	s.acontecer({"tipo": "fala", "pos": Vector2(24, 7), "quem": "padeira", "lado": 1})
	_ver(s._bocas[0].volume_db < 0.0, "a carta do adversário fala mais baixo")
	await create_timer(0.3).timeout
	_ver(_a_falar(s).size() == 1 and _a_falar(s)[0].stream in [s._falas.padeira1, s._falas.padeira2], "a fala nova cala a anterior")
	for i in 3:  # muitas de seguida: a última tem de se ouvir até ao fim
		s.falar("viriato")
	await create_timer(0.3).timeout
	_ver(_a_falar(s).size() == 1 and s._bocas[0].playing and s._bocas[0].volume_db == 0.0, "com várias cartas de seguida, ouve-se só a última")
	s.tocar("vitoria")
	s.musica("menu")
	_ver(not s._musica.playing, "a música espera pelo som da vitória")
	s.musica("partida")
	_ver(s._musica.playing, "começar outra partida logo a seguir não fica à espera")
	print("falhas: ", falhas)
	s.free()
	quit(1 if falhas else 0)
