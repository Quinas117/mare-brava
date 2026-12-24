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
		var agora := s._escolher("canhao")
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
	s.tocar("vitoria")
	s.musica("menu")
	_ver(not s._musica.playing, "a música espera pelo som da vitória")
	s.musica("partida")
	_ver(s._musica.playing, "começar outra partida logo a seguir não fica à espera")
	print("falhas: ", falhas)
	s.free()
	quit(1 if falhas else 0)
