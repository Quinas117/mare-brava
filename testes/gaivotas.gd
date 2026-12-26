extends SceneTree
## Confirma, sem ecrã, que nenhuma gaivota atravessa torres ou casas, que da câmara do jogo nenhuma passa à frente ou atrás de uma torre, e que só há gaivotas onde há mar.
## Corre com: godot --headless --path . -s res://testes/gaivotas.gd
const PASSOS := 720        # posições vistas em cada volta
const FOLGA := 1.25        # quanto se aumenta a ave, para sobrar espaço
const PONTA := 0.72        # do corpo à ponta da asa, no modelo
var falhas := 0

func _initialize() -> void:
	_correr()

func _ver(certo: bool, o_que: String) -> void:
	print("certo: " if certo else "FALHOU: ", o_que)
	if not certo:
		falhas += 1

func _solidos(no: Node3D) -> Array:
	var lista := []
	for m: MeshInstance3D in no.find_children("*", "MeshInstance3D", true, false):
		lista.append([m.mesh.generate_triangle_mesh(), m.global_transform.affine_inverse()])
	return lista

func _bate(solidos: Array, a: Vector3, b: Vector3) -> bool:
	return solidos.any(func(s: Array) -> bool: return not s[0].intersect_segment(s[1] * a, s[1] * b).is_empty())

## As mesmas contas de realista/gaivota.gdshader: centro da ave e ponta da asa, num ponto da volta.
func _ave(base: Vector3, k: Color, a: float, sobe: float) -> Array:
	var dir := Vector2(-sin(a), cos(a) * k.a).normalized()
	var asa := Vector3(-dir.y, 0, dir.x) * PONTA * 1.25 * FOLGA
	return [base + Vector3(cos(a) * k.r, sobe, sin(a) * k.r * k.a), asa]

func _correr() -> void:
	await process_frame
	var c := Cenario.new()
	root.add_child(c)
	var torres := []
	for lado in 2:
		for t in [["guarita", 6.0, 2.5], ["guarita", 6.0, 11.5], ["castelo", 2.5, 7.0]]:
			var no := Realista.torre(t[0], lado)
			no.position = Vector3(t[1] if lado == 0 else 32.0 - t[1], 0, t[2])
			root.add_child(no)
			torres.append_array(_solidos(no))
	var casas := _solidos(c._fixos[0])
	for ave in Vida.aves():
		var base: Vector3 = ave[0].origin
		var bate_torre := 0
		var bate_casa := 0
		var tapa := 0
		for i in PASSOS:
			for sobe in [-0.5, 0.0, 0.5]:
				var p := _ave(base, ave[1], TAU * i / PASSOS, sobe)
				var e: Vector3 = p[0] - p[1]
				var d: Vector3 = p[0] + p[1]
				bate_torre += int(_bate(torres, e, d))
				bate_casa += int(_bate(casas, e, d))
				for q: Vector3 in [e, p[0], d]:
					if _bate(torres, Cenario.CAMARA, Cenario.CAMARA + (q - Cenario.CAMARA) * 1.6):
						tapa += 1
						break
		var nome := "a gaivota em volta de %s" % base
		_ver(bate_torre == 0, "%s não atravessa torres (%d)" % [nome, bate_torre])
		_ver(bate_casa == 0, "%s não atravessa casas (%d)" % [nome, bate_casa])
		_ver(tapa == 0, "%s não se cruza com torres na imagem (%d)" % [nome, tapa])
	_ver(c.vida._voo.visible, "há gaivotas no cais")
	c.vestir(1)
	_ver(not c.vida._voo.visible, "não há gaivotas no Douro")
	c.vestir(0)
	_ver(c.vida._voo.visible, "e voltam ao regressar ao cais")
	var s := Sons.new()
	root.add_child(s)
	for ha: bool in [true, false]:
		for v in s._vozes:
			v.stop()
		s.gaivotas = ha
		s._gaivota = 0.0
		s._process(0.1)
		var ouve := s._vozes.any(func(v: AudioStreamPlayer) -> bool: return v.playing)
		_ver(ouve == ha, "ouve-se uma gaivota" if ha else "no Douro não se ouve nenhuma")
	print("falhas: ", falhas)
	quit(1 if falhas else 0)
