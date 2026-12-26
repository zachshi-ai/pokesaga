extends "res://tools/test_sinnoh_seams.gd"
## Move through the same real touch input as the running player. Restore
## old swimmer coordinates, test side access, and challenge on the sand.
var resumed_nearby:=0
var swimmer_count:=0
var talk_count:=0
var wet_tests:=0
var piers:=0

func coast_start(key:String,x:int,y:int)->void:
	current="unova_"+key
	world.taken=game._flags()
	world.load_map(db.load_map("unova",current))
	world.refresh_story_actors(game._flags())
	world.surfing=world.is_water(Vector2i(x,y))
	world.warp_to(Vector2i(x,y))
	world.finish_walk()
	game._close_all_dialogs()

func previously_occupied(key:String)->void:
	if not issues.is_empty():return
	coast_start(key,0,0)
	var actors:Array=world.npcs.filter(func(n):return n.has("unova_trainer"))
	for row in actors:
		if not issues.is_empty():return
		var at:=vec(row.at)
		var wet:bool=world.is_water(at)
		if wet!=bool(row.get("in_water_pose",false)):report("wrong stance "+str(row.at))
		if wet:swimmer_count+=1
		var frame:Dictionary=game.save_data.duplicate(true)
		frame.region="unova"
		frame.map=current
		frame.pos=row.at
		frame.surfing=wet
		frame.diving=false
		frame.erase("street_plan_revision")
		if not Save.save(frame):report("fixture write")
		game._restore_from_save()
		game._close_all_dialogs()
		var old:Vector2i=world.player_pos
		var toward:=at-old
		if world.map_data.id!=current or toward.length_squared()!=1 or world.surfing!=wet or world.is_water(old)!=wet:
			report("old save "+str(at)+" -> "+str(old))
			return
		if world.is_blocked(old) or not world.warp_at(old).is_empty() or world.can_step(toward):
			report("overlap or current "+str(at));return
		resumed_nearby+=1
		world.facing=DIR[toward]
		game._on_action()
		if game._dialogs.is_empty():report("unreachable trainer "+str(at))
		else:talk_count+=1
		game._close_all_dialogs()
		# A second restore is idempotent, including on the island.
		stay()
		if world.surfing!=wet:report("save changed Surf")

func stopped(x:int,y:int,why:String)->void:
	if not issues.is_empty():return
	coast_start("humilau",x,y)
	if not world.step(L) or world.boundary_stride!=Vector2.ZERO:report("early stride "+why);return
	world.tick_walk(1.)
	if world.player_pos!=Vector2i(x,y) or world.map_data.id!=current or game._dialogs.is_empty():report("skipped "+why)
	else:locked_routes+=1
	game._close_all_dialogs()

func west_jetty()->void:
	if not issues.is_empty():return
	game._flags().merge({"u2_started":true,"u2_shadow":true,"u2_badge_8":false,"u2_hm_3":true},true)
	stopped(0,13,"pier badge")
	stopped(0,7,"north badge")
	stopped(0,21,"south badge")
	game._flags().u2_badge_8=true
	game._flags().u2_hm_3=false
	stopped(0,8,"north Surf")
	stopped(0,17,"south Surf")
	game._flags().u2_hm_3=true
	for y in range(5,25):
		if not issues.is_empty():return
		var sea:=y<12 or y>14
		coast_start("humilau",0,y)
		if world.surfing!=sea:report("incorrect takeoff "+str(y))
		touch_join(L,"22",63,y,y%2==0)
		if world.surfing!=sea:report("changed stance on 22 "+str(y))
		if y in [8,13,18]:stay()
		touch_join(R,"humilau",0,y,y%2!=0)
		if world.surfing!=sea:report("changed stance in town "+str(y))
		if sea:wet_tests+=1
		else:piers+=1

func cruise(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u1_hm_3":true,"u1_dex":true,
		"u2_started":late,"u2_champion":late,"u2_hm_3":late,"u2_shadow":late},true)
	for rule in load("res://core/unova_campaign.gd").data().gates["2" if late else "1"].values():
		for flag in rule.get("require",[]):
			if flag is String:game._flags()[flag]=true
	previously_occupied("17")
	previously_occupied(era+"_zone_240")
	if late:previously_occupied("icirrus")
	for r in [["nuvema",21,0,U,"1",53,63],["lacunosa",31,17,R,"13",32,17],
			["14",63,0,U,"undella",31,31],["17",31,30,R,era+"_zone_238",0,30],
			["17",38,32,U,era+"_zone_238",6,31],["7",21,63,D,"mistralton",53,32],
			["2",51,0,U,"striaton",51,31],["1",54,0,U,"accumula",22,31]]:
		if not issues.is_empty():return
		coast_start(r[0],r[1],r[2])
		touch_join(r[3],r[4],r[5],r[6],false)
		stay()
		touch_join(-r[3],r[0],r[1],r[2],true)

func run()->void:
	db=root.get_node("Data")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	world=game.world
	game.save_data.party=[load("res://core/party.gd").make(130,70,[33,57,70,127])]
	coast_start("bw_home_2f",5,6)
	cruise(false)
	if issues.is_empty():cruise(true)
	west_jetty()
	Save.clear_test_slot()
	if fingersteps!=72 or locked_routes!=5 or wet_tests!=17 or piers!=3 or swimmer_count!=19 or resumed_nearby!=24 or talk_count!=24 or restarts!=43 or frames!=504 or callbacks!=288:report("incomplete")
	print("UNOVA TOUCH SEAMS ", "PASS" if issues.is_empty() else "FAIL"," transfers=",fingersteps," frames=",frames,
		" actions=",callbacks," blocks=",locked_routes," saves=",restarts," landings=",resumed_nearby," speakers=",talk_count,
		" swimmers=",swimmer_count," water=",wet_tests," pier=",piers)
	quit(0 if issues.is_empty() else 1)
