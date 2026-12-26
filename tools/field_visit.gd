extends "res://tools/test_fieldcraft.gd"
## Short walks inside a live Boot session for visual and service checks.
const Save=preload("res://core/save_game.gd")
var game
var views:=""
var shots:=0
var travel:={}

func begin(region:String,version:="sword")->void:
	db=root.get_node("Data")
	Save.use_test_slot()
	var args:=OS.get_cmdline_user_args()
	if args and args[0].is_absolute_path():
		views=args[0]
		DirAccess.make_dir_recursive_absolute(views)
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.snd.music_on=false
	game.snd.sfx_on=false
	game.snd.stop_music()
	if not await preload("regional_start.gd").enter(game,region,"carried",version):issue("regional transfer")
	game._close_all_dialogs()
	world=game.world
	for s in world.warp_ready.get_connections():world.warp_ready.disconnect(s.callable)
	world.warp_ready.connect(emitted)
	game.save_data.js_repel=10000

func enter(mid:String,f:Dictionary)->void:
	current=mid
	var m:Dictionary=db.load_map(mid.get_slice("_",0),mid)
	world.bike=false
	world.taken=game._flags()
	world.taken.merge(f,true)
	world.load_map(m)
	world.warp_to(vec(m.spawn))
	world.finish_walk()
	world.refresh_story_actors(world.taken)
	game._refresh_hud()
	travel=flood(PackedByteArray(),{})

func stand(x:int,y:int,facing:="up")->bool:
	if not replay(travel,Vector2i(x,y)):return false
	world.facing=facing
	world.finish_walk()
	world.last_obj={}
	world.last_npc={}
	world.last_event=""
	return true

func photo(tag:String)->void:
	if views.is_empty():return
	world.cam.force_update_scroll()
	for frame in 2:await process_frame
	await RenderingServer.frame_post_draw
	if root.get_texture().get_image().save_png(views+"/"+tag+".png")!=OK:issue("snapshot "+tag)
	shots+=1

func choose(title:String)->bool:
	for layer in game.menu_layer.get_children():
		if layer.is_queued_for_deletion() or not layer.visible:continue
		for b in layer.find_children("*","Button",true,false):
			if b.is_visible_in_tree() and not b.disabled and b.text==title:
				b.pressed.emit()
				return true
	issue("no button "+title)
	return false

func done()->void:
	game.queue_free()
	for i in 8:await process_frame
	Save.clear_test_slot()
	quit(int(not problems.is_empty()))

func walk(to:Vector2i)->bool:
	var start:Vector2i=world.player_pos
	var prev:={start:null}
	var queue:Array[Vector2i]=[start]
	var i:=0
	while i<queue.size() and not prev.has(to):
		var p:=queue[i]
		i+=1
		for d in DIR:
			var dest:Vector2i=p+d
			if prev.has(dest) or not world.warp_at(dest).is_empty() or not world.can_enter(dest,d):continue
			queue.append(dest)
			prev[dest]=p
	if not prev.has(to):issue("unreachable "+str([start,to]));return false
	var moves:Array[Vector2i]=[]
	while to!=start:
		var before:Vector2i=prev[to]
		moves.push_front(to-before)
		to=before
	for d in moves:
		if not world.step(d):issue("stuck "+str([world.player_pos,d,world.walking,world.player_pos+d,world.can_enter(world.player_pos+d,d),world.can_step(d),world.tile_size,world.last_event,world._npc_at(world.player_pos+d).get("role","")]));return false
		world.tick_walk(1.0)
		steps+=1
		if not passage.is_empty():issue("wrong warp");return false
	world.facing="up"
	world.finish_walk()
	world.last_npc={}
	world.last_obj={}
	world.last_event=""
	return true

func go_across(d:Vector2i,mid:String,expected:Vector2i)->bool:
	passage={}
	if not world.step(d):issue("stuck at door "+str(world.player_pos));return false
	world.tick_walk(1.)
	steps+=1
	var row:Dictionary=world.warp_at(world.player_pos)
	if passage.is_empty() and world.WARP_DIR.get(row.get("trigger",""),Vector2i.ZERO)==d:
		if not world.step(d):issue("blocked outward step");return false
		world.tick_walk(1.)
		steps+=1
	if passage.get("map","")!=mid:issue("wrong exit "+str(passage));return false
	current=mid
	world.load_map(db.load_map(mid.get_slice("_",0),mid))
	world.refresh_story_actors(world.taken)
	world.arrive(passage)
	world.finish_walk()
	passage={}
	game._refresh_hud()
	if world.player_pos!=expected or world.is_blocked(expected):
		issue("bad arrival "+str([world.player_pos,expected]))
		return false
	transitions+=1
	travel=flood(PackedByteArray(),{})
	return true
