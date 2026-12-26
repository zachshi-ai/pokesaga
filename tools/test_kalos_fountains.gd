extends "res://tools/test_kalos_boulevards.gd"
## Follow the plazas with real collision. A story guest must never be
## able to occupy the base. Reopen the map and advance each animation.
var bowls:=0
var pictures:=0
var relocations:=0
var visited:={}
var checks:=0

func animated_bowl(x:int,y:int)->void:
	var field=world._tile_nodes[0]
	field._process(0.)
	for sprite in field.animated:
		if sprite.position!=Vector2(x-1,y-2)*16:continue
		if sprite.texture.get_size()!=Vector2(48,48):continue
		var cycle:={}
		for i in 8:
			var id:String=sprite.texture.resource_path
			cycle[id]=true
			visited[id.get_file().split("_")[1]]=true
			field._process(.125)
		if cycle.size()!=8:report("frozen fountain "+str([x,y]))
		pictures+=cycle.size()
		return
	report("absent basin at "+str([x,y]))

func block_walk(key:String)->void:
	if not issues.is_empty():return
	var m:Dictionary=db.load_map("kalos","kalos_"+key)
	place(key,m.spawn[0],m.spawn[1])
	for row in m.hoenn_art.street_props:
		if "/fount_" not in str(row[0]):continue
		var x:=int(row[1])
		var y:=int(row[2])
		for a in range(x-1,x+2):
			for b in range(y-1,y+1):
				var pos:=Vector2i(a,b)
				if not world.blocked_by_terrain(pos) or not world._npc_at(pos).is_empty():
					report("basin footprint "+str(pos))
		for dir in [D,L,U,R,D]:
			var reach:=9 if key=="4" else 2
			var pos:Vector2i=Vector2i(x,y-1)+dir*reach
			if key!="4" and dir==U:pos+=D
			if not seek(pos.x,pos.y):return
			if key!="4" and world.step(-dir):
				report("entered plinth "+str(pos));return
			if key=="4" and (world.is_water(pos) or world.surfing):report("left skating loop")
			checks+=1
		animated_bowl(x,y)
		await shot(key+"-"+str(x))
		if not issues.is_empty():return
		reload_walk()
		animated_bowl(x,y)
		bowls+=1
		await process_frame

func clinic()->void:
	if not issues.is_empty():return
	for x in [184,185,186]:
		for y in [94,95]:
			var frame:Dictionary=game.save_data.duplicate(true)
			frame.region="kalos"
			frame.map="kalos_"+P
			frame.street_plan_revision=1
			frame.pos=[x,y]
			frame.surfing=false
			if not Save.save(frame):report("save old plaza");return
			game._restore_from_save()
			game._close_all_dialogs()
			current=world.map_data.id
			if current!=frame.map or world.player_pos!=Vector2i(x,93 if y==94 else 96) or world.is_blocked(world.player_pos):
				report("old plaza "+str([x,y,world.player_pos]));return
			reload_walk()
			if not seek(182,96) or not seek(188,96) or not seek(183,103):return
			relocations+=1

func run()->void:
	db=root.get_node("Data")
	var args:=OS.get_cmdline_user_args()
	if not args.is_empty() and args[0].is_absolute_path():snapshots=args[0]
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.snd.music_on=false
	game.snd.sfx_on=false
	game.snd.stop_music()
	await preload("regional_start.gd").enter(game,"kalos")
	game._close_all_dialogs()
	world=game.world
	game._flags().merge({"k_starter":656,"k_rules":true,"k_dressed":true,"k_plant":true,
		"k_prism":true,"k_giant":true,"k_dex_helpers":true,"k_parade":true},true)
	game.save_data.party=[load("res://core/party.gd").make(130,56,[33,57,127])]
	for key in ["aquacorde","santalune","4",S,W,N,E,B,P,C]:await block_walk(key)
	clinic()
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	if bowls!=24 or visited.size()!=9 or relocations!=6:report("incomplete survey")
	print("KALOS FOUNTAINS ","PASS" if issues.is_empty() else "FAIL"," bowls=",bowls," sides=",checks,
		" steps=",steps," styles=",visited.size()," frames=",pictures," old=",relocations," saves=",saves)
	quit(0 if issues.is_empty() else 1)
