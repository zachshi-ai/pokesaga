extends RefCounted
## Sitting is a field pose. The player, save and trigger checks all keep the
## dry tile in front of the seat. Starting a step returns to that tile.
var offset:=Vector2i.ZERO
var material:ShaderMaterial

func sit(w)->bool:
	if w.walking or w.surfing or w.bike or offset!=Vector2i.ZERO:return false
	var delta:Vector2i=w._dir_vec()
	for r in w.map_data.get("hoenn_art",{}).get("seats",[]):
		if w.player_pos+delta!=Vector2i(r[0],r[1]) or -delta!=Vector2i(r[2],r[3]):continue
		offset=delta
		w._sync_player()
		return true
	return false

func stand(w)->bool:
	if offset==Vector2i.ZERO:return false
	offset=Vector2i.ZERO
	w._sync_player()
	return true

func pose(w,actor:Sprite2D)->void:
	if offset==Vector2i.ZERO:
		if material!=null and actor.material==material:actor.material=null
		return
	actor.frame=2 if offset.x else (1 if offset.y>0 else 0)
	actor.flip_h=offset.x<0
	actor.position+=Vector2(offset*16)+Vector2(-2*offset.x,1 if offset.y<0 else -4 if offset.y>0 else -1)
	actor.z_index+=offset.y*2
	# A bench facing away from us draws its back across the sitter.
	if offset.y>0:actor.z_index-=2
	w._player_shadow.visible=false
	if material==null:
		material=ShaderMaterial.new()
		material.shader=preload("res://core/field_seat.gdshader")
	material.set_shader_parameter("turned",offset.x!=0)
	actor.material=material
