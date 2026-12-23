class_name Enxame
extends MultiMeshInstance3D
## Muitas peças pequenas iguais (cacos, pó, fumo) desenhadas de uma só vez.

func _init(malha: Mesh, material: Material, maximo: int) -> void:
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.mesh = malha
	multimesh.instance_count = maximo
	multimesh.visible_instance_count = 0
	material_override = material
	custom_aabb = AABB(Vector3(-20, -20, -20), Vector3(80, 60, 60))  # sempre dentro da vista

func comecar() -> void:
	multimesh.visible_instance_count = 0

func juntar(onde: Transform3D, cor: Color) -> void:
	var i := multimesh.visible_instance_count
	if i >= multimesh.instance_count:
		return
	multimesh.set_instance_transform(i, onde)
	multimesh.set_instance_color(i, cor)
	multimesh.visible_instance_count = i + 1
