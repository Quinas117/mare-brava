extends Node2D
## Barras de vida por cima das figuras.

const ALTURA := {"craque": 3.7, "padeira": 3.7, "caretos": 3.3, "adamastor": 5.1, "guarita": 4.1, "castelo": 7.3, "mister": 3.7, "viriato": 3.9, "galo": 4.2, "fadista": 3.6, "sardinhas": 1.7, "caravela": 3.9, "sebastiao": 4.0, "zepovinho": 4.1, "forcados": 3.6, "varina": 4.3, "baleeiro": 3.9}
var arena: Arena
var _pintadas := false
var visiveis := false  # no menu não se mostram
var letra: Font = preload("res://fontes/texto.woff2")
var titulo: Font = preload("res://fontes/titulo.woff2")
var _fundo := Desenho.placa(Color(Desenho.TINTA, 0.85), 5)
var _cheia: Array = Desenho.EQUIPA.map(func(cor: Color): return Desenho.placa(cor.lightened(0.12), 3))
var _contorno := Color(Desenho.TINTA, 0.9)

func _process(_dt: float) -> void:
	if visiveis or _pintadas:
		_pintadas = visiveis
		queue_redraw()

func _draw() -> void:
	if arena == null or arena.p == null or not visiveis:
		return
	for u in arena.p.tropas:
		if u.provocado > 0 and u.nevoa <= 0:  # só pensa em quem lhe fez o manguito
			var a := arena.ecra(arena.onde_esta(u), ALTURA.get(u.tipo, 2.4)) + Vector2(-20, -8)
			a.y = maxf(a.y, 104)  # nunca atrás do relógio
			draw_string_outline(titulo, a, "!", HORIZONTAL_ALIGNMENT_CENTER, 40, 38, 9, _contorno)
			draw_string(titulo, a, "!", HORIZONTAL_ALIGNMENT_CENTER, 40, 38, Desenho.SOL)
		if u.chegada > 0 or u.nevoa > 0 or (not u.torre and u.vida >= u.d.vida):
			continue
		var w := 62.0 if u.torre else (48.0 if u.tipo == "adamastor" else 30.0)
		var c := arena.ecra(arena.onde_esta(u), ALTURA.get(u.tipo, 2.4))
		var r := Rect2((c - Vector2(w / 2, 4)).round(), Vector2(w, 7))
		draw_style_box(_fundo, r.grow(2))
		draw_style_box(_cheia[u.lado], Rect2(r.position, Vector2(maxf(4, w * clampf(u.vida / u.d.vida, 0, 1)), 7)))
		if u.torre:
			var q := r.position - Vector2(0, 5)
			var vida := str(ceili(u.vida))
			draw_string_outline(letra, q, vida, HORIZONTAL_ALIGNMENT_CENTER, w, 17, 5, _contorno)
			draw_string(letra, q, vida, HORIZONTAL_ALIGNMENT_CENTER, w, 17, Desenho.VIDRADO)
