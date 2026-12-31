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

func _calar_todas(s: Sons) -> void:
	for b in s._bocas:
		b.stop()

## A carta diz a sua segunda fala. Devolve quem a está a dizer.
func _falar(s: Sons, quem: String, inimiga: bool) -> AudioStreamPlayer:
	s._versao["fala_" + quem] = 0  # a seguir à primeira vem sempre a segunda
	s.falar(quem, inimiga)
	return _a_falar(s).filter(func(b: AudioStreamPlayer) -> bool: return b.stream == s._falas[quem + "2"])[0]

## Espera pelo fim de uma fala e pelo tempo que as outras levam a subir.
func _esperar_que_acabe(boca: AudioStreamPlayer) -> void:
	while boca.playing:
		await process_frame
	await create_timer(0.4).timeout

func _correr() -> void:
	var s := Sons.new()
	root.add_child(s)
	await process_frame
	_ver(s._efeitos.values().all(func(x: AudioStream) -> bool: return x != null), "os %d ficheiros de efeitos abrem" % s._efeitos.size())
	_ver(Guiao.FALAS.keys().all(func(x: String) -> bool: return s.duracao(x) > 0.4), "as %d falas da apresentação e da lição abrem" % Guiao.FALAS.size())
	_ver(s._musicas.values().all(func(x: AudioStreamOggVorbis) -> bool: return x != null and x.loop), "as músicas abrem e repetem")
	for qual in Arenas.DADOS.size():
		s.ambiente(qual)
		_ver(s._ar.playing and s._ar.stream.loop and s._ar.get_meta("nome") == Arenas.DADOS[qual].get("som", "ambiente") and s.gaivotas == Arenas.DADOS[qual].gaivotas, "%s: ouve-se o seu ambiente" % Arenas.DADOS[qual].nome)
	for quem in Cartas.CARTAS.keys() + Cartas.TORRES.keys():
		var luta: bool = Cartas.TORRES.has(quem) or Cartas.CARTAS[quem].has("ritmo")
		if luta and not Sons.GOLPES.has(quem) or not Sons.VERSOES.has(Sons.GOLPES.get(quem, "toque")):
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
	_calar_todas(s)
	var minha := _falar(s, "padeira", false)  # uma fala comprida
	await create_timer(0.3).timeout
	var ia_em := minha.get_playback_position()
	var dele := _falar(s, "mister", true)  # uma curta por cima
	_ver(is_equal_approx(dele.volume_db, Sons.FALA_INIMIGA), "a carta que entra por cima fala logo com o volume dela")
	await create_timer(0.3).timeout
	# a posição anda aos saltos de quase 0,1 s, com o tamanho do bloco de som: compara-se com a de antes, não com um tempo certo
	_ver(minha != dele and minha.playing and minha.stream == s._falas["padeira2"] and minha.get_playback_position() > ia_em and dele.playing, "a carta do adversário não corta a que já estava a falar")
	_ver(minha.volume_db < -3.0 and minha.volume_db > -12.0, "a que já falava baixa um pouco, mas continua a ouvir-se")
	await _esperar_que_acabe(dele)
	_ver(minha.playing and is_zero_approx(minha.volume_db), "quando a outra se cala, a primeira volta a subir")
	_calar_todas(s)
	dele = _falar(s, "padeira", true)
	await create_timer(0.3).timeout
	minha = _falar(s, "mister", false)
	await create_timer(0.3).timeout
	_ver(dele.playing and dele.volume_db < Sons.FALA_INIMIGA - 1.0 and dele.volume_db > -14.0, "a do adversário também só baixa um pouco")
	await _esperar_que_acabe(minha)
	_ver(dele.playing and is_equal_approx(dele.volume_db, Sons.FALA_INIMIGA), "e também volta a subir")
	_calar_todas(s)
	for quem in ["craque", "viriato", "galo", "fadista"]:
		s.falar(quem)
		s.falar(quem, true)
	await create_timer(0.3).timeout
	_ver(_a_falar(s).size() == 8, "com quatro cartas de cada lado ao mesmo tempo, ninguém é cortado")
	s.tocar("vitoria")
	s.musica("menu")
	_ver(not s._musica.playing, "a música espera pelo som da vitória")
	s.musica("partida")
	_ver(s._musica.playing, "começar outra partida logo a seguir não fica à espera")
	print("falhas: ", falhas)
	s.free()
	quit(1 if falhas else 0)
