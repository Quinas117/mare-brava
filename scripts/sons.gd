class_name Sons
extends Node
## Música, mar e efeitos. Os ficheiros são feitos por ferramentas/sons.py com gravações em domínio público
## (origens em sons/LICENCAS.md). O volume de cada som vem certo no ficheiro: afina-se lá, não aqui.

const FICHEIRO := "user://opcoes.cfg"
const VOZES := 18
const GOLPES := {"craque": "remate", "padeira": "pa", "caretos": "chocalho", "adamastor": "gigante", "mister": "apito", "viriato": "espada",
	"galo": "pau", "fadista": "fado", "sebastiao": "espada", "sardinhas": "peixe", "varina": "peixe", "baleeiro": "pau", "zepovinho": "bofetada", "forcados": "encontrao", "guarita": "canhao", "castelo": "canhao", "caravela": "canhao"}
## Quantas versões tem cada som. Nunca toca duas vezes seguidas a mesma.
const VERSOES := {"remate": 3, "remate_forte": 2, "toque": 4, "partir": 3, "cair": 3, "torre_cai": 2, "canhao": 3, "pa": 3, "espada": 3, "pau": 3,
	"chocalho": 3, "gigante": 2, "peixe": 3, "fado": 3, "apito": 1, "galo": 1, "eletrico": 1, "cura": 1, "molho": 1, "nevoa": 1, "carta": 3, "erro": 1, "clique": 2, "toma": 1, "queijo": 1, "arpao": 1, "bofetada": 3, "encontrao": 3,
	"mare_sobe": 1, "mare_desce": 1, "sino": 1, "acordar": 1, "vitoria": 1, "derrota": 1, "gaivota": 2}
## Sons que têm de se ouvir: com as vozes todas ocupadas, calam o mais antigo dos outros.
const IMPORTANTES := ["torre_cai", "sino", "acordar", "vitoria", "derrota", "mare_sobe", "mare_desce", "remate_forte", "galo", "erro"]
## Quantas falas tem cada carta, em sons/falas/<carta><número>.ogg. Diz uma da primeira vez que entra em campo, em cada partida.
const FALAS := {"craque": 2, "padeira": 2, "caretos": 2, "adamastor": 2, "mister": 2, "viriato": 2, "galo": 2, "fadista": 2, "sardinhas": 2,
	"eletrico": 2, "caravela": 2, "pastel": 2, "francesinha": 2, "sebastiao": 2, "zepovinho": 2, "forcados": 2, "varina": 2, "queijo": 2, "baleeiro": 2}
const FALA_INIMIGA := -7.0  # as cartas do adversário falam mais baixo, em decibéis
const FALA_ABAFADA := -9.0  # uma fala minha enquanto outra carta fala por cima
const FALA_INIMIGA_ABAFADA := -10.0
const BOCAS := 8  # quatro cartas de cada lado: a energia não chega para mais dentro do tempo de uma fala
const FINAIS := {"vitoria": 4.2, "derrota": 3.2}  # segundos que a música espera depois destes sons
const DITO := -8.0  # quanto baixa a música enquanto alguém fala na apresentação ou na lição
const LADOS := {"Esquerda": -0.55, "Meio": 0.0, "Direita": 0.55}

var volume := {"Musica": 0.6, "Efeitos": 0.8, "Vozes": 0.9}
var mudo := false
var _efeitos := {}
var _vozes: Array[AudioStreamPlayer] = []
var _falas := {}
var _bocas: Array[AudioStreamPlayer] = []  # quem diz as falas, da mais recente para a mais antiga
var _dita := AudioStreamPlayer.new()  # falas da apresentação e da lição
var _ultima := {}
var _versao := {}
var _musicas := {}
var _musica: AudioStreamPlayer
var _qual := ""
var _espera := 0.0
var gaivotas := true        # se a arena que se vê as tem
var _gaivota := 8.0
var _ar: AudioStreamPlayer   # mar, vento ou lava, conforme a arena

func _ready() -> void:
	for canal in volume:
		_canal(canal, "Master")
	for lado in LADOS:
		_canal(lado, "Efeitos")
		if LADOS[lado] != 0.0:
			var pan := AudioEffectPanner.new()
			pan.pan = LADOS[lado]
			AudioServer.add_bus_effect(AudioServer.get_bus_index(lado), pan)
	if AudioServer.get_bus_effect_count(0) == 0:  # muitos golpes juntos não estalam
		var limite := AudioEffectHardLimiter.new()
		limite.ceiling_db = -1.0
		AudioServer.add_bus_effect(0, limite)
	for nome in VERSOES:
		for i in range(1, VERSOES[nome] + 1):
			var f: String = nome if VERSOES[nome] == 1 else nome + str(i)
			_efeitos[f] = load("res://sons/%s.wav" % f)
	for quem in FALAS:
		for i in range(1, FALAS[quem] + 1):
			_falas[quem + str(i)] = load("res://sons/falas/%s%d.ogg" % [quem, i])
	for i in BOCAS:
		var b := AudioStreamPlayer.new()
		b.bus = "Vozes"
		add_child(b)
		_bocas.append(b)
	_dita.bus = "Vozes"
	add_child(_dita)
	for nome in ["menu", "partida", "final"]:
		_musicas[nome] = _ciclo("musica_" + nome)
	for i in VOZES:
		var v := AudioStreamPlayer.new()
		add_child(v)
		_vozes.append(v)
	_musica = AudioStreamPlayer.new()
	_musica.bus = "Musica"
	add_child(_musica)
	_ler()
	_soprar("ambiente", 0.0)

## O que se ouve à volta de uma arena. Muda enquanto a maré tapa o ecrã.
func ambiente(arena: int) -> void:
	gaivotas = Arenas.DADOS[arena].gaivotas
	var nome: String = Arenas.DADOS[arena].get("som", "ambiente")
	if _ar.get_meta("nome") == nome:
		return
	var antigo := _ar
	var sai := antigo.create_tween()
	sai.tween_property(antigo, "volume_db", -50.0, 0.8)
	sai.tween_callback(antigo.queue_free)
	_soprar(nome, 0.8)

func _soprar(nome: String, tempo: float) -> void:
	_ar = AudioStreamPlayer.new()
	_ar.stream = _ciclo(nome)
	_ar.bus = "Efeitos"
	_ar.set_meta("nome", nome)
	_ar.volume_db = -9.0 if tempo == 0.0 else -40.0
	add_child(_ar)
	_ar.play()
	if tempo > 0:
		_ar.create_tween().tween_property(_ar, "volume_db", -9.0, tempo)

func _canal(nome: String, saida: String) -> void:
	AudioServer.add_bus()
	AudioServer.set_bus_name(AudioServer.bus_count - 1, nome)
	AudioServer.set_bus_send(AudioServer.bus_count - 1, saida)

func _ciclo(nome: String) -> AudioStreamOggVorbis:
	var m: AudioStreamOggVorbis = load("res://sons/%s.ogg" % nome)
	m.loop = true
	return m

func _process(dt: float) -> void:
	_afinar_falas(dt)
	_abafar_musica(dt)
	_gaivota -= dt
	if _gaivota < 0:
		_gaivota = randf_range(14, 34)
		if gaivotas:
			tocar("gaivota", 1.0, randf_range(0, Partida.L))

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
	var sai := antiga.create_tween()
	sai.tween_property(antiga, "volume_db", -40.0, 0.7)
	sai.tween_callback(antiga.queue_free)
	var entra := _musica.create_tween()
	if _espera > 0:
		entra.tween_interval(_espera)
		entra.tween_callback(_musica.play)
	else:
		_musica.play()
	entra.tween_property(_musica, "volume_db", 0.0, 0.7)
	_espera = 0.0

## Toca um som. onde: posição no campo, de 0 (esquerda) a Partida.L (direita).
func tocar(nome: String, tom := 1.0, onde := Partida.L / 2) -> void:
	var agora := Time.get_ticks_msec()
	if agora - int(_ultima.get(nome, -1000)) < 70:  # evita sons iguais amontoados
		return
	var v := _livre(nome in IMPORTANTES)
	if v == null:
		return
	_ultima[nome] = agora
	_espera = FINAIS.get(nome, _espera)
	v.stream = _efeitos[_escolher(nome, VERSOES[nome])]
	v.bus = "Esquerda" if onde < Partida.L * 0.36 else ("Direita" if onde > Partida.L * 0.64 else "Meio")
	v.pitch_scale = tom * randf_range(0.96, 1.04)
	v.set_meta("importante", nome in IMPORTANTES)
	v.play()

## A carta diz uma das suas falas, sem cortar as que ainda se ouvem.
func falar(quem: String, inimiga := false) -> void:
	var boca: AudioStreamPlayer = _bocas.back()  # se estiverem todas a falar, é a mais antiga que se cala
	for b in _bocas:
		if not b.playing:
			boca = b
			break
	_bocas.erase(boca)
	_bocas.push_front(boca)
	boca.stream = _falas[_escolher(quem, FALAS[quem], "fala_")]
	boca.set_meta("inimiga", inimiga)
	boca.volume_db = FALA_INIMIGA if inimiga else 0.0
	boca.play()

## Fala de guiao.gd. Só se ouve uma de cada vez.
func dizer(nome: String) -> void:
	_dita.stream = _dito(nome)
	_dita.play()

func calar_dizer() -> void:
	_dita.stop()
	_dita.stream_paused = false

## Pára e retoma a fala, com a pausa.
func suspender(sim: bool) -> void:
	_dita.stream_paused = sim

func duracao(nome: String) -> float:
	return _dito(nome).get_length()

func _dito(nome: String) -> AudioStream:
	return load("res://sons/falas/%s.ogg" % nome)

## Baixa a música enquanto alguém fala.
func _abafar_musica(dt: float) -> void:
	var i := AudioServer.get_bus_index("Musica")
	var cheio := linear_to_db(maxf(0.01, volume.Musica))
	var certo := cheio + (DITO if _dita.playing and not _dita.stream_paused else 0.0)
	AudioServer.set_bus_volume_db(i, clampf(move_toward(AudioServer.get_bus_volume_db(i), certo, dt * 20.0), cheio + DITO, cheio))

func a_falar() -> bool:
	return _bocas.any(func(b: AudioStreamPlayer) -> bool: return b.playing)

## A carta mais recente fala com o volume normal e as outras baixam um pouco. Quando se cala, a anterior volta a subir.
func _afinar_falas(dt: float) -> void:
	var por_baixo := false
	for b in _bocas:
		if not b.playing:
			continue
		var inimiga: bool = b.get_meta("inimiga")
		var certo := FALA_INIMIGA if inimiga else 0.0
		if por_baixo:
			certo = FALA_INIMIGA_ABAFADA if inimiga else FALA_ABAFADA
		b.volume_db = move_toward(b.volume_db, certo, dt * (75.0 if certo < b.volume_db else 30.0))  # desce depressa, sobe devagar
		por_baixo = true

func _escolher(nome: String, n: int, grupo := "") -> String:
	if n == 1:
		return nome
	var chave := grupo + nome
	_versao[chave] = (int(_versao.get(chave, 0)) + randi_range(1, n - 1)) % n
	return nome + str(_versao[chave] + 1)

func _livre(importante: bool) -> AudioStreamPlayer:
	var velha: AudioStreamPlayer = null
	for v in _vozes:
		if not v.playing:
			return v
		if importante and not v.get_meta("importante") and (velha == null or v.get_playback_position() > velha.get_playback_position()):
			velha = v
	return velha

func acontecer(e: Dictionary) -> void:
	var x: float = e.pos.x
	match e.tipo:
		"golpe": tocar("remate_forte" if e.quem == "craque" and e.forte else GOLPES.get(e.quem, "toque"), 1.0, x)
		"toque": tocar("toque", 1.0, x)
		"fala": falar(e.quem, e.lado == 1)
		"entrada": tocar("carta", 1.0, x)
		"queda": tocar("peixe" if e.quem == "sardinhas" else "cair", 0.7 if e.quem in ["adamastor", "caravela"] else 1.0, x)
		"torre": tocar("torre_cai", 0.85 if e.quem == "castelo" else 1.0, x)
		"estrago": tocar("partir", (0.62 if e.quem == "castelo" else 0.72) - (0.08 if e.fase == 2 else 0.0), x)
		"renascer": tocar("galo", 1.0, x)
		"eletrico": tocar("eletrico", 1.0, x)
		"queijo": tocar("queijo", 1.0, x)
		"arpao": tocar("arpao", 1.0, x)
		"sardinha": tocar("peixe", 1.15, x)
		"cura": tocar("cura", 1.0, x)
		"molho_cai": tocar("molho", 1.0, x)
		"manguito": tocar("toma", 1.0, x)
		"pega": tocar("cair", 1.15, x)
		"some": tocar("nevoa", 1.0, x)
		"aparece":
			tocar("nevoa", 1.2, x)
			tocar("espada", 1.1, x)
		"mare": tocar("mare_desce" if e.baixa else "mare_sobe")
		"acordar": tocar("acordar", 1.0, x)
		"prolongamento": tocar("sino")
