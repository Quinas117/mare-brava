extends SceneTree
## Fotografa a cena do menu inicial, sem o resto do jogo. Precisa de ecrã.
## godot --resolution 1280x720 --path . -s res://testes/castelo.gd -- <prefixo> [segundos do ciclo, com vírgulas] [vista=x,y,z,x,y,z,abertura]
var c := Castelo.new()
var n := 0
var instantes: PackedFloat64Array = [0.0]
var a := OS.get_cmdline_user_args()

func _initialize() -> void:
	root.msaa_3d = Viewport.MSAA_4X
	root.add_child(c)
	c.montar()
	var w := WorldEnvironment.new()
	w.environment = c.ambiente
	c.ambiente.glow_enabled = true
	c.ambiente.ssao_enabled = true
	root.add_child(w)
	c.mostrar(true)
	c.camara.make_current()
	for x in a.slice(1):
		if x.begins_with("vista="):
			var f: PackedFloat64Array = x.get_slice("=", 1).split_floats(",")
			c.camara.transform = Transform3D(Basis.IDENTITY, Vector3(f[0], f[1], f[2])).looking_at(Vector3(f[3], f[4], f[5]))
			c.camara.fov = f[6]
		else:
			instantes = x.split_floats(",")

func _process(_dt: float) -> bool:
	n += 1
	if n < 4:
		return false
	if n % 3 == 1:
		if n > 4:
			root.get_texture().get_image().save_png("%s_%d.png" % [a[0], n / 3 - 2])
			if n / 3 - 1 >= instantes.size():
				return true
		var ap: AnimationPlayer = c._cena.get_node("Movimentos")
		ap.seek(instantes[n / 3 - 1], true)
		ap.pause()
	return false
