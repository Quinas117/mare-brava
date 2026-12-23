class_name Baralhos
extends RefCounted
## Guarda o baralho escolhido na pasta de dados do jogador.

const FICHEIRO := "user://baralho.cfg"

static func valido(b: Variant) -> bool:
	if not b is Array or b.size() != Cartas.TAMANHO_BARALHO:
		return false
	var vistas := {}
	for id in b:
		if not Cartas.CARTAS.has(id) or vistas.has(id):
			return false
		vistas[id] = true
	return true

static func ler() -> Array:
	var f := ConfigFile.new()
	if f.load(FICHEIRO) == OK:
		var b: Variant = f.get_value("baralho", "cartas", [])
		if valido(b):
			return b
	return Cartas.BARALHO.duplicate()

static func guardar(b: Array) -> void:
	var f := ConfigFile.new()
	f.set_value("baralho", "cartas", b)
	var erro := f.save(FICHEIRO)
	if erro != OK:
		push_warning("Não foi possível guardar o baralho: %s" % error_string(erro))
