extends "res://tools/test_unova_highlands.gd"
## Walk to the gallery from the city. Inspect the two entrances, wetland
## detour, fourteen transparent panels and the return path without warping.
var panels:=0
var meetings:=0
var weather_checks:=0

func stage_event(x:int,y:int,key:String,guest:=false)->void:
	if not issues.is_empty():return
	var at:=Vector2i(x,y)
	if world._npc_at(at).get("local_id","")!=key:report("missing "+key+" "+str(world._npc_at(at)).left(148));return
	if guest and world._npc_at(at+Vector2i(2,-1)).get("local_id","")!=key+"_guest1":report("missing guest")
	game._flags()[key]=true
	world.refresh_story_actors(game._flags())
	if not world._npc_at(at).is_empty():report("remained "+key)
	if guest and not world._npc_at(at+Vector2i(2,-1)).is_empty():report("guest stayed")
	meetings+=1

func walkway()->void:
	if not issues.is_empty():return
	var windows:Array=world.map_data.hoenn_art.rail_bays
	if windows.size()!=7:report("no panels")
	read_at(20,153,"up")
	for x in [9,21]:
		for j in 7:
			var bay:Array=windows[6-j if x==9 else j]
			var y0:int=int(bay[1 if x==9 else 0])
			var y1:int=int(bay[0 if x==9 else 1])
			if not seek(x,y0):return
			if j==3:resume()
			await preload("walk_photo.gd").save(self,era+"-bay"+str(x)+"-"+str(j))
			for y in range(y0,y1,signi(y1-y0)):
				if not world.step(Vector2i(0,signi(y1-y0))):report("panel blocked");return
				world.tick_walk(1.)
				steps+=1
			if world.player_pos!=Vector2i(x,y1) or world.surfing:report("panel end")
			panels+=1
	read_at(11,39,"up")
	if era=="bw":
		seek(15,41)
		stage_event(15,40,"u1_bridge_ghetsis",true)
	seek(7,33)
	leave(Vector2i.UP,zone(349),1,8)
	read_at(1,4,"up")
	await field_view(era+"-north-hall")
	read_at(11,10,"down")
	seek(13,9)
	leave(Vector2i.RIGHT,"9",16,15)
	seek(16,15)
	leave(Vector2i.LEFT,zone(349),13,7)
	seek(1,7)
	leave(Vector2i.LEFT,"tubeline_bridge",7,33)
	seek(15,36)
	await preload("walk_photo.gd").save(self,era+"-top")
	seek(15,154)
	seek(7,158)
	leave(Vector2i.DOWN,zone(347),14,8)
	seek(2,8)
	leave(Vector2i.LEFT,"8",51,20)
	seek(18,31)
	arrival(Vector2i.DOWN,"icirrus",50,32,false)

func tour(period:String)->void:
	era=period
	var late:=era=="b2"
	game._flags().merge({"u1_started":true,"u1_badge_3":true,"u1_badge_5":true,"u1_bridge":true,
		"u1_hm_3":true,"u1_surf":true,"u1_light_stone":true,"u1_ghetsis":late,"u2_started":late,
		"u2_zinzolin":late,"u2_champion":late,"u2_badge_5":late,"u2_surf":late},true)
	db.set_unova_era(era)
	for code in ["8",zone(346)]:
		var m:Dictionary=db.load_map("unova","unova_"+code)
		for month in [1,4]:
			var weather:Dictionary=load("res://core/unova_seasons.gd").apply(m,month)
			if weather.hoenn_art.has("snow_layers")!=(month==4):report("season")
			current=m.id
			world.taken=game._flags()
			world.load_map(weather)
			world.refresh_story_actors(game._flags())
			world.warp_to(Vector2i(18,31) if code=="8" else Vector2i(29,48))
			world.finish_walk()
			world.running=false
			game._refresh_hud()
			if code=="8":
				seek(41,6)
				seek(51,20)
			else:
				if Vector2i(weather.spawn[0],weather.spawn[1])!=Vector2i(29,46):report("wetland start "+str(weather.spawn))
				seek(29,46)
				await field_view(era+"-south-"+str(month))
				seek(12,17,true)
				await field_view(era+"-north-"+str(month))
				seek(31,16,true)
				seek(27,41)
			weather_checks+=1
	load_walk("icirrus",Vector2i(50,32))
	arrival(Vector2i.UP,"8",18,31,false)
	read_at(16,30,"left")
	read_at(25,18,"right")
	read_at(39,9,"up")
	take_loot(32,6)
	take_loot(14,8)
	seek(41,6)
	leave(Vector2i.UP,zone(346),29,48)
	read_at(28,48,"up")
	read_at(19,37,"down")
	read_at(20,27,"right")
	take_loot(31,16)
	take_loot(45,41)
	resume()
	seek(29,48)
	leave(Vector2i.DOWN,"8",41,6)
	if not late:
		seek(48,20)
		stage_event(48,21,"u1_bianca_8")
	seek(51,20)
	leave(Vector2i.RIGHT,zone(347),2,7)
	read_at(10,4,"up")
	await field_view(era+"-south-hall")
	read_at(8,10,"down")
	seek(14,8)
	leave(Vector2i.RIGHT,"tubeline_bridge",7,158)
	await walkway()

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57,127])]
	world=game.world
	await tour("bw")
	if issues.is_empty():await tour("b2")
	Save.clear_test_slot()
	if meetings!=2 or weather_checks!=8 or panels!=28 or transitions!=24 or signs!=24 or restores!=6 or gathered!=8:
		report("incomplete gallery")
	print("UNOVA TUBELINE ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," transitions=",transitions,
		" pickups=",gathered," meetings=",meetings," panels=",panels," signs=",signs," weather=",weather_checks," saves=",restores)
	quit(0 if issues.is_empty() else 1)
