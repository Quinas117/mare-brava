class_name Sons
extends Node
## Música e efeitos. Todos os ficheiros são originais, criados por ferramentas/sons.py.

const FICHEIRO := "user://opcoes.cfg"
const VOZES := 14
const GOLPES := {"craque": "remate", "padeira": "pa", "caretos": "pau", "adamastor": "gigante", "mister": "apito", "viriato": "espada",
	"galo": "pau", "fadista": "fado", "sardinhas": "toque", "guarita": "canhao", "castelo": "canhao", "caravela": "canhao"}
## Volume de cada som em decibéis, quando não é 0.
const AJUSTE := {"canhao": -11.0, "toque": -9.0, "pau": -7.0, "apito": -13.0, "fado": -6.0, "partir": -4.0, "espada": -5.0, "remate": -3.0, "pa": -4.0, "clique": -6.0}

var volume := {"Musica": 0.6, "Efeitos": 0.8}
var mudo := false
var _efeitos := {}
var _vozes: Array[AudioStreamPlayer] = []
var _ultima := {}
var _musicas := {}
var _musica: AudioStreamPlayer
var _qual := ""

func _ready() -> void:
	for canal in volume:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, canal)
	for nome in ["remate", "remate_forte", "toque1", "toque2", "toque3", "partir", "torre_cai", "canhao", "pa", "espada", "pau", "gigante", "fado", "apito", "galo", "eletrico", "cura", "carta", "erro", "clique", "mare_sobe", "mare_desce", "sino", "acordar", "vitoria", "derrota"]:
		_efeitos[nome] = load("res://sons/%s.wav" % nome)
	for nome in ["menu", "partida", "final"]:
		var m: AudioStreamOggVorbis = load("res://sons/musica_%s.ogg" % nome)
		m.loop = true
		_musicas[nome] = m
	for i in VOZES:
		var v := AudioStreamPlayer.new()
		v.bus = "Efeitos"
		add_child(v)
		_vozes.append(v)
	_musica = AudioStreamPlayer.new()
	_musica.bus = "Musica"
	add_child(_musica)
	_ler()

func _ler() -> void:
	var f := ConfigFile.new()
	if f.load(FICHEIRO) == OK:
		for canal in volume:
			volume[canal] = clampf(float(f.get_value("som", canal, volume[canal])), 0, 1)
		mudo = bool(f.get_value("som", "mudo", false))
	_aplicar()

func _aplicar() -> void:
	for canal in volume:
		var i := AudioServer.get_bus_index(canal)
		AudioServer.set_bus_mute(i, mudo or volume[canal] < 0.01)
		AudioServer.set_bus_volume_db(i, linear_to_db(maxf(0.01, volume[canal])))

func mudar(canal: String, valor: float) -> void:
	volume[canal] = valor
	_aplicar()

func calar(sim: bool) -> void:
	mudo = sim
	_aplicar()
	guardar()

func guardar() -> void:
	var f := ConfigFile.new()
	f.load(FICHEIRO)  # mantém as outras opções
	for canal in volume:
		f.set_value("som", canal, volume[canal])
	f.set_value("som", "mudo", mudo)
	f.save(FICHEIRO)

func musica(qual: String) -> void:
	if qual == _qual:
		return
	_qual = qual
	var antiga := _musica
	_musica = AudioStreamPlayer.new()
	_musica.bus = "Musica"
	_musica.stream = _musicas[qual]
	_musica.volume_db = -30
	add_child(_musica)
	_musica.play()
	var tw := create_tween().set_parallel()
	tw.tween_property(_musica, "volume_db", 0.0, 0.7)
	tw.tween_property(antiga, "volume_db", -40.0, 0.7)
	tw.chain().tween_callback(antiga.queue_free)

func tocar(nome: String, tom := 1.0) -> void:
	var agora := Time.get_ticks_msec()
	if agora - int(_ultima.get(nome, -1000)) < 70:  # evita sons iguais amontoados
		return
	_ultima[nome] = agora
	var ficheiro := nome + str(randi_range(1, 3)) if nome == "toque" else nome
	var livre: AudioStreamPlayer = null
	for v in _vozes:
		if not v.playing:
			livre = v
			break
	if livre == null:
		return
	livre.stream = _efeitos[ficheiro]
	livre.volume_db = AJUSTE.get(nome, 0.0)
	livre.pitch_scale = tom * randf_range(0.94, 1.06)
	livre.play()

func acontecer(e: Dictionary) -> void:
	match e.tipo:
		"golpe": tocar("remate_forte" if e.quem == "craque" and e.forte else GOLPES.get(e.quem, "toque"))
		"toque": tocar("toque")
		"entrada": tocar("carta")
		"queda": tocar("partir", 0.7 if e.quem == "adamastor" else 1.0)
		"torre": tocar("torre_cai", 0.8 if e.quem == "castelo" else 1.0)
		"renascer": tocar("galo")
		"eletrico": tocar("eletrico")
		"cura": tocar("cura")
		"mare": tocar("mare_desce" if e.baixa else "mare_sobe")
		"acordar": tocar("acordar")
		"prolongamento": tocar("sino")
