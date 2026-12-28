extends RefCounted

static var atlas := preload("res://core/regional_cast_atlas.gd").new("galar")

static func data() -> Dictionary:
	return atlas.data()

static func character(row: Dictionary) -> String:
	if row.get("field_form","")=="eternamax":return "eternamax"
	return atlas.character(row)

static func draw(sprite: Sprite2D, identity: String, face: String, stride := 0) -> void:
	if identity=="eternamax":
		sprite.texture=preload("res://core/dex_art.gd").texture(890,"ETERNATUS_ETERNAMAX",false)
		return
	atlas.draw(sprite, identity, face, stride)

static func portrait(speaker: String) -> Texture2D:
	return atlas.portrait(speaker)
