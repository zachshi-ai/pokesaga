extends "res://tools/island_visit.gd"
## Boot and walking probes for Galar. Movement between destinations uses
## the same door tiles, approach squares and collision as ordinary play.
var casts:=0
var saved:=0
var retired:=0
var screens:=0

func door(place:String,dir:Vector2i)->bool:
	var mid:=place if place.get_slice("_",0) in ["galar","crown","armor"] else "galar_"+place
	for w in world.map_data.warps:
		if w.to.map!=mid or w.get("lane",false):continue
		if not walk(vec(w.at)-dir):return false
		return go_across(dir,mid,vec(w.to.at))
	issue("missing door "+mid)
	return false

func face(at:Vector2i,key:String,value:String)->bool:
	if not speak(at,key,value):return false
	casts+=1
	return true

func scene(changes:Dictionary)->void:
	world.taken.merge(changes,true)
	world.refresh_story_actors(world.taken)
	travel=flood(PackedByteArray(),{})

func clear_at(x:int,y:int)->void:
	if world._npc_at(Vector2i(x,y)).is_empty():retired+=1
	else:issue("actor still present at "+str([x,y]))

func store_here()->bool:
	var at:Vector2i=world.player_pos
	world.finish_walk()
	if not game._persist():issue("save");return false
	game._restore_from_save()
	if world.player_pos!=at or world.map_data.id!=current:issue("reload "+str([current,at,world.player_pos]));return false
	travel=flood(PackedByteArray(),{})
	saved+=1
	return true

func panel(where:Vector2i,script:String,tag:="")->bool:
	if not walk(where):return false
	game._on_action()
	await process_frame
	if not game.menu_layer.get_child_count():issue("missing "+script);return false
	var ui=game.menu_layer.get_child(-1)
	if not ui.get_script() or not ui.get_script().resource_path.ends_with(script+".gd"):
		issue("wrong panel "+script)
		return false
	if script=="world_atlas" and (ui.here_region!="galar" or ui.travel):
		issue("wall map destination")
		return false
	if tag!="":await photo(tag)
	ui.closed.emit()
	ui.queue_free()
	await process_frame
	if game.panel_open:issue("open "+script);return false
	screens+=1
	return true

func read_at(x:int,y:int,msg:String,dir:="up")->bool:
	if not walk(Vector2i(x,y)):return false
	world.facing=dir
	game._on_action()
	var line:=str(game._last_dialog_lines())
	if not line.contains(msg):issue("expected "+msg+" got "+line);return false
	game._close_all_dialogs()
	return true
