class_name Bonecos
extends RefCounted
## Peças simples (bolas, caixas e cones) para juntar numa só malha: balas e notas de música. 1 unidade = 1 casa.

static var _mat := {}
static var _vidro: Array[StandardMaterial3D] = []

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

static func caixa(v: Vector3) -> BoxMesh:
	var m := BoxMesh.new()
	m.size = v
	return m
