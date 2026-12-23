class_name Bonecos
extends RefCounted
## Figuras 3D de loiça, feitas de formas simples. 1 unidade = 1 casa.

static var _mat := {}
static var _malhas := {}
static var _partidas := {}
static var _vidro: Array[StandardMaterial3D] = []

## Junta todas as peças de uma figura numa só malha, para o jogo correr leve.
static func malha(tipo: String, lado: int) -> ArrayMesh:
	var chave := "%s%d" % [tipo, lado]
	if _malhas.has(chave):
		return _malhas[chave]
	_malhas[chave] = juntar(_figura(tipo, lado))
	return _malhas[chave]

## Corpo e partes móveis em separado, para animar: {corpo, partes: [{nome, pivo, malha}]}.
static func pecas(tipo: String, lado: int) -> Dictionary:
	var chave := "%s%d" % [tipo, lado]
	if not _partidas.has(chave):
		var g := _figura(tipo, lado)
		var partes := []
		for n in g.get_children():
			if n is MeshInstance3D:
				continue
			g.remove_child(n)
			var pivo: Vector3 = n.get_meta("pivo")
			partes.append({"nome": n.get_meta("nome"), "pivo": pivo, "malha": juntar(n, -pivo)})
		_partidas[chave] = {"corpo": juntar(g), "partes": partes}
	return _partidas[chave]

## Prepara mais uma figura que ainda falte. Devolve falso quando já estão todas.
static func preparar() -> bool:
	for lado in 2:
		for tipo in Cartas.CARTAS.keys():
			if Realista.tem(tipo):
				continue
			var chave := "%s%d" % [tipo, lado]
			if tipo in ["eletrico", "pastel", "ruina"]:
				if not _malhas.has(chave):
					malha(tipo, lado)
					return true
			elif not _partidas.has(chave):
				pecas(tipo, lado)
				return true
	return false

## Cria uma parte móvel. As peças lá dentro usam as coordenadas da figura inteira.
static func parte(g: Node3D, nome: String, pivo: Vector3) -> Node3D:
	var n := Node3D.new()
	n.set_meta("nome", nome)
	n.set_meta("pivo", pivo)
	g.add_child(n)
	return n

static func _figura(tipo: String, lado: int) -> Node3D:
	var g: Node3D
	match tipo:
		"craque": g = craque(lado)
		"padeira": g = padeira(lado)
		"caretos": g = careto(lado)
		"adamastor": g = adamastor(lado)
		"mister": g = mister(lado)
		"viriato": g = viriato(lado)
		"galo": g = galo(lado)
		"fadista": g = fadista(lado)
		"sardinhas": g = sardinha(lado)
		"eletrico": g = eletrico(lado)
		"caravela": g = caravela(lado)
		"pastel": g = pastel(lado)
		"ruina": g = ruina(lado)
		"gaivota": g = gaivota()
		"guarita": g = guarita(lado)
		_: g = castelo(lado)
	return g

static func juntar(g: Node3D, desvio := Vector3.ZERO) -> ArrayMesh:
	var grupos := [[], []]  # vidrado e baço
	var lista := []
	for n in g.get_children():
		if n is MeshInstance3D:
			lista.append(n)
		else:
			lista.append_array(n.get_children())
	for n in lista:
		grupos[1 if n.material_override.roughness > 0.4 else 0].append(n)
	var final := ArrayMesh.new()
	for i in 2:
		if grupos[i].is_empty():
			continue
		var pontos := PackedVector3Array()
		var normais := PackedVector3Array()
		var cores := PackedColorArray()
		var indices := PackedInt32Array()
		for n in grupos[i]:
			var a: Array = n.mesh.get_mesh_arrays()
			var base := pontos.size()
			var tr: Transform3D = Transform3D(Basis(), desvio) * n.transform
			var nb: Basis = n.transform.basis.inverse().transposed()
			# contas feitas de uma vez para a peça inteira; o motor normaliza as normais ao guardar
			pontos.append_array(tr * (a[Mesh.ARRAY_VERTEX] as PackedVector3Array))
			normais.append_array(Transform3D(nb, Vector3.ZERO) * (a[Mesh.ARRAY_NORMAL] as PackedVector3Array))
			cores.resize(pontos.size())
			var cor: Color = n.material_override.albedo_color
			for k in range(base, pontos.size()):
				cores[k] = cor
			for k in a[Mesh.ARRAY_INDEX]:
				indices.append(base + k)
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = pontos
		arr[Mesh.ARRAY_NORMAL] = normais
		arr[Mesh.ARRAY_COLOR] = cores
		arr[Mesh.ARRAY_INDEX] = indices
		final.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		final.surface_set_material(final.get_surface_count() - 1, _vidrado(i))
	g.free()
	return final

static func _vidrado(i: int) -> StandardMaterial3D:
	if _vidro.is_empty():
		for brilho in [0.22, 0.75]:
			var m := StandardMaterial3D.new()
			m.vertex_color_use_as_albedo = true
			m.vertex_color_is_srgb = true
			m.roughness = brilho
			m.metallic_specular = 0.5
			var traco := StandardMaterial3D.new()  # contorno fino, como na loiça pintada à mão
			traco.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			traco.cull_mode = BaseMaterial3D.CULL_FRONT
			traco.albedo_color = Color("1b2a55")
			traco.grow = true
			traco.grow_amount = 0.016
			m.next_pass = traco
			_vidro.append(m)
	return _vidro[i]

static func mat(cor: Color, brilho := 0.22) -> StandardMaterial3D:
	var k := [cor, brilho]
	if not _mat.has(k):
		var m := StandardMaterial3D.new()
		m.albedo_color = cor
		m.roughness = brilho
		m.metallic_specular = 0.5
		m.rim_enabled = true
		m.rim = 0.12
		_mat[k] = m
	return _mat[k]

static func por(pai: Node3D, malha: PrimitiveMesh, cor: Color, pos: Vector3, rot := Vector3.ZERO, esc := Vector3.ONE, brilho := 0.22) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = malha
	n.material_override = mat(cor, brilho)
	n.position = pos
	n.rotation_degrees = rot
	n.scale = esc
	pai.add_child(n)
	return n

## Peças pequenas levam menos lados: ao tamanho a que se veem, ficam iguais.
static func _lados(r: float, lados: int) -> int:
	return mini(lados, 8 if r < 0.03 else (12 if r < 0.06 else (18 if r < 0.12 else 28)))

static func bola(r: float, lados := 28) -> SphereMesh:
	lados = _lados(r, lados)
	var m := SphereMesh.new()
	m.radius = r
	m.height = r * 2
	m.radial_segments = lados
	m.rings = maxi(4, lados / 2)
	return m

static func cone(baixo: float, cima: float, h: float, lados := 28) -> CylinderMesh:
	var m := CylinderMesh.new()
	m.bottom_radius = baixo
	m.top_radius = cima
	m.height = h
	m.radial_segments = lados if lados < 12 else maxi(12, _lados(maxf(baixo, cima), lados))
	m.rings = 0
	return m

static func capsula(r: float, h: float) -> CapsuleMesh:
	var m := CapsuleMesh.new()
	m.radius = r
	m.height = h
	m.radial_segments = _lados(r, 24)
	m.rings = 3 if r < 0.06 else 6
	return m

static func caixa(v: Vector3) -> BoxMesh:
	var m := BoxMesh.new()
	m.size = v
	return m

static func membro(pai: Node3D, a: Vector3, b: Vector3, r: float, cor: Color) -> void:
	var n := por(pai, capsula(r, a.distance_to(b) + r * 2), cor, (a + b) / 2)
	var y := (b - a).normalized()
	var x := y.cross(Vector3.FORWARD if absf(y.z) < 0.9 else Vector3.RIGHT).normalized()
	n.basis = Basis(x, y, x.cross(y))

## Cara completa: olhos com brilho, sobrancelhas, nariz, faces rosadas e boca.
static func olhos(pai: Node3D, c: Vector3, sep := 0.12, pelo := Color("3a2415"), boca := true) -> void:
	for z in [-1.0, 1.0]:
		por(pai, bola(.058, 14), Desenho.FUNDO, c + Vector3(-.012, 0, z * sep), Vector3.ZERO, Vector3(.7, 1.2, .9))
		por(pai, bola(.02, 8), Color.WHITE, c + Vector3(.03, .028, z * sep + .015))
		por(pai, capsula(.017, .12), pelo, c + Vector3(-.012, .1, z * sep), Vector3(90 + z * 12, 0, 0))
		por(pai, bola(.05, 12), Color("e58d78"), c + Vector3(-.045, -.085, z * sep * 1.65), Vector3.ZERO, Vector3(.5, .75, 1))
	por(pai, bola(.045, 12), Desenho.PELE.darkened(.08), c + Vector3(.02, -.045, 0))
	if boca:
		por(pai, capsula(.014, .1), Color("9c3d34"), c + Vector3(-.018, -.125, 0), Vector3(90, 0, 0))

## Todas olham para +X.
static func craque(l: int) -> Node3D:
	var g := Node3D.new()
	var pa := parte(g, "perna_a", Vector3(0, .5, -.14))
	var pb := parte(g, "perna_b", Vector3(0, .5, .14))
	var ba := parte(g, "braco_a", Vector3(0, 1.08, -.28))
	var bb := parte(g, "braco_b", Vector3(0, 1.08, .28))
	var bo := parte(g, "bola", Vector3(.68, .17, .1))
	var e: Color = Desenho.EQUIPA[l]
	membro(pa, Vector3(0, .5, -.14), Vector3(-.22, .12, -.16), .09, Desenho.PELE)
	membro(pb, Vector3(0, .5, .14), Vector3(.3, .22, .16), .09, Desenho.PELE)
	por(pa, capsula(.09, .34), Desenho.FUNDO, Vector3(-.17, .08, -.16), Vector3(0, 0, 90))
	por(pb, capsula(.09, .34), Desenho.FUNDO, Vector3(.37, .18, .16), Vector3(0, 0, 105))
	por(g, cone(.29, .25, .28), Desenho.VIDRADO, Vector3(0, .56, 0))
	por(g, capsula(.27, .68), e, Vector3(0, .9, 0))
	por(g, cone(.275, .275, .1), Desenho.VIDRADO, Vector3(0, .9, 0))
	membro(ba, Vector3(0, 1.08, -.28), Vector3(.25, .85, -.45), .075, Desenho.PELE)
	membro(bb, Vector3(0, 1.08, .28), Vector3(-.25, .9, .45), .075, Desenho.PELE)
	por(g, bola(.27), Desenho.PELE, Vector3(.02, 1.45, 0))
	por(g, bola(.28), Color("6b3318"), Vector3(-.05, 1.53, 0), Vector3(0, 0, 14), Vector3(1, .85, 1.03))
	por(g, bola(.12), Color("6b3318"), Vector3(.13, 1.72, 0), Vector3.ZERO, Vector3(1.3, .8, 1.6))
	olhos(g, Vector3(.27, 1.44, 0), .1)
	por(bo, bola(.17), Desenho.VIDRADO, Vector3(.68, .17, .1))
	for d in [Vector3(.1, .1, .09), Vector3(-.08, .14, .05), Vector3(.0, .02, .165)]:
		por(bo, bola(.055, 12), Desenho.FUNDO, Vector3(.68, .17, .1) + d.normalized() * .135)
	# meias, chuteiras, gola, braçadeira e risca dos calções
	membro(pa, Vector3(-.12, .3, -.15), Vector3(-.2, .16, -.16), .1, Desenho.VIDRADO)
	membro(pb, Vector3(.18, .33, .15), Vector3(.27, .25, .16), .1, Desenho.VIDRADO)
	membro(ba, Vector3(0, 1.08, -.28), Vector3(.08, 1.01, -.335), .1, e)
	membro(bb, Vector3(0, 1.08, .28), Vector3(-.08, 1.02, .335), .1, e)
	membro(bb, Vector3(-.1, 1.0, .35), Vector3(-.12, .985, .36), .096, Desenho.OCRE)
	por(g, cone(.16, .14, .07), Desenho.VIDRADO, Vector3(0, 1.21, 0))
	for z in [-.27, .27]:
		por(g, caixa(Vector3(.09, .26, .03)), e, Vector3(0, .56, z))
	for q in [Vector3(-.06, 1.7, .07), Vector3(-.03, 1.71, -.06), Vector3(-.17, 1.68, 0)]:
		por(g, bola(.12, 14), Color("6b3318"), q)
	return g

static func padeira(l: int) -> Node3D:
	var g := Node3D.new()
	var ba := parte(g, "braco_a", Vector3(0, 1.1, -.22))
	var e: Color = Desenho.EQUIPA[l]
	por(g, cone(.5, .2, .8), e, Vector3(0, .42, 0))
	por(g, cone(.52, .5, .08), Desenho.VIDRADO, Vector3(0, .07, 0))
	por(g, bola(.3), Desenho.VIDRADO, Vector3(.2, .4, 0), Vector3(0, 0, 22), Vector3(.45, 1.15, .85))
	por(g, capsula(.23, .6), Desenho.VIDRADO, Vector3(0, .95, 0))
	por(g, bola(.27), Desenho.PELE, Vector3(.03, 1.4, 0))
	por(g, bola(.29), Desenho.EQUIPA_ESCURA[l], Vector3(-.06, 1.46, 0), Vector3(0, 0, 12), Vector3(1, .95, 1.05))
	por(g, cone(.02, .16, .3), Desenho.EQUIPA_ESCURA[l], Vector3(-.3, 1.25, 0), Vector3(0, 0, -50))
	olhos(g, Vector3(.27, 1.38, 0), .1)
	membro(ba, Vector3(0, 1.1, -.22), Vector3(.35, 1.0, -.34), .08, Desenho.PELE)
	membro(g, Vector3(0, 1.1, .22), Vector3(.36, .85, .02), .08, Desenho.PELE)
	membro(ba, Vector3(.34, .5, -.2), Vector3(.42, 1.75, -.46), .045, Color("8a5a2b"))
	por(ba, bola(.27), Color("d39c57"), Vector3(.44, 2.02, -.5), Vector3(8, 40, -4), Vector3(.22, 1.2, .95))
	# bolso, botões, pão debaixo do braço e lenço às pintas
	por(g, bola(.1), Desenho.EQUIPA[l], Vector3(.33, .42, 0), Vector3(0, 0, 22), Vector3(.35, .9, 1.2))
	for i in 3:
		por(g, bola(.028, 8), Desenho.OCRE, Vector3(.235, .86 + i * .11, 0))
	por(g, bola(.15), Color("c9813c"), Vector3(.24, .84, .28), Vector3(0, 25, 0), Vector3(1.9, .75, .8), .6)
	for i in 3:
		por(g, capsula(.018, .15), Color("f1cf95"), Vector3(.12 + i * .12, .94, .3 - i * .05), Vector3(90, 20, 0))
	for q in [Vector3(-.12, 1.72, .12), Vector3(-.1, 1.73, -.12), Vector3(-.3, 1.58, .1), Vector3(-.3, 1.56, -.12), Vector3(-.2, 1.5, .24), Vector3(-.2, 1.5, -.24)]:
		por(g, bola(.03, 8), Desenho.VIDRADO, q)
	pintas(g, 16, .47, .16, Desenho.VIDRADO, .03)
	por(ba, bola(.095, 14), Desenho.PELE, Vector3(.37, 1.0, -.34))
	return g

static func careto(l: int) -> Node3D:
	var g := Node3D.new()
	var pa := parte(g, "perna_a", Vector3(.03, .28, -.12))
	var pb := parte(g, "perna_b", Vector3(.03, .28, .12))
	var ba := parte(g, "braco_a", Vector3(0, .85, .2))
	var cores := [Desenho.EQUIPA[l], Color("c23b32"), Desenho.VERDE, Desenho.EQUIPA[l]]
	for z in [-.12, .12]:
		por(pa if z < 0 else pb, capsula(.08, .3), Desenho.FUNDO, Vector3(.03, .1, z))
	for i in 4:
		por(g, cone(.36 - i * .035, .22 - i * .015, .24, 11), cores[i], Vector3(0, .28 + i * .17, 0), Vector3(0, i * 17, 0), Vector3.ONE, .6)
	por(g, bola(.23), Desenho.EQUIPA_ESCURA[l], Vector3(0, 1.08, 0))
	por(g, cone(.23, .02, .38), Desenho.EQUIPA_ESCURA[l], Vector3(-.04, 1.32, 0), Vector3(0, 0, 10))
	por(g, bola(.19), Color("d2453b"), Vector3(.1, 1.06, 0), Vector3.ZERO, Vector3(.8, 1.1, .95))
	por(g, cone(.06, .0, .26), Color("d2453b"), Vector3(.33, 1.04, 0), Vector3(0, 0, -90))
	for z in [-.08, .08]:
		por(g, bola(.045, 12), Desenho.VIDRADO, Vector3(.24, 1.12, z))
	membro(ba, Vector3(0, .85, .2), Vector3(.3, .95, .32), .06, cores[1])
	membro(ba, Vector3(.3, .7, .32), Vector3(.36, 1.45, .36), .035, Color("8a5a2b"))
	por(g, bola(.07, 14), Desenho.OCRE, Vector3(.2, .42, .2))
	por(g, bola(.07, 14), Desenho.OCRE, Vector3(.2, .42, -.2))
	# franjas, chocalhos e máscara pintada
	for i in 4:
		for k in 11:
			var a := TAU * (k + i * .5) / 11
			var raio := .37 - i * .035
			por(g, cone(.0, .05, .14, 5), cores[(i + 1) % 4], Vector3(cos(a) * raio, .13 + i * .17, sin(a) * raio), Vector3.ZERO, Vector3.ONE, .7)
	pintas(g, 7, .3, .5, Desenho.OCRE, .055)
	por(g, caixa(Vector3(.05, .04, .16)), Desenho.VIDRADO, Vector3(.26, .94, 0))
	for z in [-.08, .08]:
		por(g, bola(.024, 8), Desenho.FUNDO, Vector3(.28, 1.12, z))
		por(g, capsula(.018, .12), Desenho.OCRE, Vector3(.25, 1.2, z), Vector3(90 + z * 300, 0, 0))
	por(g, bola(.07, 14), Desenho.OCRE, Vector3(-.08, 1.54, 0))
	return g

static func adamastor(l: int) -> Node3D:
	var g := Node3D.new()
	var pa := parte(g, "perna_a", Vector3(0, .6, -.33))
	var pb := parte(g, "perna_b", Vector3(0, .6, .33))
	var ba := parte(g, "braco_a", Vector3(0, 1.6, -.85))
	var bb := parte(g, "braco_b", Vector3(0, 1.6, .85))
	var p := Desenho.PEDRA
	var esc := Color("66737f")
	for z in [-.33, .33]:
		por(pa if z < 0 else pb, bola(.32, 7), esc, Vector3(0, .28, z), Vector3(0, 40 * z, 0), Vector3(1, 1.2, 1), .8)
	por(g, bola(.78, 9), p, Vector3(0, 1.15, 0), Vector3(10, 25, 0), Vector3(.85, .95, 1.1), .8)
	por(g, bola(.45, 7), p, Vector3(-.05, 1.65, .5), Vector3(20, 10, 0), Vector3.ONE, .8)
	por(g, bola(.45, 7), p, Vector3(-.05, 1.65, -.5), Vector3(-20, 60, 0), Vector3.ONE, .8)
	por(g, cone(.72, .76, .24, 14), Desenho.EQUIPA[l], Vector3(0, .82, 0), Vector3.ZERO, Vector3(.95, 1, 1.15))
	por(g, bola(.42, 8), p, Vector3(.18, 2.1, 0), Vector3(0, 20, 0), Vector3(.95, 1.05, 1), .8)
	for i in 5:
		var z := (i - 2) * .14
		por(g, cone(.02, .12, .62 - absf(z)), Desenho.VERDE, Vector3(.52, 1.68, z), Vector3(0, 0, 8), Vector3.ONE, .5)
	for i in 6:
		por(g, cone(.09, .0, .32, 6), Desenho.VERDE, Vector3(.12 + cos(i * 1.05) * .25, 2.5, sin(i * 1.05) * .25), Vector3(sin(i * 1.05) * 25, 0, -cos(i * 1.05) * 25))
	por(g, caixa(Vector3(.12, .09, .62)), esc, Vector3(.55, 2.22, 0), Vector3(0, 0, -15), Vector3.ONE, .8)
	for z in [-.15, .15]:
		por(g, bola(.07, 12), Desenho.OCRE, Vector3(.56, 2.1, z))
	for z in [-1.0, 1.0]:
		membro(ba if z < 0 else bb, Vector3(0, 1.6, z * .85), Vector3(.35, .95, z * 1.05), .2, p)
		por(ba if z < 0 else bb, bola(.32, 7), p, Vector3(.42, .72, z * 1.08), Vector3(0, 30, 0), Vector3.ONE, .8)
	# rachas, algas, cracas e nariz de pedra
	por(g, bola(.12, 6), esc, Vector3(.62, 2.04, 0), Vector3(20, 0, 0), Vector3(1, 1.3, .9), .8)
	for q in [Vector3(-.3, 1.85, .62), Vector3(.1, 1.98, -.6), Vector3(-.45, 1.45, -.4), Vector3(.35, 1.35, .62), Vector3(.45, 1.2, -.52)]:
		por(g, bola(.11, 8), Desenho.VERDE.lightened(.12), q, Vector3.ZERO, Vector3(1.3, .7, 1.3), .7)
	for q in [Vector3(.62, 1.25, .25), Vector3(.64, 1.1, -.12), Vector3(-.6, 1.3, .2)]:
		por(g, cone(.1, .05, .1, 7), Desenho.VIDRADO.darkened(.1), q, Vector3(0, 0, -80 if q.x > 0 else 80), Vector3.ONE, .7)
	pintas(g, 12, .74, .82, Desenho.VIDRADO, .05)
	for z in [-1.0, 1.0]:
		for i in 3:
			por(ba if z < 0 else bb, bola(.1, 7), esc, Vector3(.62, .72 + (i - 1) * .02, z * 1.08 + (i - 1) * .17), Vector3.ZERO, Vector3.ONE, .8)
	return g

## Fila de pintas à volta de uma peça redonda.
static func pintas(g: Node3D, quantas: int, raio: float, y: float, cor: Color, r := .035) -> void:
	for i in quantas:
		var a := TAU * i / quantas
		por(g, bola(r, 8), cor, Vector3(cos(a) * raio, y, sin(a) * raio))

static func _pernas(g: Node3D, cor: Color, sep := 0.14) -> void:
	for z in [-sep, sep]:
		var perna := parte(g, "perna_a" if z < 0 else "perna_b", Vector3(0, .5, z))
		membro(perna, Vector3(0, .45, z), Vector3(0, .12, z), .1, cor)
		por(perna, capsula(.1, .32), Color("4a2c17"), Vector3(.06, .08, z), Vector3(0, 0, 90))

## Treinador de boina, bigode, sobretudo e cachecol, com a prancheta da tática.
static func mister(l: int) -> Node3D:
	var g := Node3D.new()
	var ba := parte(g, "braco_a", Vector3(0, 1.12, -.27))
	var capa := Color("4b4f63")
	_pernas(g, Desenho.FUNDO)
	por(g, cone(.42, .25, .85), capa, Vector3(0, .72, 0))
	por(g, bola(.27), capa, Vector3(0, 1.12, 0), Vector3.ZERO, Vector3(1, .6, 1.15))
	for i in 3:
		por(g, bola(.035, 10), Desenho.OCRE, Vector3(.4 - i * .055, .5 + i * .2, 0))
	por(g, cone(.23, .2, .16), Desenho.EQUIPA[l], Vector3(0, 1.24, 0))
	por(g, caixa(Vector3(.08, .5, .15)), Desenho.EQUIPA[l], Vector3(.31, .98, .12), Vector3(0, 0, 12))
	por(g, bola(.27), Desenho.PELE, Vector3(.02, 1.5, 0))
	por(g, bola(.31), Color("7b5a3c"), Vector3(.0, 1.68, 0), Vector3(0, 0, -6), Vector3(1.05, .4, 1.05), .7)
	por(g, bola(.17), Color("7b5a3c"), Vector3(.27, 1.64, 0), Vector3.ZERO, Vector3(1, .25, 1.2), .7)
	olhos(g, Vector3(.27, 1.52, 0), .1)
	por(g, capsula(.055, .3), Color("3a2415"), Vector3(.28, 1.4, 0), Vector3(90, 0, 0))
	membro(ba, Vector3(0, 1.12, -.27), Vector3(.62, 1.25, -.35), .09, capa)
	por(ba, bola(.1), Desenho.PELE, Vector3(.7, 1.27, -.36))
	membro(g, Vector3(0, 1.12, .27), Vector3(.3, .85, .33), .09, capa)
	por(g, caixa(Vector3(.06, .5, .4)), Color("8a5a2b"), Vector3(.42, .92, .3), Vector3(0, 0, -18))
	por(g, caixa(Vector3(.04, .42, .33)), Desenho.VERDE, Vector3(.455, .93, .3), Vector3(0, 0, -18))
	# apito ao peito, gola e tática desenhada na prancheta
	por(g, bola(.05, 12), Desenho.OCRE, Vector3(.33, 1.0, -.08))
	for z in [-1.0, 1.0]:
		por(g, caixa(Vector3(.05, .26, .12)), capa.lightened(.15), Vector3(.25, 1.08, z * .17), Vector3(z * 24, 0, 14))
	for q in [Vector2(.1, .08), Vector2(-.08, .1), Vector2(0, -.05), Vector2(.1, -.1)]:
		por(g, bola(.028, 8), Desenho.VIDRADO, Vector3(.485 + q.y * .32, .93 + q.y, .3 + q.x))
	return g

## Guerreiro lusitano de barba, com escudo redondo e espada curva.
static func viriato(l: int) -> Node3D:
	var g := Node3D.new()
	var ba := parte(g, "braco_a", Vector3(0, 1.2, -.36))
	var bronze := Color("c98a3a")
	var pelo := Color("5a2f17")
	_pernas(g, Desenho.PELE, .18)
	por(g, cone(.42, .3, .45), Color("8a4b2a"), Vector3(0, .62, 0), Vector3.ZERO, Vector3.ONE, .7)
	por(g, capsula(.34, .8), Desenho.EQUIPA[l], Vector3(0, 1.0, 0))
	por(g, cone(.36, .36, .12), bronze, Vector3(0, .8, 0))
	por(g, bola(.3), pelo, Vector3(-.12, 1.28, 0), Vector3.ZERO, Vector3(1, .55, 1.5), .8)
	por(g, bola(.28), Desenho.PELE, Vector3(.03, 1.6, 0))
	por(g, bola(.27), pelo, Vector3(.1, 1.44, 0), Vector3.ZERO, Vector3(.85, .8, .95), .8)
	por(g, bola(.31), bronze, Vector3(-.02, 1.7, 0), Vector3.ZERO, Vector3(1, .8, 1))
	por(g, cone(.09, .0, .28), bronze, Vector3(-.02, 2.02, 0))
	olhos(g, Vector3(.3, 1.6, 0), .1)
	membro(g, Vector3(0, 1.2, .36), Vector3(.35, .95, .42), .1, Desenho.PELE)
	por(g, cone(.46, .46, .09), bronze, Vector3(.48, .95, .42), Vector3(0, 0, 90))
	por(g, cone(.37, .37, .11), Desenho.EQUIPA[l], Vector3(.48, .95, .42), Vector3(0, 0, 90))
	por(g, bola(.12), bronze, Vector3(.54, .95, .42))
	membro(ba, Vector3(0, 1.2, -.36), Vector3(.32, 1.15, -.5), .1, Desenho.PELE)
	por(ba, caixa(Vector3(.1, .08, .3)), bronze, Vector3(.36, 1.24, -.5))
	por(ba, caixa(Vector3(.12, .5, .05)), Color("dfe6ec"), Vector3(.38, 1.5, -.5), Vector3(0, 0, -8))
	por(ba, caixa(Vector3(.17, .4, .05)), Color("dfe6ec"), Vector3(.5, 1.88, -.5), Vector3(0, 0, -28))
	# capa, cinto, sandálias e espiral no escudo
	por(g, cone(.5, .26, .95, 14), Color("7d2f2a"), Vector3(-.2, .78, 0), Vector3(0, 0, -7), Vector3(.45, 1, 1), .7)
	por(g, bola(.08), Desenho.OCRE, Vector3(.36, .8, 0))
	pintas(g, 14, .3, 1.68, Desenho.OCRE, .035)
	for i in 7:
		var a := TAU * i / 7
		por(g, bola(.045, 10), Desenho.VIDRADO, Vector3(.545, .95 + sin(a) * .25, .42 + cos(a) * .25))
	por(ba, bola(.1, 14), Desenho.PELE, Vector3(.33, 1.16, -.5))
	return g

## Galo de barro pintado, em cima da base, com flores e corações.
static func galo(l: int) -> Node3D:
	var g := Node3D.new()
	var pa := parte(g, "asa_a", Vector3(0, 1.0, -.25))
	var pb := parte(g, "asa_b", Vector3(0, 1.0, .25))
	var preto := Color("23222b")
	var verm := Color("d2352c")
	por(g, cone(.42, .34, .2), Desenho.EQUIPA[l], Vector3(0, .12, 0))
	por(g, cone(.43, .43, .05), Desenho.VIDRADO, Vector3(0, .05, 0))
	por(g, cone(.17, .12, .35), Desenho.OCRE, Vector3(0, .38, 0))
	por(g, bola(.42), preto, Vector3(0, .85, 0), Vector3(0, 0, 18), Vector3(1.12, .92, .78))
	por(g, cone(.3, .16, .6), preto, Vector3(.27, 1.25, 0), Vector3(0, 0, -14))
	por(g, bola(.2), preto, Vector3(.36, 1.58, 0))
	por(g, cone(.08, .0, .24), Desenho.OCRE, Vector3(.62, 1.57, 0), Vector3(0, 0, -90))
	for i in 4:
		por(g, bola(.1), verm, Vector3(.18 + i * .11, 1.76 + sin(i * 1.05) * .07, 0), Vector3.ZERO, Vector3(.9, 1.3, .5))
	por(g, bola(.1), verm, Vector3(.5, 1.38, 0), Vector3.ZERO, Vector3(.7, 1.4, .8))
	for z in [-.17, .17]:
		por(g, bola(.05, 12), Desenho.VIDRADO, Vector3(.42, 1.62, z))
		por(g, bola(.028, 10), Desenho.FUNDO, Vector3(.44, 1.62, z * 1.22))
	var penas := [verm, Desenho.OCRE, Desenho.VERDE, Desenho.EQUIPA[l], verm]
	for i in 5:
		var a := 105.0 + i * 19.0
		var dir := Vector3(cos(deg_to_rad(a)), sin(deg_to_rad(a)), 0)
		por(g, bola(.16), penas[i], Vector3(-.3, .95, 0) + dir * .42, Vector3(0, 0, a - 90), Vector3(.62, 2.3, .6))
	for z in [-1.0, 1.0]:
		por(pa if z < 0 else pb, bola(.27), Desenho.EQUIPA[l], Vector3(-.05, .88, z * .27), Vector3(0, 0, 14), Vector3(1.15, .72, .4))
		for d in [Vector2(.09, .04), Vector2(-.09, .04), Vector2(0, -.06)]:
			por(pa if z < 0 else pb, bola(.08, 14), verm, Vector3(-.05 + d.x, .9 + d.y, z * .38), Vector3.ZERO, Vector3(1, 1, .4))
		for i in 3:
			por(g, bola(.045, 10), [Desenho.VIDRADO, Desenho.OCRE, Desenho.VIDRADO][i], Vector3(.24 + i * .05, 1.02 + i * .16, z * (.24 - i * .025)))
	# pintas brancas da base, flor no peito e bico em baixo
	pintas(g, 12, .4, .13, Desenho.VIDRADO, .04)
	for i in 5:
		var a := TAU * i / 5
		por(g, bola(.045, 10), Desenho.VIDRADO, Vector3(.475, .92 + sin(a) * .075, cos(a) * .075), Vector3.ZERO, Vector3(.5, 1, 1))
	por(g, bola(.045, 10), Desenho.OCRE, Vector3(.49, .92, 0))
	return g

## Cantora de vestido preto e xaile com franjas, com a guitarra.
static func fadista(l: int) -> Node3D:
	var g := Node3D.new()
	var bb := parte(g, "braco_b", Vector3(.05, 1.12, .3))
	var preto := Color("2a2834")
	por(g, cone(.46, .18, .9), preto, Vector3(0, .46, 0))
	por(g, capsula(.21, .55), preto, Vector3(0, 1.0, 0))
	por(g, cone(.42, .2, .42, 20), Desenho.EQUIPA[l], Vector3(-.03, 1.02, 0))
	for i in 14:
		var a := TAU * i / 14
		por(g, cone(.02, .035, .16, 6), Desenho.EQUIPA_ESCURA[l], Vector3(cos(a) * .4 - .03, .76, sin(a) * .4))
	por(g, bola(.26), Desenho.PELE, Vector3(.02, 1.48, 0))
	por(g, bola(.275), Color("35201a"), Vector3(-.06, 1.54, 0), Vector3(0, 0, 12), Vector3(1, .92, 1.04))
	por(g, bola(.14), Color("35201a"), Vector3(-.28, 1.66, 0))
	por(g, bola(.08), Color("d2352c"), Vector3(-.06, 1.68, .22))
	olhos(g, Vector3(.25, 1.49, 0), .095)
	por(g, bola(.05, 12), Color("b3302c"), Vector3(.26, 1.38, 0), Vector3.ZERO, Vector3(.6, 1, 1))
	por(g, bola(.27), Color("c98442"), Vector3(.42, .84, .1), Vector3(0, 0, -8), Vector3(.35, 1, .95))
	por(g, cone(.075, .075, .03), Desenho.FUNDO, Vector3(.52, .86, .08), Vector3(0, 0, 82))
	membro(g, Vector3(.42, 1.0, -.06), Vector3(.4, 1.32, -.55), .04, Color("7d4a24"))
	por(g, bola(.1), Color("7d4a24"), Vector3(.4, 1.38, -.64), Vector3.ZERO, Vector3(.4, 1, 1))
	membro(bb, Vector3(.05, 1.12, .3), Vector3(.45, .9, .28), .07, Desenho.PELE)
	membro(g, Vector3(.05, 1.12, -.3), Vector3(.42, 1.2, -.4), .07, Desenho.PELE)
	# brincos, flores no xaile e folho do vestido
	for z in [-.26, .26]:
		por(g, bola(.035, 10), Desenho.OCRE, Vector3(-.0, 1.37, z))
	pintas(g, 9, .33, .98, Desenho.VIDRADO, .035)
	por(g, cone(.52, .44, .12, 18), Desenho.EQUIPA_ESCURA[l], Vector3(0, .08, 0))
	for i in 3:
		por(g, capsula(.008, .55), Desenho.VIDRADO, Vector3(.51, .98, -.05 + i * .035), Vector3(-34, 0, 0))
	return g

## Sardinha em pé, de botas.
static func sardinha(l: int) -> Node3D:
	var g := Node3D.new()
	var pa := parte(g, "perna_a", Vector3(0, .26, -.1))
	var pb := parte(g, "perna_b", Vector3(0, .26, .1))
	var prata := Color("b9cbd8")
	var dorso := Color("35628f")
	for z in [-.1, .1]:
		por(pa if z < 0 else pb, capsula(.07, .26), Desenho.EQUIPA_ESCURA[l], Vector3(.02, .12, z))
	por(g, bola(.26), prata, Vector3(0, .68, 0), Vector3.ZERO, Vector3(.8, 2.0, .7))
	por(g, bola(.25), dorso, Vector3(-.06, .7, 0), Vector3.ZERO, Vector3(.72, 1.98, .66))
	por(g, cone(.215, .205, .13), Desenho.EQUIPA[l], Vector3(-.01, .72, 0), Vector3.ZERO, Vector3(1.02, 1, .9))
	for z in [-1.0, 1.0]:
		por(g, bola(.12), dorso, Vector3(-.04, .27, z * .12), Vector3(z * 35, 0, 0), Vector3(.35, 1.2, .8))
		por(g, bola(.075, 14), Desenho.VIDRADO, Vector3(.13, .98, z * .1))
		por(g, bola(.04, 10), Desenho.FUNDO, Vector3(.185, .985, z * .115))
		por(g, bola(.09, 14), dorso, Vector3(.05, .62, z * .2), Vector3(z * -30, 0, 0), Vector3(.5, 1.3, .4))
	# escamas e sorriso
	for z in [-1.0, 1.0]:
		for q in [Vector2(.04, .5), Vector2(.0, .42), Vector2(.08, .43)]:
			por(g, bola(.04, 8), Desenho.VIDRADO, Vector3(q.x, q.y, z * .15), Vector3.ZERO, Vector3(1, 1, .4))
	por(g, capsula(.014, .09), Color("7b3340"), Vector3(.205, .86, 0), Vector3(90, 0, 0))
	return g

static func eletrico(l: int) -> Node3D:
	var g := Node3D.new()
	var creme := Color("f3e6c4")
	por(g, caixa(Vector3(2.0, .16, 1.1)), Desenho.FUNDO, Vector3(0, .24, 0))
	por(g, caixa(Vector3(2.2, .62, 1.15)), Desenho.EQUIPA[l], Vector3(0, .62, 0))
	por(g, caixa(Vector3(2.24, .1, 1.19)), Desenho.OCRE, Vector3(0, .95, 0))
	por(g, caixa(Vector3(2.1, .62, 1.08)), creme, Vector3(0, 1.28, 0))
	por(g, caixa(Vector3(2.35, .12, 1.2)), Desenho.EQUIPA_ESCURA[l], Vector3(0, 1.64, 0))
	por(g, caixa(Vector3(1.6, .14, .7)), creme, Vector3(0, 1.76, 0))
	for z in [-.55, .55]:
		for i in 4:
			por(g, caixa(Vector3(.36, .42, .04)), Color("38577f"), Vector3(-.72 + i * .48, 1.28, z))
		for x in [-.65, .65]:
			por(g, cone(.24, .24, .1), Color("4a5561"), Vector3(x, .24, z), Vector3(90, 0, 0))
			por(g, cone(.09, .09, .12), Desenho.OCRE, Vector3(x, .24, z), Vector3(90, 0, 0))
	for x in [-1.06, 1.06]:
		for z in [-.27, .27]:
			por(g, caixa(Vector3(.04, .42, .42)), Color("38577f"), Vector3(x, 1.28, z))
		por(g, bola(.13), Color("fff3b8"), Vector3(x * 1.05, .68, 0))
	membro(g, Vector3(.1, 1.8, 0), Vector3(-.75, 2.35, 0), .03, Desenho.FUNDO)
	return g

static func caravela(l: int) -> Node3D:
	var g := Node3D.new()
	var pau := Color("8a5228")
	por(g, caixa(Vector3(1.5, .2, 1.0)), Desenho.PEDRA, Vector3(0, .1, 0), Vector3.ZERO, Vector3.ONE, .8)
	por(g, bola(.8, 24), pau, Vector3(0, .58, 0), Vector3.ZERO, Vector3(1.15, .55, .58), .6)
	por(g, caixa(Vector3(1.55, .1, .82)), Desenho.OCRE, Vector3(0, .84, 0))
	por(g, caixa(Vector3(.5, .4, .72)), pau, Vector3(-.62, 1.02, 0), Vector3.ZERO, Vector3.ONE, .6)
	por(g, caixa(Vector3(.56, .08, .78)), Desenho.OCRE, Vector3(-.62, 1.24, 0))
	membro(g, Vector3(.7, .9, 0), Vector3(1.2, 1.25, 0), .04, pau)
	for m in [[.28, 2.55, .62], [-.45, 2.15, .48]]:
		membro(g, Vector3(m[0], .8, 0), Vector3(m[0], m[1], 0), .045, pau)
		por(g, bola(m[2], 24), Desenho.VIDRADO, Vector3(m[0] + .12, m[1] - .72, 0), Vector3.ZERO, Vector3(.3, .95, 1.0))
		por(g, bola(m[2] * .99, 24), Desenho.EQUIPA[l], Vector3(m[0] + .135, m[1] - .72, 0), Vector3.ZERO, Vector3(.31, .3, 1.0))
		por(g, caixa(Vector3(.36, .18, .03)), Desenho.EQUIPA[l], Vector3(m[0] - .18, m[1], 0))
	for z in [-.42, .42]:
		for x in [-.2, .3]:
			por(g, cone(.09, .11, .3), Desenho.FUNDO, Vector3(x, .68, z), Vector3(90 * signf(z), 0, 0))
	return g

static func pastel(l: int) -> Node3D:
	var g := Node3D.new()
	por(g, cone(.75, .75, .06), Desenho.VIDRADO, Vector3(0, .05, 0))
	por(g, cone(.77, .77, .03), Desenho.EQUIPA[l], Vector3(0, .05, 0))
	for i in 4:
		por(g, cone(.42 + i * .045, .46 + i * .045, .11, 18), Color("d99a4e").lightened(.05 * (i % 2)), Vector3(0, .14 + i * .1, 0), Vector3(0, i * 10, 0), Vector3.ONE, .6)
	por(g, bola(.54), Color("f6c945"), Vector3(0, .5, 0), Vector3.ZERO, Vector3(1, .18, 1))
	for q in [Vector3(.2, .585, .1), Vector3(-.18, .59, .18), Vector3(-.05, .595, -.2), Vector3(.27, .565, -.2), Vector3(-.32, .56, -.08)]:
		por(g, bola(.1, 14), Color("6b3514"), q, Vector3.ZERO, Vector3(1, .2, .75))
	return g

## O que fica no sítio de uma torre derrubada.
static func ruina(l: int) -> Node3D:
	var g := Node3D.new()
	var rng := RandomNumberGenerator.new()
	rng.seed = 11 + l
	por(g, cone(1.0, .95, .22), Desenho.PEDRA, Vector3(0, .1, 0), Vector3.ZERO, Vector3.ONE, .8)
	for i in 7:
		var a := TAU * i / 7
		por(g, caixa(Vector3(.4, rng.randf_range(.3, 1.0), .2)), Desenho.VIDRADO.darkened(.06), Vector3(cos(a) * .68, .35, sin(a) * .68), Vector3(0, 90 - rad_to_deg(a), rng.randf_range(-8, 8)))
	for i in 14:
		var q := Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(.1, 1.15)
		por(g, caixa(Vector3.ONE * rng.randf_range(.14, .34)), [Desenho.VIDRADO, Desenho.EQUIPA[l], Desenho.PEDRA][i % 3], Vector3(q.x, .3, q.y), Vector3(rng.randf(), rng.randf(), rng.randf()) * 360)
	return g

static func gaivota() -> Node3D:
	var g := Node3D.new()
	por(g, bola(.16), Color.WHITE, Vector3.ZERO, Vector3.ZERO, Vector3(1.9, .8, .8))
	por(g, bola(.1), Color.WHITE, Vector3(.3, .07, 0))
	por(g, cone(.035, .0, .14), Desenho.OCRE, Vector3(.44, .06, 0), Vector3(0, 0, -90))
	for z in [-1.0, 1.0]:
		var asa := parte(g, "asa_a" if z < 0 else "asa_b", Vector3(0, .04, z * .08))
		por(asa, bola(.3), Desenho.PEDRA.lightened(.35), Vector3(-.02, .05, z * .4), Vector3.ZERO, Vector3(.45, .1, 1.25))
		por(asa, bola(.1), Desenho.FUNDO, Vector3(-.05, .05, z * .76), Vector3.ZERO, Vector3(.9, .25, .8))
	return g

static func guarita(l: int) -> Node3D:
	var g := Node3D.new()
	por(g, cone(1.0, .95, .3), Desenho.PEDRA, Vector3(0, .15, 0), Vector3.ZERO, Vector3.ONE, .8)
	por(g, cone(.8, .66, 1.7), Desenho.VIDRADO, Vector3(0, 1.1, 0))
	for h in [.55, 1.0]:
		por(g, cone(.79 - h * .06, .785 - h * .06, .1), Desenho.EQUIPA[l], Vector3(0, h, 0))
	por(g, cone(.85, .85, .22), Desenho.EQUIPA[l], Vector3(0, 1.95, 0))
	por(g, bola(.72), Desenho.EQUIPA[l], Vector3(0, 2.05, 0), Vector3.ZERO, Vector3(1, 1.15, 1))
	for i in 10:
		var a := TAU * i / 10
		por(g, bola(.12, 14), Desenho.VIDRADO, Vector3(cos(a) * .82, 2.08, sin(a) * .82))
	por(g, bola(.16), Desenho.OCRE, Vector3(0, 2.95, 0))
	por(g, caixa(Vector3(.36, .55, .1)), Desenho.FUNDO, Vector3(0, 1.4, .68))
	# janelas à volta, painel de azulejo, seteiras e pedras da base
	for i in 6:
		var a := TAU * i / 6 + PI / 2
		if i > 0:
			por(g, caixa(Vector3(.26, .4, .1)), Desenho.FUNDO, Vector3(cos(a) * .7, 1.45, sin(a) * .7), Vector3(0, 90 - rad_to_deg(a), 0))
	por(g, caixa(Vector3(.52, .08, .16)), Desenho.OCRE, Vector3(0, 1.08, .74))
	pintas(g, 16, .775, .78, Desenho.EQUIPA[l], .055)
	pintas(g, 18, .87, 1.95, Desenho.OCRE, .04)
	for i in 8:
		var a := TAU * i / 8
		por(g, capsula(.035, 1.0), Desenho.EQUIPA_ESCURA[l], Vector3(cos(a) * .52, 2.52, sin(a) * .52), Vector3(rad_to_deg(-.75 * sin(a)), 0, rad_to_deg(.75 * cos(a))))
	for i in 9:
		var a := TAU * i / 9
		por(g, bola(.17, 7), Desenho.PEDRA.darkened(.1), Vector3(cos(a) * .98, .1, sin(a) * .98), Vector3(i * 40, i * 25, 0), Vector3.ONE, .8)
	return g

static func castelo(l: int) -> Node3D:
	var g := Node3D.new()
	var ba := parte(g, "bandeira", Vector3(0, 4.0, 0))
	por(g, caixa(Vector3(3.0, .3, 2.8)), Desenho.PEDRA, Vector3(0, .15, 0), Vector3.ZERO, Vector3.ONE, .8)
	por(g, caixa(Vector3(1.7, 2.6, 1.6)), Desenho.VIDRADO, Vector3(0, 1.5, 0))
	por(g, caixa(Vector3(1.74, .3, 1.64)), Desenho.EQUIPA[l], Vector3(0, 2.2, 0))
	for x in [-.68, -.23, .23, .68]:
		for z in [-.65, .65]:
			por(g, caixa(Vector3(.28, .32, .28)), Desenho.VIDRADO, Vector3(x, 2.95, z))
	for x in [-1.1, 1.1]:
		for z in [-.95, .95]:
			por(g, cone(.45, .4, 2.0), Desenho.VIDRADO, Vector3(x, 1.2, z))
			por(g, cone(.55, .0, .95), Desenho.EQUIPA[l], Vector3(x, 2.65, z))
			por(g, bola(.09, 14), Desenho.OCRE, Vector3(x, 3.15, z))
	por(g, caixa(Vector3(.6, .9, .1)), Desenho.FUNDO, Vector3(0, .75, .82))
	por(g, cone(.3, .3, .1), Desenho.FUNDO, Vector3(0, 1.2, .82), Vector3(90, 0, 0))
	membro(g, Vector3(0, 2.8, 0), Vector3(0, 4.3, 0), .04, Color("8a5a2b"))
	por(ba, caixa(Vector3(.95, .55, .05)), Desenho.EQUIPA[l], Vector3(.5, 4.0, 0), Vector3(0, -12, 0))
	# janelas, brasão, faixas de azulejo e escadaria
	for x in [-.5, .5]:
		por(g, caixa(Vector3(.24, .42, .1)), Desenho.FUNDO, Vector3(x, 1.65, .8))
		por(g, caixa(Vector3(.34, .07, .14)), Desenho.OCRE, Vector3(x, 1.41, .83))
	por(g, bola(.26), Desenho.VIDRADO, Vector3(0, 2.2, .82), Vector3.ZERO, Vector3(1, 1.1, .3))
	por(g, bola(.16), Desenho.EQUIPA_ESCURA[l], Vector3(0, 2.2, .88), Vector3.ZERO, Vector3(1, 1.2, .3))
	for x in [-1.1, 1.1]:
		for z in [-.95, .95]:
			for h in [.7, 1.9]:
				por(g, cone(.47 - h * .02, .47 - h * .02, .09), Desenho.EQUIPA[l], Vector3(x, h, z))
			por(g, caixa(Vector3(.16, .36, .1)), Desenho.FUNDO, Vector3(x, 1.4, z + .4))
	for i in 3:
		por(g, caixa(Vector3(.9 - i * .1, .1, .22)), Desenho.PEDRA.lightened(.2), Vector3(0, .1 + i * .1, 1.55 - i * .16), Vector3.ZERO, Vector3.ONE, .8)
	por(ba, bola(.12), Desenho.VIDRADO, Vector3(.45, 4.0, 0), Vector3.ZERO, Vector3(1, 1, .35))
	return g
