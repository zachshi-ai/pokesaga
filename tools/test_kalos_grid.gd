extends "res://tools/test_kalos_tides.gd"
## Check each visit to the card rock. The two combat stages are exercised
## in test_kalos_journey; here we can also test travel before the events.
var stations:=0
var observed:=0

func meters(count:int)->void:
	var lamps:Array=world.map_data.hoenn_art.get("work_lights",[])
	var seen:={}
	for row in lamps:seen[vec(row)]=true
	check(lamps.size()==count and seen.size()==count,"work lights "+world.map_data.id+" "+str(lamps.size()))

func access_reader(phase:String,mode:int)->void:
	if not seek(49,73):return
	world.facing="up"
	world._sync_player()
	for i in 2:await process_frame
	if not check(world.terrain_phase==phase,"wrong door colour "+world.terrain_phase):return
	var plan:Dictionary=world.map_data.hoenn_art
	if not check(plan.work_lights.size()==8,"missing rotor indicators"):return
	var found:=0
	for sprite in world.find_children("*","Sprite2D",true,false):
		if not sprite.texture or not sprite.texture.resource_path in plan.plant_gate:continue
		if not check(sprite.texture.resource_path==plan.plant_gate[mode] and
				sprite.position+Vector2(56,111)==Vector2(49*16+8,71*16),"unregistered scanner"):return
		found+=1
	if not check(found==1 and plan.street_props.any(func(row):return row[0]==plan.plant_gate[0]),"stale door"):return
	await shot("service_"+phase)
	observed+=1

func rock_here(role:String)->bool:
	return check(world.npcs.any(func(n):return n.get("role")==role and vec(n.at)==Vector2i(65,71)),role)

func distribution()->void:
	place("zone_189",7,18)
	way(7,18,D,"13",120,20)
	if not seek(120,24):return
	await shot("entrance")
	if not seek(121,24):return
	action("right")
	if not check(game._flags().get("k_mountain",false),"pair at gate"):return
	collect("k_pick_route13_12",137,29,"up")
	collect("k_pick_route13_7",137,37,"down")
	if not seek(124,46):return
	await shot("crossing")
	collect("k_pick_route13_9",94,48,"up")
	collect("k_pick_route13_11",79,39,"up")
	if not seek(84,57):return
	action("down")
	if not seek(70,63):return
	await shot("rotor")
	if not seek(65,72):return
	if not rock_here("pass_stone"):return
	action("up")
	check(not game._flags().get("k_power_pass",false),"card too early")
	await access_reader("locked",0)
	closed_gate(49,71,U)
	closed_gate(96,114,D)
	if not seek(56,72):return
	await shot("sentry")
	update_story("k_pass_grunt")
	var count:=steps
	if not seek(65,72):return
	if not check(steps==count+9,"stone offset"):return
	if not rock_here("k_power_pass"):return
	await shot("rock")
	action("up")
	if not check(game._flags().get("k_power_pass",false),"card not usable"):return
	reload_walk()
	if not rock_here("pass_stone"):return
	await access_reader("access",1)
	await shot("plant")
	way(49,71,U,"power_plant_gate",5,39)
	meters(4)
	way(6,27,U,"power_plant",10,24)
	meters(6)
	if not seek(11,12):return
	await shot("interlock")
	way(19,13,R,"zone_338",4,10)
	way(4,10,L,"power_plant",19,13)
	way(5,5,U,"zone_337",34,42)
	meters(8)
	if not seek(34,34):return
	await shot("dark")
	way(34,42,D,"power_plant",5,5)
	update_story("k_plant")
	reload_walk()
	way(5,5,U,"zone_337",34,42)
	meters(8)
	if not seek(34,34):return
	await shot("live")
	way(34,42,D,"power_plant",5,5)
	way(10,24,D,"power_plant_gate",6,27)
	way(5,39,D,"13",49,71)
	await access_reader("online",2)
	collect("k_pick_route13_1",74,97,"up")
	collect("k_pick_route13_5",77,96,"up")
	collect("k_pick_route13_14",71,99,"up")
	collect("k_pick_route13_13",137,77,"up")
	collect("k_pick_route13_8",141,81,"up")
	if not seek(97,108):return
	await shot("giant")
	action("right")
	check(game._flags().get("k_giant",false),"south gate")
	way(96,114,D,"zone_72",7,5)
	way(7,5,U,"13",96,114)
	stations+=1

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/kalos_field.gd")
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
	game._flags().merge({"k_starter":656,"k_dressed":true,"k_rules":true,"k_surf":true,
		"k_skates":true,"k_badge_1":true,"k_badge_3":true,"k_badge_4":true},true)
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,15,249])]
	await distribution()
	check(stations==1 and observed==3 and closed==2 and collected==9,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS GRID ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" scanner=",observed," saves=",saves," denied=",closed," items=",collected)
	quit(0 if issues.is_empty() else 1)
