extends Node2D
## Barras de vida por cima das figuras.

const ALTURA := {"craque": 2.5, "padeira": 2.6, "caretos": 2.1, "adamastor": 3.5, "guarita": 3.5, "castelo": 4.7, "mister": 2.7, "viriato": 3.1, "galo": 4.0, "fadista": 2.6, "sardinhas": 1.7, "caravela": 3.6}
var arena: Arena
var _pintadas := false
var visiveis := false  # no menu não se mostram
var letra: Font = preload("res://fontes/texto.woff2")

func _process(_dt: float) -> void:
	if visiveis or _pintadas:
		_pintadas = visiveis
		queue_redraw()

func _draw() -> void:
	if arena == null or arena.p == null or not visiveis:
		return
	for u in arena.p.tropas:
		if u.chegada > 0 or (not u.torre and u.vida >= u.d.vida):
			continue
		var w := 62.0 if u.torre else (48.0 if u.tipo == "adamastor" else 30.0)
		var c := arena.ecra(arena.onde_esta(u), ALTURA.get(u.tipo, 2.4))
		var r := Rect2((c - Vector2(w / 2, 4)).round(), Vector2(w, 7))
		draw_rect(r.grow(2), Desenho.FUNDO)
		draw_rect(r, Desenho.VIDRADO)
		draw_rect(Rect2(r.position, Vector2(w * clampf(u.vida / u.d.vida, 0, 1), 7)), Desenho.EQUIPA[u.lado])
		if u.torre:
			var q := r.position - Vector2(0, 5)
			draw_string_outline(letra, q, str(ceili(u.vida)), HORIZONTAL_ALIGNMENT_CENTER, w, 17, 6, Desenho.VIDRADO)
			draw_string(letra, q, str(ceili(u.vida)), HORIZONTAL_ALIGNMENT_CENTER, w, 17, Desenho.FUNDO)
