class_name Desenho
extends RefCounted
## Cores do jogo.

const VIDRADO := Color("eef3f5")
const COBALTO := Color("1f4e9e")
const TINTA_AZUL := Color("143a7a")  # letra pintada nos azulejos
const FUNDO := Color("12295c")
const OCRE := Color("e3a51f")
const AREIA := Color("e9cf94")
const VERDE := Color("3f8f78")
const PEDRA := Color("a9b4bd")
const PELE := Color("e2ad86")
const TINTA := Color("0a262c")     # fundo das placas, da cor da água funda
const ESPUMA := Color("6fdcd6")    # energia
const BAIXIO := Color("1f7d84")    # água rasa, junto à espuma
const CARTA := Color("fbf6ea")
const JANELA := Color("cfe3e0")    # fundo do quadro dos feitiços no baralho
const SOL := Color("ffc857")       # botão principal e o que está escolhido
const EQUIPA := [Color("2f6fc4"), Color("eda91c")]
const EQUIPA_ESCURA := [Color("173f7d"), Color("94600c")]

static var _placas := {}

## Placa de cantos redondos, com sombra leve. Guarda cada uma para não a criar em todas as imagens.
static func placa(cor: Color, raio := 14, rebordo := Color.TRANSPARENT, sombra := 0) -> StyleBoxFlat:
	var chave := [cor, raio, rebordo, sombra]
	if not _placas.has(chave):
		var s := StyleBoxFlat.new()
		s.bg_color = cor
		s.set_corner_radius_all(raio)
		s.corner_detail = 10
		if rebordo.a > 0:
			s.border_color = rebordo
			s.set_border_width_all(3)
		s.shadow_color = Color(0, 0.04, 0.06, 0.35)
		s.shadow_size = sombra
		s.shadow_offset = Vector2(0, sombra * 0.4)
		_placas[chave] = s
	return _placas[chave]

static func coroa(tela: CanvasItem, c: Vector2, cor: Color, k := 1.0) -> void:
	var pontos := PackedVector2Array()
	for q in [[-10, 8], [-12, -5], [-5, 0], [0, -9], [5, 0], [12, -5], [10, 8]]:
		pontos.append(c + Vector2(q[0], q[1]) * k)
	tela.draw_colored_polygon(pontos, cor)
	pontos.append(pontos[0])
	tela.draw_polyline(pontos, cor, 1.0, true)

static func taca(tela: CanvasItem, c: Vector2, cor: Color, k := 1.0) -> void:
	for lado in [-1, 1]:
		tela.draw_arc(c + Vector2(lado * 8, -5) * k, 5 * k, -PI / 2 if lado > 0 else PI / 2, PI / 2 if lado > 0 else PI * 1.5, 12, cor, 2.4 * k, true)
	var copa := PackedVector2Array([Vector2(-9, -12), Vector2(9, -12)])
	for i in 9:
		copa.append(Vector2(9 * cos(i * PI / 8), -5 + 9 * sin(i * PI / 8)))
	for i in copa.size():
		copa[i] = c + copa[i] * k
	tela.draw_colored_polygon(copa, cor)
	tela.draw_rect(Rect2(c + Vector2(-1.8, 3) * k, Vector2(3.6, 6) * k), cor)
	tela.draw_rect(Rect2(c + Vector2(-6.5, 8.5) * k, Vector2(13, 3.5) * k), cor)
