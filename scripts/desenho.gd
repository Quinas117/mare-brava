class_name Desenho
extends RefCounted
## Cores do jogo.

const VIDRADO := Color("eef3f5")
const COBALTO := Color("1f4e9e")
const FUNDO := Color("12295c")
const OCRE := Color("e3a51f")
const AREIA := Color("e9cf94")
const VERDE := Color("3f8f78")
const PEDRA := Color("a9b4bd")
const PELE := Color("e2ad86")
const TINTA := Color("0a262c")     # fundo das placas, da cor da água funda
const ESPUMA := Color("6fdcd6")    # energia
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
