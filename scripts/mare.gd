class_name Mare
extends ColorRect
## A água que serve de fundo aos menus. Avança e recua para mudar de ecrã.

const FORA := -0.12    # recuou toda
const CHEIA := 1.15    # tapa o ecrã inteiro

var cobertura := FORA
var agitacao := 0.0
var _fase := 0.0
var _onda: Tween

func _init() -> void:
	var m := ShaderMaterial.new()
	m.shader = preload("res://realista/mare.gdshader")
	m.set_shader_parameter("fundo", Desenho.TINTA)
	m.set_shader_parameter("baixio", Desenho.BAIXIO)
	m.set_shader_parameter("espuma", Desenho.ESPUMA)
	material = m
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_preset(PRESET_FULL_RECT)

func correr(ate: float, tempo := 0.7) -> void:
	if _onda != null:
		_onda.kill()
	_onda = create_tween()
	_onda.tween_property(self, "cobertura", ate, tempo).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

func agitar(quanto: float) -> void:
	create_tween().tween_property(self, "agitacao", quanto, 0.5)

func _process(dt: float) -> void:
	visible = cobertura > FORA + 0.001
	if not visible:
		return
	_fase += dt * lerpf(0.8, 2.3, agitacao)
	var m: ShaderMaterial = material
	m.set_shader_parameter("fase", _fase)
	m.set_shader_parameter("cobertura", cobertura)
	m.set_shader_parameter("agitacao", agitacao)
