extends "res://tools/test_unova_districts.gd"
## Try the same path in every month. Use the real directional jump,
## check field pickups, and round-trip the cottage door from both eras.
const Calendar=preload("res://core/unova_seasons.gd")
var months:=0
var slopes:=0
var found:=0
var melt:=0
var resumes:=0

func mark(x:int,y:int,width:int,height:int,grid:PackedByteArray)->void:
	for j in range(y,y+height):
		for i in range(x,x+width):
			var n:int=j*world.tile_size.x+i
			grid[n>>3]|=1<<(n&7)

func drift(x:int,y:int)->void:
	if not issues.is_empty():return
	var grid:=road()
	for r in world.map_data.unova_drifts.steps:
		mark(r[0],r[1],r[2]-r[0]+1,r[3]-r[1]+1,grid)
	mark(33,57,3,6,grid)
	mark(35,58,4,2,grid)
	go(Vector2i(x,y),grid)

func collect(x:int,y:int,key:String)->void:
	if not issues.is_empty():return
	var pickup:Dictionary=world.object_at(Vector2i(x,y))
	if pickup.get("unova_item","")!=key:
		report("missing "+key)
		return
	world.facing="up" if x==35 else "left"
	game._on_action()
	game._close_all_dialogs()
	if not game._flags().get(pickup.flag,false) or not world.object_at(Vector2i(x,y)).is_empty():
		report("did not collect "+key)
	else:found+=1

func north(y:int,jumping:bool)->void:
	if not issues.is_empty():return
	if not world.step(Vector2i.UP) or world.jumping!=jumping:
		report("jump "+str(world.player_pos))
		return
	world.tick_walk(1.)
	if world.player_pos!=Vector2i(45,y) or world.map_data.id!=current:report("ledge landing "+str(world.player_pos))
	if jumping:hops+=1

func tour(period:String)->void:
	era=period
	var late:=era=="b2"
	game._flags().merge({"u1_started":true,"u1_surf":true,"u1_ghetsis":late,"u1_memory":false,
		"u2_started":late,"u2_champion":late},true)
	db.set_unova_era(era)
	world.taken=game._flags()
	current="unova_icirrus"
	var original:Dictionary=db.load_map("unova",current)
	for month in range(1,13):
		if not issues.is_empty():return
		var weather:=Calendar.apply(original,month)
		var winter:=month in [4,8,12]
		if weather.hoenn_art.has("snow_layers")!=winter:report("wrong snow layer "+str(month))
		world.load_map(weather)
		world.refresh_story_actors(game._flags())
		world.warp_to(Vector2i(24,37))
		world.finish_walk()
		world.running=true
		months+=1
		if month in [1,4]:await field_view(era+"-spring-"+str(month))
		if late and month==1:
			seek(35,9)
			collect(35,8,"TM36")
		if winter and month==4:
			seek(15,30)
			drift(9,30)
			collect(8,30,"MAX_ELIXIR" if late else "RARE_CANDY")
			drift(15,30)
		seek(37,55)
		if not seek(38,56):return
		if not winter:
			if world.can_step(Vector2i.DOWN):report("crossed dry cliff")
			for at in [[37,57],[8,29],[39,63],[35,58]]:
				world.arrive({"at":at,"unova_native":true})
				if world.is_blocked(world.player_pos) or world.player_pos!=Vector2i(15,30) and world.player_pos!=Vector2i(37,55):
					report("stuck after thaw "+str(at))
				melt+=1
			continue
		drift(39,58)
		seek(50,58)
		if month==4:await field_view(era+"-slope")
		leave(Vector2i.UP,era+"_zone_118",5,8)
		leave(Vector2i.DOWN,"icirrus",50,58)
		seek(45,57)
		north(55,true)
		north(54,false)
		north(52,true)
		seek(24,36)
		slopes+=1
		if original.physics.collision[57][38]==0:report("mutated cached collision")
		if original.hoenn_art.has("snow_layers"):report("mutated cached layers")
	if not issues.is_empty():return
	world.load_map(Calendar.apply(original,12))
	world.refresh_story_actors(game._flags())
	world.warp_to(Vector2i(37,55))
	world.finish_walk()
	drift(38,57)
	if not game._manual_save():report("save failed")
	db.regions.unova.maps[current]=Calendar.apply(original,1)
	game._restore_from_save()
	db.regions.unova.maps[current]=original
	if world.map_data.id!=current or world.player_pos!=Vector2i(37,55) or world.is_blocked(world.player_pos):
		report("thaw on disk "+str(world.player_pos))
	else:resumes+=1
	seek(24,36)

func run()->void:
	db=root.get_node("Data")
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
	if months!=24 or slopes!=6 or hops!=12 or found!=3 or transitions!=12 or melt!=72 or resumes!=2:report("incomplete circuit")
	print("UNOVA SNOW ", "PASS" if issues.is_empty() else "FAIL", " steps=",steps,
		" months=",months," winter=",slopes," jumps=",hops," pickups=",found," thaw=",melt," save=",resumes)
	quit(0 if issues.is_empty() else 1)
