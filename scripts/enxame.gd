class_name Enxame
extends MultiMeshInstance3D
## Muitas peças pequenas iguais (cacos, pó, fumo) desenhadas de uma só vez.
## Em cada imagem: comecar(), juntar() para cada peça e acabar().

var _quantas := 0
var _maximo := 0

func _init(malha: Mesh, material: Material, maximo: int) -> void:
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.mesh = malha
	multimesh.instance_count = maximo
	_maximo = maximo
	multimesh.visible_instance_count = 0
	material_override = material
	custom_aabb = AABB(Vector3(-20, -20, -20), Vector3(80, 60, 60))  # sempre dentro da vista

func comecar() -> void:
	_quantas = 0

## Diz à placa quantas peças há, uma vez por imagem.
func acabar() -> void:
	if multimesh.visible_instance_count != _quantas:
		multimesh.visible_instance_count = _quantas

func juntar(onde: Transform3D, cor: Color) -> void:
	if _quantas >= _maximo:
		return
	multimesh.set_instance_transform(_quantas, onde)
	multimesh.set_instance_color(_quantas, cor)
	_quantas += 1
