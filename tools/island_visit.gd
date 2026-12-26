extends "res://tools/field_visit.gd"

func through(name:String,d:Vector2i)->bool:
	var mid:="alola_"+name
	for w in world.map_data.warps:
		if w.to.map!=mid or w.get("lane",false):continue
		var front:=vec(w.at)-d
		if not walk(front):return false
		return go_across(d,mid,vec(w.to.at))
	issue("missing door "+mid)
	return false

func speak(at:Vector2i,key:String,id:String)->bool:
	for d in DIR:
		if not travel.has(at-d):continue
		if not walk(at-d):return false
		world.facing=DIR[d]
		world.finish_walk()
		world.step_interact()
		if world.last_npc.get(key,"")==id:return true
	issue("cannot address "+id+" at "+str(at))
	return false
