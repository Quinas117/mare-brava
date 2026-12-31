@tool
extends "aliviar.gd"
## Corre ao importar os modelos detalhados (<carta>_perto.glb): junta-lhes versões mais simples para quando a figura
## aparece pequena no ecrã, como no menu. De perto, na apresentação e nas imagens das cartas, vê-se o modelo inteiro.
## O motor escolhe sozinho. Nos fios a versão simples tem um em cada QUANTOS, e fio.gdshader alarga-os com a distância.
const QUANTOS := 3
const LONGE := 0.0025  # tamanho do pormenor que se perde nos fios, em metros: decide a que distância passam à versão simples
const FOLGA := 0.6     # o mesmo, para o resto: abaixo de 1 simplifica um pouco mais cedo do que o motor faria
const MUITAS := 60000  # superfícies de muitas peças soltas (as penas do Galo) acima deste número de triângulos passam a metade com LONGE

func _post_import(cena: Node) -> Object:
	for m: MeshInstance3D in cena.find_children("*", "MeshInstance3D", true, false):
		m.mesh = _com_simples(m.mesh, String(m.name).begins_with("fios"))
	return cena

func _com_simples(velha: ArrayMesh, fios: bool) -> ArrayMesh:
	var nova := ArrayMesh.new()
	nova.resource_name = velha.resource_name
	for i in velha.get_surface_count():
		var mat := velha.surface_get_material(i)
		var a := velha.surface_get_arrays(i)
		var formato := velha.surface_get_format(i)
		var lods := {}
		if fios:
			lods[LONGE] = _um_em_cada(a, QUANTOS)
		else:
			var im := ImporterMesh.new()
			im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, mat, mat.resource_name, formato)
			im.generate_lods(25.0, 60.0, [])
			for k in im.get_surface_lod_count(0):
				var perde := im.get_surface_lod_size(0, k) * FOLGA
				if k == 0 and perde > LONGE and im.get_surface_lod_indices(0, k).size() / 3 > MUITAS:
					perde = LONGE
				lods[perde] = im.get_surface_lod_indices(0, k)
			a = im.get_surface_arrays(0)
		nova.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], lods, formato & ~Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
		nova.surface_set_material(i, mat)
	return nova

## Índices de um fio em cada `quantos`. Cada fio é uma ilha de triângulos.
func _um_em_cada(a: Array, quantos: int) -> PackedInt32Array:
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
	for k in range(0, ind.size(), 3):
		if ordem[_raiz(pai, ind[k])] % quantos == 0:
			novo.append_array([ind[k], ind[k + 1], ind[k + 2]])
	return novo
