extends "res://tools/test_unova_highlands.gd"
## Walk straight from each route to its landmark. One party member
## learned the move in the previous era, a second learns it here.
var awakened:=0
var inspected:=0
var watchers:=0

func inscription(x:int,y:int,active:bool)->void:
	if not issues.is_empty():return
	var signpost:Dictionary=world._npc_at(Vector2i(x,y))
	if signpost.get("field_prop","")!="sword_scar" or signpost.has("unova_side")!=active:
		report("scar "+str(signpost).left(139));return
	read_at(x,y+1,"up")

func grove()->void:
	load_walk("floccesy",Vector2i(21,3))
	leave(Vector2i.UP,zone(614),15,54)
	inscription(15,13,false)
	if not issues.is_empty():return
	game._flags().u2_badge_3=true
	world.refresh_story_actors(game._flags())
	if not present(15,13,"b2_keldeo"):return
	seek(15,14)
	await preload("walk_photo.gd").save(self,"stone")
	for slot in [1,2]:
		var mon:Dictionary=game.save_data.party[slot]
		world.facing="up"
		game._on_action()
		press("%s  Lv.%d"%[mon.name,mon.level],"让哪只凯路迪欧")
		game._close_all_dialogs()
		if mon.get("form","")!="KELDEO_RESOLUTE" or mon.moves.count(548)!=1:
			report("missing form for slot "+str(slot)+" "+str(mon.moves)+" "+str(mon.get("form","")));return
		awakened+=1
	resume()
	for i in [1,2]:
		if game.save_data.party[i].get("form","")!="KELDEO_RESOLUTE":report("lost form")
	seek(7,15,true)
	await preload("walk_photo.gd").save(self,"water")
	seek(14,19,true)
	seek(25,21,true)
	seek(15,54,true)
	leave(Vector2i.DOWN,"floccesy",21,3)

func stones(awake:bool)->void:
	for loc in [[6,16,480],[18,5,481],[30,16,482]]:
		if not issues.is_empty():return
		var row:Dictionary=world._npc_at(Vector2i(loc[0],loc[1]))
		var tip:String=row.get("destination","")
		if int(row.get("lake_stone",0))!=loc[2] or row.get("field_prop")!=("lake_glass_"+str(loc[2]) if awake else "lake_glass_dull") or str(row.get("lines",[])).contains(tip)!=awake:
			report("water reflection "+str(loc)+" "+str(row).left(170));return
		read_at(loc[0],loc[1]+1,"up")
		inspected+=1

func lakes()->void:
	if not issues.is_empty():return
	load_walk("20",Vector2i(9,54))
	leave(Vector2i.UP,zone(517),18,29)
	if not world._npc_at(Vector2i(15,18)).is_empty():report("researcher arrived early");return
	stones(false)
	seek(10,16)
	if world.step(Vector2i.UP):report("walked on water");return
	seek(10,15,true)
	resume()
	seek(15,19,true)
	game._flags().u2_champion=true
	world.refresh_story_actors(game._flags())
	if not present(15,18,"b2_lakes"):return
	act("up")
	if not game._flags().get("us_b2_lakes",false):report("failed to release");return
	stones(true)
	resume()
	for mid in ["nacrene",zone(342),"23"]:
		var m:Dictionary=db.load_map("unova","unova_"+mid)
		var rows:Array=load("res://core/frlg_actors.gd").roster(m,game._flags())
		var expected:="b2_enc_"+str(480+watchers)
		if not rows.any(func(n):return n.get("unova_side","")==expected):
			report("missing "+expected+" on "+mid);return
		watchers+=1
	seek(18,29)
	leave(Vector2i.DOWN,"20",9,54)

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	var team=load("res://core/party.gd")
	game.save_data.party=[team.make(130,55,[33,57,127]),team.make(647,40,[33,548]),team.make(647,41,[33])]
	world=game.world
	era="bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_surf":true,"u1_hm_3":true,"u1_badge_3":false},true)
	load_walk(zone(346),Vector2i(29,48))
	inscription(25,36,false)
	game._flags().u1_badge_3=true
	world.refresh_story_actors(game._flags())
	inscription(25,36,true)
	era="b2"
	db.set_unova_era(era)
	game._flags().merge({"u1_ghetsis":true,"u2_started":true,"u2_maps":true,"u2_catch":true,
		"u2_alder_visit":true,"u2_surf":true,"u2_hm_3":true},true)
	await grove()
	lakes()
	Save.clear_test_slot()
	if transitions!=4 or inspected!=6 or awakened!=2 or watchers!=3:report("short walk")
	print("UNOVA HOLLOWS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," transfers=",transitions,
		" crystals=",inspected," sites=",watchers," forms=",awakened," saves=",restores," readings=",signs)
	quit(0 if issues.is_empty() else 1)
