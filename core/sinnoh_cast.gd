extends RefCounted

const ART := "res://assets/platinum/actors/"
const DIRECTIONS := {"down":[0,3,4],"up":[1,5,6],"left":[2,7,8],"right":[9,10,11]}
static var records: Dictionary = {}
static var atlas: Texture2D
static var frames: Dictionary = {}

static func character(row: Dictionary) -> String:
	if row.get("cabin_rest",false):return "cabin_rest"
	if records.is_empty(): records=JSON.parse_string(FileAccess.get_file_as_string(ART+"cast.json"))
	var key := str(row.get("platinum_gfx","")).trim_prefix("OBJ_EVENT_GFX_").to_lower()
	if key=="var_0" and (str(row.get("local_id","")).contains("COUNTERPART") or str(row.get("local_id","")).contains("DAWN")): key="dawn"
	if key in ["heroine","heroine_normal","dawn_normal"]: key="dawn"
	return key if records.has(key) else ""

static func draw(sprite: Sprite2D, identity: String, face: String, stride := 0) -> void:
	if identity=="cabin_rest":
		if not sprite.has_meta("rest"):
			draw(sprite,"ninja_boy","down")
			sprite.self_modulate=Color.TRANSPARENT
			var rest:=CabinRest.new()
			rest.boy=sprite.texture
			sprite.set_meta("rest",true)
			sprite.add_child(rest)
		return
	if records.is_empty(): records=JSON.parse_string(FileAccess.get_file_as_string(ART+"cast.json"))
	if identity in ["cyclist_f","cyclist_m"]:
		var suit:={"native_gfx":"OBJ_EVENT_GFX_CYCLING_TRIATHLETE_"+identity.right(1).to_upper()}
		preload("res://core/hoenn_field.gd").draw(sprite,suit,face,stride)
		return
	var idx := int(DIRECTIONS.get(face,DIRECTIONS.down)[clampi(stride,0,2)])
	var pose := identity+"/"+str(idx)
	if not frames.has(pose):
		if not atlas: atlas=load(ART+"cast.png")
		var rect: Array = records[identity]
		var frame := AtlasTexture.new()
		frame.atlas=atlas
		# The origin-form sheet packs two wing poses vertically in each
		# atlas cell. The altered form occupies its whole 32-pixel cell.
		var height:=16 if identity=="giratina_origin" else 32
		var y:=int(rect[1])+(16 if height==16 and stride!=1 else 0)
		frame.region=Rect2(int(rect[0])+idx*int(rect[2]),y,int(rect[2]),height)
		frame.filter_clip=true
		frames[pose]=frame
	sprite.texture=frames[pose]

# The pillow is 24 px east of the seat. Reuse the boy's real portrait
# under a folded sheet. The seat is an additional A-button approach.
class CabinRest extends Node2D:
	var boy:Texture2D

	func _draw()->void:
		draw_rect(Rect2(-6,3,13,11),Color("4a3848"))
		draw_rect(Rect2(-5,4,11,7),Color("b98258"))
		draw_rect(Rect2(-4,5,9,2),Color("efc77e"))
		draw_rect(Rect2(-4,12,9,2),Color("855541"))
		draw_texture_rect_region(boy,Rect2(16,-8,16,13),Rect2(0,11,16,13))
		for x in [21,25]:
			draw_rect(Rect2(x,2,2,2),Color("f6cead"))
			draw_rect(Rect2(x-1,3,3,1),Color("62424a"))
		draw_rect(Rect2(13,5,22,3),Color("a4cadd"))
		draw_rect(Rect2(14,5,20,1),Color("f0f3ce"))
