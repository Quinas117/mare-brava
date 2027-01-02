class_name Realista
extends RefCounted
## Luz, materiais, arena e figuras. As figuras são vestidas em gente.gd.

const PASTA := "res://realista/"
const FIGURAS := ["craque", "padeira", "viriato", "mister", "caretos", "fadista", "adamastor", "galo", "sardinhas", "eletrico", "caravela", "pastel", "francesinha", "sebastiao", "zepovinho", "forcados", "varina", "queijo", "baleeiro"]
const TORRES := ["guarita", "castelo"]
const SEM_SOMBRA := ["chao", "calcada", "pedra_molhada", "vidro", "candeeiro", "porta_a", "porta_b", "porta_c", "festa", "chao_douro", "lajes", "terra", "uva", "xisto", "vinho", "chao_serra", "chao_vulcao", "brasa", "lava_rio"]
const TAMANHO := 1.85      # as figuras são maiores do que as casas, para se lerem de cima
const ESCALA := {"adamastor": 1.28, "galo": 1.2, "caretos": 0.9, "sardinhas": 1.35, "francesinha": 1.45, "forcados": 0.95, "queijo": 1.15}  # por cima de TAMANHO
const ANEL := {"adamastor": 1.5, "caravela": 1.6, "sardinhas": 0.6, "caretos": 0.75, "forcados": 0.8}  # raio do anel da equipa
const DE_TERESA := -1      # número de "arena" do modelo que só traz o castelo de D. Teresa
const CICLOS := ["parado", "correr", "pega", "ralhar"]  # animações que se repetem
const BOLA := Vector3(-0.26, 0.115, 0.32)  # onde está a bola quando o Craque está parado
const TOQUE := 0.45        # altura do passo do Craque em que o pé direito toca na bola
const CONTACTO := 0.4      # segundo da animação "atacar" em que o golpe acerta
const LARGA := 0.26        # segundo da animação "arpao" em que ele abre a mão
const CHAO := 0.72         # segundo da animação "aterrar" em que os pés tocam no chão; o mesmo número está em ferramentas/gente/golpes.py
const ENCOLHE := {"spine_01": 11.0, "spine_03": 14.0, "head": 10.0}  # graus que cada osso cede a uma pancada
const PANCADA := 0.34      # segundos que dura a reação

static var _feitos := {}
static var _arenas := {}   # modelo de cada arena, por número
static var _partidas := {} # torres estragadas de cada arena, por número
static var _livres := {}   # figuras já feitas, à espera de entrar em campo
static var _ruido: NoiseTexture2D

static func tex(n: String) -> Texture2D:
	return load(PASTA + "tex/" + n)

static func _nuvem_ruido(freq: float, oitavas: int, relevo := 0.0) -> NoiseTexture2D:
	var r := NoiseTexture2D.new()
	r.seamless = true
	r.generate_mipmaps = true
	if relevo > 0:
		r.as_normal_map = true
		r.bump_strength = relevo
	var f := FastNoiseLite.new()
	f.frequency = freq
	f.fractal_octaves = oitavas
	r.noise = f
	return r

static func ruido() -> NoiseTexture2D:
	if _ruido == null:
		_ruido = _nuvem_ruido(0.012, 5)
	return _ruido

## Solta o que ficou guardado, ao fechar o jogo.
static func arrumar() -> void:
	for a in _arenas.values():
		a.free()
	_arenas.clear()
	for a in _partidas.values():
		a.free()
	_partidas.clear()
	for lista in _livres.values():
		for f in lista:
			f.free()
	_livres.clear()
	_feitos.clear()
	Gente.arrumar()
	_ruido = null

# --- luz -------------------------------------------------------------------

## O que é ligado ou desligado está em qualidade.gd.
static func ambiente() -> Environment:
	var e := Environment.new()
	var p := PanoramaSkyMaterial.new()
	p.panorama = load(PASTA + "ceu.hdr")
	e.sky = Sky.new()
	e.sky.sky_material = p
	e.sky_rotation = Vector3(0, deg_to_rad(150), 0)
	e.background_mode = Environment.BG_SKY
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 0.7
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = 0.95
	e.ssao_radius = 0.7
	e.ssao_intensity = 2.2
	e.glow_intensity = 0.35
	e.glow_bloom = 0.02
	e.adjustment_enabled = true
	e.adjustment_saturation = 1.08
	e.adjustment_contrast = 1.16
	e.sdfgi_min_cell_size = 0.2
	e.sdfgi_use_occlusion = true
	return e

static func sol() -> DirectionalLight3D:
	var s := DirectionalLight3D.new()
	s.rotation_degrees = Vector3(-46, -40, 0)
	s.light_color = Arenas.DADOS[0].sol
	s.light_energy = Arenas.DADOS[0].forca
	s.shadow_enabled = true
	s.directional_shadow_max_distance = 90
	return s

# --- materiais -------------------------------------------------------------

static func _pbr(n: String, escala: float, tinta := Color.WHITE, forca := 1.0, por_vertice := true) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_texture = tex(n + "_diff.jpg")
	m.albedo_color = tinta
	m.vertex_color_use_as_albedo = por_vertice
	m.normal_enabled = true
	m.normal_texture = tex(n + "_nor_gl.jpg")
	m.normal_scale = forca
	m.ao_enabled = true
	m.ao_texture = tex(n + "_arm.jpg")
	m.roughness_texture = m.ao_texture
	m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	m.uv1_scale = Vector3.ONE * escala
	return m

static func _liso(cor: Color, rug: float, metal := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = cor
	m.roughness = rug
	m.metallic = metal
	return m

static func _aceso(cor: Color, forca: float) -> StandardMaterial3D:
	var m := _liso(cor, 0.4)
	m.emission_enabled = true
	m.emission = cor
	m.emission_energy_multiplier = forca
	return m

static func _por_vertice(rug: float, tinta: Color, relevo := "", escala := 1.0) -> StandardMaterial3D:
	var m := _liso(tinta, rug)
	m.vertex_color_use_as_albedo = true
	if relevo:
		m.normal_enabled = true
		m.normal_texture = tex(relevo + "_nor_gl.jpg")
		m.uv1_scale = Vector3.ONE * escala
	return m

static func sombreador(ficheiro: String, valores: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load(PASTA + ficheiro)
	for k in valores:
		m.set_shader_parameter(k, valores[k])
	return m

static func _ao_vento(valores: Dictionary) -> ShaderMaterial:
	return sombreador("vento.gdshader", valores)

static func _parede(cor: Color, az := "") -> ShaderMaterial:
	if not _feitos.has("reboco"):
		_feitos.reboco = _nuvem_ruido(0.02, 6, 5.0)
	var v := {"cor": cor, "ruido": ruido(), "relevo": _feitos.reboco}
	if az:
		v.vidrado = true
		v.azulejo = tex("azulejo_%s.png" % az)
	return sombreador("parede.gdshader", v)

static func material(n: String) -> Material:
	if not _feitos.has(n):
		_feitos[n] = _novo_material(n)
	return _feitos[n]

static func _novo_material(n: String) -> Material:
	match n:
		"pedra": return _pbr("pedra", 0.5, Color(0.92, 0.92, 0.9))
		"pedra_molhada":
			var pm := _pbr("pedra", 0.4, Color(0.5, 0.52, 0.48))
			pm.roughness = 0.55
			return pm
		"pedra_lisa": return _pbr("lisa", 0.23, Color(1.12, 1.08, 1.0), 0.7)
		"calcada": return _pbr("ondas", 1.0 / 2.4, Color.WHITE, 0.9)
		"madeira": return _pbr("tabuas", 0.7, Color(1.15, 1.0, 0.85))
		"madeira_escura": return _pbr("madeira", 0.6, Color(0.6, 0.5, 0.42))
		"porta_a": return _pbr("tabuas", 0.8, Color(0.18, 0.42, 0.3))
		"porta_b": return _pbr("tabuas", 0.8, Color(0.6, 0.16, 0.12))
		"porta_c": return _pbr("tabuas", 0.8, Color(0.16, 0.28, 0.55))
		"cal": return _parede(Color(0.80, 0.785, 0.74))
		"cal_ocre": return _parede(Color("d9a850"))
		"cal_rosa": return _parede(Color("cf8f7c"))
		"azulejo_a", "azulejo_b", "azulejo_c": return _parede(Color.WHITE, n.right(1))
		"vidro": return _liso(Color(0.02, 0.028, 0.035), 0.06)
		"candeeiro": return _liso(Color(0.75, 0.72, 0.62), 0.15)
		"ferro": return _por_vertice(0.45, Color(0.06, 0.062, 0.066), "lisa", 1.0)
		"ouro":
			var o := _por_vertice(0.3, Color(0.95, 0.63, 0.2))
			o.metallic = 0.85
			return o
		"joia": return _liso(Color(0.5, 0.02, 0.05), 0.4)
		"tapete_a": return _liso(Color("1c3f94"), 0.95)
		"tapete_b": return _liso(Color("a83a12"), 0.95)
		"cantaria": return sombreador("cantaria.gdshader", {"grao": tex("lisa_diff.jpg"), "grao_n": tex("lisa_nor_gl.jpg"), "ruido": ruido()})
		"corda": return _liso(Color(0.50, 0.37, 0.21), 0.95)
		"gelo": return _liso(Color(0.36, 0.44, 0.48), 0.25)
		"rede": return _por_vertice(0.95, Color(0.09, 0.20, 0.17), "malha", 3.0)
		"barro": return _por_vertice(0.9, Color(0.50, 0.21, 0.11), "lisa", 1.0)
		"pintada": return _por_vertice(0.48, Color.WHITE, "madeira", 0.6)
		"peixe": return _por_vertice(0.25, Color.WHITE)
		"pena": return _por_vertice(0.8, Color.WHITE)
		"pano": return _ao_vento({"geral": 0.02, "costas": Color(0.44, 0.42, 0.35)})
		"folha": return _ao_vento({"geral": 0.018, "ritmo": 2.2, "costas": Color(0.25, 0.35, 0.15)})
		"festa": return _ao_vento({"geral": 0.03, "solto": 0.16, "ritmo": 3.6, "costas": Color(0.5, 0.48, 0.42)})
		"vela": return _ao_vento({"solto": 0.16, "ritmo": 1.4, "costas": Color(0.45, 0.42, 0.35)})
		"gaivota": return sombreador("gaivota.gdshader", {})
		"peixes": return sombreador("peixes.gdshader", {})
		"nuvens": return sombreador("nuvens.gdshader", {"ruido": ruido()})
		"areia": return _pbr("calcada", 0.25, Color(1.5, 1.25, 0.85), 0.4, false)
		"bandeira_a", "bandeira_b":
			var cor := Color("1c3f94") if n.ends_with("a") else Color("c9881d")
			return _ao_vento({"cor": cor, "solto": 0.2, "ritmo": 4.5, "costas": cor.darkened(0.3)})
		"chao": return sombreador("chao.gdshader", {"azul": tex("chao_a.jpg"), "ocre": tex("chao_b.jpg"), "ruido": ruido()})
		"agua_0", "agua_1", "agua_2", "agua_3":
			var de: String = Arenas.DADOS[int(n.right(1))].get("agua_de", "")
			if de:
				return sombreador(de, {"ruido": ruido()})
			if not _feitos.has("onda"):
				_feitos.onda = _nuvem_ruido(0.018, 4, 6.0)
			var v := Arenas.agua(int(n.right(1)))
			v.merge({"onda": _feitos.onda, "ruido": ruido()})
			return sombreador("agua.gdshader", v)
		"chao_douro": return sombreador("chao_douro.gdshader", {"azul": tex("chao_douro_a.jpg"), "ocre": tex("chao_douro_b.jpg"), "relevo": tex("terreiro_nor_gl.jpg"), "ruido": ruido()})
		"xisto": return _pbr("xisto", 0.5, Color(1.12, 1.06, 1.0), 1.2)
		"xisto_torre": return _pbr("xisto", 0.62, Color(1.25, 1.16, 1.06), 1.3)  # à parte do "xisto" porque este faz sombra
		"vinho": return _por_vertice(0.12, Color.WHITE)
		"xisto_fino": return _pbr("lisa", 0.4, Color(0.50, 0.42, 0.33))
		"lajes": return _pbr("lajes", 0.25, Color.WHITE)
		"granito": return _pbr("lisa", 0.3, Color(1.0, 0.95, 0.86), 0.9)
		"terra": return _pbr("calcada", 0.35, Color(0.74, 0.57, 0.38), 0.8)
		"verga": return _por_vertice(0.9, Color(0.52, 0.36, 0.17))
		"uva": return _por_vertice(0.35, Color(0.13, 0.028, 0.10))
		"chao_serra", "chao_vulcao": return sombreador("chao_arena.gdshader", {"azul": tex(n + "_a.jpg"), "ocre": tex(n + "_b.jpg"), "relevo": tex(n + "_nor.jpg"), "ruido": ruido(), "rug": 0.72 if n == "chao_serra" else 0.6})
		"neve", "neve_chao":
			var nv := _por_vertice(0.75, Color(0.90, 0.94, 1.0), "calcada", 0.5)
			nv.normal_scale = 0.35
			return nv
		"gelo_claro": return _liso(Color(0.62, 0.80, 0.90), 0.12)
		"pedra_fria": return _pbr("pedra", 0.5, Color(0.80, 0.93, 1.12))
		"granito_f": return _pbr("lisa", 0.3, Color(0.82, 0.88, 0.96), 0.9)
		"penedo": return sombreador("penedo.gdshader", {"ruido": ruido(), "pedra": Vector3(0.17, 0.18, 0.20), "veio": Vector3(0.28, 0.275, 0.265), "topo": Vector3(0.80, 0.86, 0.94), "corte": 0.36})
		"penedo_b": return sombreador("penedo.gdshader", {"ruido": ruido(), "pedra": Vector3(0.045, 0.045, 0.05), "veio": Vector3(0.10, 0.09, 0.09), "topo": Vector3(0.10, 0.17, 0.04), "quanto": 0.5})
		"basalto": return _pbr("pedra", 0.6, Color(0.24, 0.24, 0.26), 1.2)
		"basalto_l": return _pbr("lisa", 0.3, Color(0.23, 0.23, 0.25), 0.9)
		"areia_p": return _pbr("calcada", 0.35, Color(0.24, 0.23, 0.24), 0.8)
		"caia": return _parede(Color(0.86, 0.85, 0.82))
		"monte": return sombreador("monte.gdshader", {"ruido": ruido()})
		"lava_rio": return sombreador("lava_rio.gdshader", {"ruido": ruido()})
		"luzquente": return _aceso(Color(1.0, 0.62, 0.25), 1.4)
		"brasa": return _aceso(Color(0.85, 0.035, 0.0), 1.0)
		"flocos": return sombreador("neve.gdshader", {})
		"fumo": return sombreador("fumo.gdshader", {"ruido": ruido()})
	if n.begins_with("cupula"):
		return sombreador("cupula.gdshader", {"ruido": ruido()})
	var t := _liso(Color.WHITE, 0.18 if n == "telha_a" else 0.75)
	t.vertex_color_use_as_albedo = true
	t.normal_enabled = true
	t.normal_texture = tex("lisa_nor_gl.jpg")
	t.normal_scale = 0.3
	if n == "telha_a":
		t.clearcoat_enabled = true
		t.clearcoat = 0.6
		t.clearcoat_roughness = 0.1
	return t

# --- arena -----------------------------------------------------------------

## Uma peça da arena: fixo, guarita_a, castelo_b, bandeira_a, ruina_b, ... As bandeiras estão só na primeira.
static func peca(nome: String, arena := 0) -> Node3D:
	if not _arenas.has(arena):
		_arenas[arena] = load(PASTA + ("castelo_teresa.glb" if arena == DE_TERESA else Arenas.DADOS[arena].modelo)).instantiate()
		_partidas[arena] = load(PASTA + ("estragos_teresa.glb" if arena == DE_TERESA else Arenas.DADOS[arena].estragos)).instantiate()  # já lidas quando a primeira torre se estragar
	var n: Node3D = _arenas[arena].get_node(nome).duplicate()
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var mt := String(m.name).get_slice("__", 1)
		m.material_override = material(mt)
		if mt in SEM_SOMBRA:
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return n

## Começa a ler o modelo de uma arena em segundo plano, para o jogo não parar quando ela aparecer.
static func pedir(arena: int) -> void:
	if not _arenas.has(arena):
		for f in [Arenas.DADOS[arena].modelo, Arenas.DADOS[arena].estragos]:
			ResourceLoader.load_threaded_request(PASTA + f)

static func a_ler(arena: int) -> bool:
	return not _arenas.has(arena) and [Arenas.DADOS[arena].modelo, Arenas.DADOS[arena].estragos].any(func(f): return ResourceLoader.load_threaded_get_status(PASTA + f) == ResourceLoader.THREAD_LOAD_IN_PROGRESS)

## Deita fora o modelo de uma arena. Os materiais ficam guardados.
static func largar(arena: int) -> void:
	if _arenas.has(arena):
		_arenas[arena].free()
		_arenas.erase(arena)
		_partidas[arena].free()
		_partidas.erase(arena)

## Veste uma torre com os estragos de uma fase: 0 inteira, 1 a meia vida, 2 perto do fim. Só troca as malhas, nos mesmos materiais.
static func estragar(t: Node3D, fase: int) -> void:
	var peca_: String = t.get_meta("torre")
	var arena: int = t.get_meta("modelo")
	for m: MeshInstance3D in t.find_children(peca_ + "__*", "MeshInstance3D", false, false):
		if not m.has_meta("inteira"):
			m.set_meta("inteira", m.mesh)
		var outra: MeshInstance3D = _partidas[arena].get_node_or_null("%s_%d/%s_%d__%s" % [peca_, fase, peca_, fase, String(m.name).get_slice("__", 1)]) if fase > 0 else null
		m.mesh = outra.mesh if outra != null else m.get_meta("inteira")

static func ruina(lado: int, arena: int) -> Node3D:
	return peca("ruina_" + "ab"[lado], Arenas.DADOS[arena].torres)

static func torre(tipo: String, lado: int, arena := 0) -> Node3D:
	var t: String = "ab"[lado]
	var modelo: int = arena if arena == DE_TERESA else Arenas.DADOS[arena].torres
	var n := peca(tipo + "_" + t, modelo)
	n.set_meta("torre", tipo + "_" + t)
	n.set_meta("modelo", modelo)
	if tipo == "castelo":
		n.rotation.y = 0.0 if lado == 0 else PI
		var b := peca("bandeira_" + t)
		b.name = "Bandeira"
		b.position = Vector3(-1.55, 4.3, -1.55)  # no torreão de trás
		n.add_child(b)
	return n

## O castelo de D. Teresa, com ela no alto. Só na lição e na apresentação.
static func castelo_de_teresa() -> Node3D:
	var n := torre("castelo", 1, DE_TERESA)
	var f := figura("teresa", 1)
	f.name = "Teresa"
	f.position.y = 4.5
	f.rotation.y = deg_to_rad(115)  # virada para o rio, um pouco de frente para quem joga
	n.add_child(f)
	return n

# --- figuras ---------------------------------------------------------------

## Dá uma figura pronta a entrar. Devolver com recolher() em vez de apagar.
## perto: versão detalhada, para o menu e para as imagens das cartas. As partidas usam a leve.
static func figura(tipo: String, lado: int, perto := false) -> Node3D:
	var lista: Array = _livres.get(_chave(tipo, lado, perto), [])
	var f: Node3D = lista.pop_back() if not lista.is_empty() else nova_figura(tipo, lado, perto)
	f.position = Vector3.ZERO
	f.rotation = Vector3.ZERO
	f.scale = Vector3.ONE * TAMANHO * ESCALA.get(tipo, 1.0)
	var ap: AnimationPlayer = f.get_meta("anim")
	ap.stop()
	if f.get_meta("ossos") != null:  # o que se soltou na queda (chapéu, espada) volta ao sítio
		f.get_meta("ossos").reset_bone_poses()
	var b: Node3D = f.get_node_or_null("Bola")
	if b != null:
		b.position = BOLA
		b.scale = Vector3.ONE
		b.show()
	ap.play("parado")
	return f

static func _chave(tipo: String, lado: int, perto: bool) -> String:
	return "%s%d%s" % [tipo, lado, "p" if perto else ""]

## Se há uma destas já feita, para quem não pode esperar por uma nova.
static func ha_livre(tipo: String, lado: int) -> bool:
	return not _livres.get(_chave(tipo, lado, false), []).is_empty()

static func reservar(tipo: String, lado: int) -> void:
	recolher(nova_figura(tipo, lado))

static func recolher(f: Node3D) -> void:
	cobrir(f, null)
	var chave: String = f.get_meta("chave")
	if not _livres.has(chave):
		_livres[chave] = []
	_livres[chave].append(f)

static func cobrir(f: Node3D, capa: Material) -> void:
	for m: MeshInstance3D in f.get_meta("malhas"):
		m.material_overlay = capa

static func nova_figura(tipo: String, lado: int, perto := false) -> Node3D:
	var f: Node3D = Gente.modelo(tipo, perto).instantiate()
	var malhas := f.find_children("*", "MeshInstance3D", true, false).filter(func(m): return m.name != "sombra")
	Gente.vestir(malhas, tipo, lado, perto)
	var ap: AnimationPlayer = f.find_children("*", "AnimationPlayer", true, false)[0]
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for a in CICLOS:
		if ap.has_animation(a):
			ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	f.set_meta("anim", ap)
	f.set_meta("malhas", malhas)
	var ossos := f.find_children("*", "Skeleton3D", true, false)
	f.set_meta("ossos", ossos[0] if not ossos.is_empty() else null)
	f.set_meta("chave", _chave(tipo, lado, perto))
	if tipo == "craque":
		var b := bola(lado)
		b.name = "Bola"
		b.position = BOLA
		f.add_child(b)
	return f

static func bola(lado: int) -> Node3D:
	var b := Node3D.new()
	var m := MeshInstance3D.new()
	m.mesh = malha_bola(lado)
	b.add_child(m)
	return b

## A bola com os pentágonos da cor da equipa.
static func malha_bola(lado: int) -> Mesh:
	var chave := "bola%d" % lado
	if not _feitos.has(chave):
		var m: Mesh = Gente.bola()
		if lado == 1:
			m = m.duplicate()
			m.material = m.material.duplicate()
			var c: Color = Gente.EQUIPA[1]
			m.material.set_shader_parameter("equipa", Vector3(c.r, c.g, c.b))
		_feitos[chave] = m
	return _feitos[chave]

## Quando o Craque cai, a bola foge-lhe do pé e pára ao lado das pernas. t: segundos desde a queda.
static func fugir(b: Node3D, dt: float, t: float) -> void:
	var antes := b.position
	b.position = b.position.lerp(Vector3(-0.85, 0.115, 1.05), 1.0 - exp(-dt * 3.2)) if t < 1.6 else antes
	b.rotation.x += (b.position.z - antes.z) / 0.112
	b.rotation.z -= (b.position.x - antes.x) / 0.112

## Anel no chão com a cor da equipa, para se saber de quem é cada figura.
static func marca(lado: int, raio: float) -> MeshInstance3D:
	var p := PlaneMesh.new()
	p.size = Vector2.ONE * raio * 2
	var n := MeshInstance3D.new()
	n.mesh = p
	n.material_override = sombreador("marca.gdshader", {"cor": Desenho.EQUIPA[lado]})
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return n

## Escolhe e mistura a animação certa para o que a tropa está a fazer.
static func animar(f: Node3D, u: Tropa, dt: float) -> void:
	var ap: AnimationPlayer = f.get_meta("anim")
	var antes: float = u.espera
	var depois: float = u.d.ritmo - u.espera
	var qual := "correr" if u.anda or (u.voa() and u.pose == INF) else "parado"
	var onde := -1.0
	if not u.anda and u.alvo != null and u.chegada <= 0 and not u.a_renascer:
		if antes < CONTACTO:
			onde = CONTACTO - maxf(0, antes)
		elif depois >= 0 and depois < 1.0 - CONTACTO:
			onde = CONTACTO + depois
		if onde >= 0:
			qual = "atacar"
	if u.gesto > 0:
		qual = "manguito"
		onde = Partida.GESTO - u.gesto
	elif u.segura != null:
		qual = "pega"
		onde = -1.0
	elif u.fisga != null:
		qual = "arpao"
		onde = u.arpoa
	elif u.preso > 0 or u.puxado:
		qual = "parado"
		onde = -1.0
	if u.a_renascer and u.chegada > 0.25:
		qual = "cair"
	elif u.chegada > 0 and not u.a_renascer and ap.has_animation("aterrar"):
		qual = "aterrar"
		onde = 1.0 - u.chegada
	if ap.current_animation != qual:
		ap.play(qual, 0.14)
		if onde > 0:
			ap.seek(onde)
		elif qual in CICLOS:  # cada um no seu tempo, para um grupo não andar a passo certo
			ap.seek(fmod(u.id * 0.37, 1.0) * ap.current_animation_length)
	elif onde >= 0 and absf(ap.current_animation_position - onde) > 0.09:
		ap.seek(onde)
	ap.advance(dt * u.passada() if qual == "correr" else dt)  # os pés acompanham o chão
	if u.d.has("arpao"):  # enquanto o arpão anda pelo ar, não está na mão dele
		var sk: Skeleton3D = f.get_meta("ossos")
		sk.set_bone_pose_scale(sk.find_bone("arpao"), Vector3.ONE * (0.001 if u.fisga != null and u.arpoa > LARGA else 1.0))

## Altura a que vem quem acabou de entrar: cai cada vez mais depressa e toca no chão em CHAO.
static func altura(chegada: float) -> float:
	return 3.0 * maxf(0.0, 1.0 - pow((1.0 - clampf(chegada, 0, 1)) / CHAO, 2.0))

## Quem não tem pernas para amortecer (sardinhas, caravela) achata-se um instante ao tocar no chão.
static func achatar(f: Node3D, tipo: String, chegada: float) -> void:
	var k := sin(PI * clampf((1.0 - chegada - CHAO) / (1.0 - CHAO), 0, 1))
	f.scale = Vector3(1.0 + 0.10 * k, 1.0 - 0.20 * k, 1.0 + 0.10 * k) * TAMANHO * ESCALA.get(tipo, 1.0)

## Reação à pancada: o tronco cede para longe de quem bateu e volta ao sítio. É só imagem, não muda as regras.
## x guarda o estado da figura; rumo é a direção da pancada no chão, usada quando ela começa.
static func levar(x: Dictionary, forte: float, rumo: Vector2) -> void:
	if x.get("pancada", 9.0) < 0.2:  # várias pancadas seguidas não o deixam a tremer
		return
	x.pancada = 0.0
	x.forte = forte
	x.para = rumo

static func sentir(x: Dictionary, dt: float) -> void:
	if not x.has("pancada") or dt <= 0:
		return
	x.pancada += dt
	var f: Node3D = x.fig
	var q: float = x.pancada
	var e: float = x.forte * (q / 0.05 if q < 0.05 else pow(maxf(0, 1.0 - (q - 0.05) / (PANCADA - 0.05)), 2.0))
	var d: Vector3 = x.no.global_basis.inverse() * Vector3(x.para.x, 0, x.para.y)
	var sk: Skeleton3D = f.get_meta("ossos")
	if sk == null or sk.find_bone("spine_01") < 0:  # sem tronco: inclina-se inteiro
		var tam := f.scale
		f.basis = Basis(Vector3.UP.cross(d).normalized(), deg_to_rad(12.0) * e) * Basis(Vector3.UP, PI / 2)
		f.scale = tam
	elif e > 0:
		var eixo := (f.basis.orthonormalized().inverse() * Vector3.UP.cross(d)).normalized()
		x.cedeu = {}
		for n: String in ENCOLHE:
			var i := sk.find_bone(n)
			var pai := sk.get_bone_global_pose(sk.get_bone_parent(i)).basis.get_rotation_quaternion()
			x.cedeu[i] = sk.get_bone_pose_rotation(i)
			sk.set_bone_pose_rotation(i, pai.inverse() * Quaternion(eixo, deg_to_rad(ENCOLHE[n]) * e) * pai * x.cedeu[i])
	if q >= PANCADA:
		x.erase("pancada")

## Desfaz o que sentir() pôs, antes de a animação avançar: há ossos que algumas animações não mexem.
static func endireitar(x: Dictionary) -> void:
	if x.has("cedeu"):
		var sk: Skeleton3D = x.fig.get_meta("ossos")
		for i in x.cedeu:
			sk.set_bone_pose_rotation(i, x.cedeu[i])
		x.erase("cedeu")

## A bola do Craque: a andar vai sempre à frente do pé direito, que lhe dá um toque em cada passada; parado, espera o remate.
static func conduzir(f: Node3D, b: Node3D, u: Tropa, dt: float) -> void:
	var ap: AnimationPlayer = f.get_meta("anim")
	var onde := Vector3(-0.26, 0.115, 0.62 if u.alvo != null else 0.32)
	var rola := 0.0
	if u.anda:
		var p := fposmod(ap.current_animation_position / ap.current_animation_length - TOQUE, 1.0) if ap.current_animation == "correr" else 0.0
		onde = Vector3(-0.17, 0.115, 0.50 + 0.44 * p * (1.0 - p))
		rola = u.d.vel * u.passada() * dt / f.scale.x
	var antes := b.position.z
	b.position = b.position.move_toward(onde, dt * 2.5)
	b.rotation.x += (rola + b.position.z - antes) / 0.112

static func cair(f: Node3D) -> void:
	var ap: AnimationPlayer = f.get_meta("anim")
	ap.play("cair", 0.12)

## Imagem pequena de uma carta: o prato de um feitiço, sem fundo, ou a janela de uma tropa.
static func retrato(tipo: String) -> Texture2D:
	return load(PASTA + "carta_" + tipo + ".png") if Cartas.feitico(tipo) else janela(tipo)

## Carta inteira de um feitiço, em azulejo; o nome e o custo escrevem-se por cima. mao: o formato mais estreito, das partidas.
static func azulejo(tipo: String, mao := false) -> Texture2D:
	return _imagem("azulejo_" + tipo + ("_mao.png" if mao else ".png"))

## A janela de uma tropa: a figura no cenário dela, já com os cantos redondos. mao: o formato das partidas.
static func janela(tipo: String, mao := false) -> Texture2D:
	return _imagem("janela_" + tipo + ("_mao.png" if mao else ".png"))

## O mesmo cenário em grande, para a página do baralho. Não fica guardado: quem o desenha é que o segura.
static func vista(tipo: String) -> Texture2D:
	return load(PASTA + "vista_" + tipo + ".webp")

## As imagens das cartas ficam guardadas: uma desenhada e logo largada aparecia em branco.
static func _imagem(ficheiro: String) -> Texture2D:
	if not _feitos.has(ficheiro):
		_feitos[ficheiro] = load(PASTA + ficheiro)
	return _feitos[ficheiro]
