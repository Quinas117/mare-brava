@tool
extends EditorScenePostImport
## Corre ao importar os modelos das partidas (<carta>.glb): tira as pestanas, que da câmara do jogo não chegam a um píxel,
## fica com um fio de cabelo ou pelo em cada dois, mais largo, para tapar o mesmo,
## e junta uma malha muito simples, numa só peça, que serve apenas para fazer a sombra.
const LARGURA := 1.6
const ERRO_SOMBRA := 0.08  # desvio máximo aceite ao simplificar a sombra

func _post_import(cena: Node) -> Object:
	for m: MeshInstance3D in cena.find_children("*", "MeshInstance3D", true, false):
		var fios := String(m.name).begins_with("fios")
		if not fios:
			var so := MeshInstance3D.new()
			so.name = "sombra"
			so.mesh = _sombra(m.mesh)
			so.skin = m.skin
			so.transform = m.transform
			so.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			m.get_parent().add_child(so)
			so.owner = cena
			so.skeleton = so.get_path_to(m.get_node(m.skeleton)) if not m.skeleton.is_empty() else NodePath()
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.mesh = _aliviar(m.mesh, fios)
	return cena

func _aliviar(velha: ArrayMesh, fios: bool) -> ArrayMesh:
	var nova := ArrayMesh.new()
	nova.resource_name = velha.resource_name
	for i in velha.get_surface_count():
		var mat := velha.surface_get_material(i)
		if mat.resource_name.begins_with("pestana"):
			continue
		var a := velha.surface_get_arrays(i)
		var lods := {}
		if fios:
			a = _rarear(a)
		else:
			var im := ImporterMesh.new()
			im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, mat, mat.resource_name, velha.surface_get_format(i))
			im.generate_lods(25.0, 60.0, [])
			for k in im.get_surface_lod_count(0):
				lods[im.get_surface_lod_size(0, k)] = im.get_surface_lod_indices(0, k)
			a = im.get_surface_arrays(0)
		nova.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], lods, velha.surface_get_format(i) & ~Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
		nova.surface_set_material(nova.get_surface_count() - 1, mat)
	return nova

## Cada fio é uma ilha de triângulos: juntam-se os vértices ligados e guarda-se uma ilha em cada duas.
func _rarear(a: Array) -> Array:
	var ind: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var pai := PackedInt32Array(range(a[Mesh.ARRAY_VERTEX].size()))
	for k in range(0, ind.size(), 3):
		for q in [1, 2]:
			var x := _raiz(pai, ind[k])
			var y := _raiz(pai, ind[k + q])
			if x != y:
				pai[maxi(x, y)] = mini(x, y)
	var ordem := {}
	for v in pai.size():
		var r := _raiz(pai, v)
		if not ordem.has(r):
			ordem[r] = ordem.size()
	var novo := PackedInt32Array()
	var troca := {}
	var velhos := PackedInt32Array()
	for v in ind:
		if ordem[_raiz(pai, v)] % 2 == 0:
			if not troca.has(v):
				troca[v] = velhos.size()
				velhos.append(v)
			novo.append(troca[v])
	var b := []
	b.resize(Mesh.ARRAY_MAX)
	for c in Mesh.ARRAY_MAX:
		if a[c] == null or c == Mesh.ARRAY_INDEX:
			continue
		var por: int = a[c].size() / pai.size()
		var s = a[c].duplicate()
		s.resize(velhos.size() * por)
		for i in velhos.size():
			for q in por:
				s[i * por + q] = a[c][velhos[i] * por + q]
		b[c] = s
	for i in velhos.size():
		b[Mesh.ARRAY_TEX_UV2][i].x *= LARGURA
	b[Mesh.ARRAY_INDEX] = novo
	return b

func _raiz(pai: PackedInt32Array, v: int) -> int:
	while pai[v] != v:
		pai[v] = pai[pai[v]]
		v = pai[v]
	return v

func _sombra(velha: ArrayMesh) -> ArrayMesh:
	var sitio := {}
	var pontos := PackedVector3Array()
	var ossos := PackedInt32Array()
	var pesos := PackedFloat32Array()
	var ind := PackedInt32Array()
	for i in velha.get_surface_count():
		if velha.surface_get_material(i).resource_name.begins_with("pestana"):
			continue
		var a := velha.surface_get_arrays(i)
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var por: int = a[Mesh.ARRAY_BONES].size() / v.size()
		var novo := PackedInt32Array()
		for k in v.size():
			var chave := (v[k] * 5000.0).round()
			if not sitio.has(chave):
				sitio[chave] = pontos.size()
				pontos.append(v[k])
				for q in 4:
					ossos.append(a[Mesh.ARRAY_BONES][k * por + q])
					pesos.append(a[Mesh.ARRAY_WEIGHTS][k * por + q])
			novo.append(sitio[chave])
		for k in range(0, a[Mesh.ARRAY_INDEX].size(), 3):
			var t := [novo[a[Mesh.ARRAY_INDEX][k]], novo[a[Mesh.ARRAY_INDEX][k + 1]], novo[a[Mesh.ARRAY_INDEX][k + 2]]]
			if t[0] != t[1] and t[1] != t[2] and t[0] != t[2]:
				ind.append_array(PackedInt32Array(t))
	var b := []
	b.resize(Mesh.ARRAY_MAX)
	b[Mesh.ARRAY_VERTEX] = pontos
	b[Mesh.ARRAY_BONES] = ossos
	b[Mesh.ARRAY_WEIGHTS] = pesos
	b[Mesh.ARRAY_INDEX] = ind
	var st := SurfaceTool.new()
	st.create_from_arrays(b)
	st.generate_normals()
	b = st.commit_to_arrays()
	var im := ImporterMesh.new()
	im.add_surface(Mesh.PRIMITIVE_TRIANGLES, b)
	im.generate_lods(180.0, 180.0, [])
	for k in im.get_surface_lod_count(0):
		if im.get_surface_lod_size(0, k) <= ERRO_SOMBRA:
			ind = im.get_surface_lod_indices(0, k)
	# só ficam os vértices que ainda servem
	var troca := {}
	var p2 := PackedVector3Array()
	var o2 := PackedInt32Array()
	var w2 := PackedFloat32Array()
	for k in ind.size():
		var v := ind[k]
		if not troca.has(v):
			troca[v] = p2.size()
			p2.append(b[Mesh.ARRAY_VERTEX][v])
			for q in 4:
				o2.append(b[Mesh.ARRAY_BONES][v * 4 + q])
				w2.append(b[Mesh.ARRAY_WEIGHTS][v * 4 + q])
		ind[k] = troca[v]
	b = []
	b.resize(Mesh.ARRAY_MAX)
	b[Mesh.ARRAY_VERTEX] = p2
	b[Mesh.ARRAY_BONES] = o2
	b[Mesh.ARRAY_WEIGHTS] = w2
	b[Mesh.ARRAY_INDEX] = ind
	var nova := ArrayMesh.new()
	nova.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b)
	var mat := StandardMaterial3D.new()
	mat.resource_name = "sombra"
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	nova.surface_set_material(0, mat)
	return nova
