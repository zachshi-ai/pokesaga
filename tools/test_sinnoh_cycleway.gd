extends "res://tools/test_sinnoh_towns.gd"
## The road through the gates and a walk under it, without reloading a
## fixture between the road, its two caves and the return journey.
const NORTH:="route_206_cycling_road_north_gate"
const SOUTH:="route_206_cycling_road_south_gate"
const ROAD:="sinnoh_206"
const TUNNEL:="wayward_cave_1f"
var checks:=0
var saves:=0
var mounted:=0
var chops:=0
var rails:=0

func seek(x:int,y:int,surf:=false)->bool:
	if not issues.is_empty():return false
	var grid:=road()
	grid.fill(255)
	return go(Vector2i(x,y),grid,surf)

func level(up:bool,restore:=false)->void:
	if not issues.is_empty():return
	if current!=ROAD:report("left the road");return
	var field=world._tile_nodes[0]
	if field.cycleway==null or field.cycleway.visible!=up or field.cycleway.texture==null:
		report("art at "+str(world.player_pos));return
	if world.taken.platinum_cycling_deck!=up or world.bike!=up or world.objects.is_empty()!=up:
		report("mount or objects on wrong level "+str([world.bike,world.taken.platinum_cycling_deck,world.objects.size()]));return
	if world.emerald_collision!=world.map_data.platinum_cycling["deck" if up else "ground"]:
		report("terrain differs from art");return
	var seen:=0
	for i in world.npcs.size():
		var row:Dictionary=world.npcs[i]
		if row.get("platinum_gfx","").begins_with("OBJ_EVENT_GFX_CYCLIST"):
			var actor:Sprite2D=world._npc_nodes[i*2+1]
			if not actor.texture is AtlasTexture or not actor.texture.atlas.resource_path.contains("CyclingTriathlete"):
				report("unmounted cyclist "+str(row.at));return
			seen+=1
	if seen!=(8 if up else 0):report("cyclists "+str(seen));return
	if up:
		if not world._player_sprite.texture.resource_path.ends_with("rotom_bike_land.png"):report("player on foot");return
		if world.npcs.size()!=9 or world.cam.limit_top> -24:report("missing north gate or sign");return
		game._toggle_bike()
		if not world.bike:report("dismounted in traffic");return
		if not world._warp_from(Vector2i(11,35),U).is_empty():report("cave on bridge");return
		mounted+=1
	else:
		if world._warp_from(Vector2i(11,35),U).is_empty():report("tunnel not open");return
		if not world._npc_at(Vector2i(11,35)).is_empty():report("cyclist blocking tunnel");return
	checks+=1
	if not restore:return
	var at:Vector2i=world.player_pos
	if not game._persist():report("save failed");return
	# Old saves never equipped the bike on entry.
	if up:game.save_data.bike=false
	game._restore_from_save()
	world.finish_walk()
	game._close_all_dialogs()
	if current!=world.map_data.id or world.player_pos!=at:report("landed elsewhere on reload");return
	saves+=1
	level(up)

func rail(x:int,y:int,d:Vector2i)->void:
	if not seek(x,y):return
	if world.can_step(d) or world.step(d):report("over rail "+str([x,y,d]));return
	rails+=1

func cut_at(x:int,y:int,face:Vector2i)->void:
	if not seek(x,y):return
	if world.can_step(face):report("no tree on approach "+str([x,y]));return
	world.facing=DIR[face]
	game._on_action()
	game._close_all_dialogs()
	if not world.can_step(face):report("cut failed "+str([x,y]));return
	chops+=1

func road_trip()->void:
	load_start("eterna",16,57)
	var rule:Dictionary=world._warp_from(world.player_pos,D)
	game._flags().s_bike=false
	if load("res://core/sinnoh_campaign.gd").gate(rule.get("to",rule),game._flags(),world.map_data).is_empty():
		report("bicycle not required");return
	game._flags().s_bike=true
	crossing(D,NORTH,7,2)
	leave(7,12,D,"206",16,0)
	level(true,true)
	rail(11,24,L)
	rail(18,26,R)
	if seek(11,36):
		present(11,35,"CYCLIST_MEGAN")
		level(true,true)
	rail(12,75,R)
	rail(17,75,L)
	leave(14,105,D,SOUTH,7,2)
	leave(7,12,D,"206",14,112)
	level(false,true)
	cut_at(22,115,U)
	cut_at(23,115,U)
	cut_at(23,103,R)
	take(24,103,R,"PP_UP")
	take(14,75,D,"BURN_HEAL")
	take(25,72,U,"ETHER",true)
	take(8,59,L,"TINYMUSHROOM",true)
	take(26,56,U,"SUPER_REPEL")
	take(5,47,L,"POISON_BARB")
	if not seek(11,36):return
	level(false,true)
	leave(11,35,U,TUNNEL,30,55)
	leave(30,55,D,"206",11,35)
	level(false,true)
	leave(22,31,U,TUNNEL,41,53)
	leave(41,53,D,"206",22,31)
	level(false)
	cut_at(22,113,D)
	leave(14,112,U,SOUTH,7,12)
	leave(7,2,U,"206",14,105)
	level(true,true)
	leave(17,0,U,NORTH,7,12)
	leave(7,2,U,"eterna",16,57)

func run()->void:
	db=root.get_node("Data")
	Side=load("res://core/sinnoh_side.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"sinnoh")
	game._close_all_dialogs()
	world=game.world
	era="sinnoh"
	world.taken=game._flags()
	game._flags().s_started=true
	var members:=load("res://core/party.gd")
	game.save_data.js_repel=1000
	game.save_data.party=members.compact([members.make(392,82,[53,249,70,431]),members.make(395,79,[57,127,432])])
	game._flags().merge({"s_mine":true,"s_poketch":true,"s_coronet_cyrus":true,"s_fantina_ready":true},true)
	game._flags().merge({"s_bike":true,"s_forest_exit":true,"s_hm_1":true,"s_badge_2":true},true)
	game._give_item("自行车",1,"key")
	game.save_data.party=members.compact([members.make(400,72,[15,57,70])])
	road_trip()
	if issues.is_empty() and (saves!=6 or finds!=6 or rails!=4 or chops!=4 or transitions!=12):report("partial journey")
	print("SINNOH CYCLEWAY ","PASS" if issues.is_empty() else "FAIL"," checks=",checks," rides=",mounted," trees=",chops," rails=",rails,
		" saves=",saves," transitions=",transitions," steps=",steps," finds=",finds," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
