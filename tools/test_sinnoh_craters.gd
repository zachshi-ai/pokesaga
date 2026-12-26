extends "res://tools/test_sinnoh_towns.gd"
## Start on 215 and leave via 214. The marked streets are sufficient for
## the doors. Side trails lead to the meteorites and the climbable terrace.
var changed:=0
var height_checks:=0
var meteor_checks:=0

func frontages()->void:
	load_start("route_215_gate_to_veilstone_city",10,7)
	crossing(R,"veilstone",6,22)
	leave(6,23,L,"route_215_gate_to_veilstone_city",10,7)
	crossing(R,"veilstone",6,22)
	building(29,15,"veilstone_city_galactic_warehouse",8,11)
	if not approach(20,8):return
	take(20,8,R,"STAR_PIECE")
	if not approach(17,16):return
	take(17,16,L,"CALCIUM",true)
	if not approach(20,23):return
	building(39,27,"veilstone_city_northwest_house",4,8)
	building(45,27,"veilstone_city_northeast_house",4,8)
	building(29,28,"veilstone_store_1f",10,12)
	if not approach(26,24):return
	take(26,24,U,"PP_UP",true)
	if not approach(30,29):return
	building(45,36,"veilstone_city_pokecenter_1f",8,12)
	building(42,14,"galactic_hq_1f",8,22)
	building(45,14,"galactic_hq_1f",29,22)
	building(48,14,"galactic_hq_1f",42,22)
	if not approach(38,9):return
	take(38,9,U,"RARE_CANDY")
	if not approach(51,26):return
	if not approach(53,25):return
	notice(53,25,"up")
	if not approach(51,29):return
	building(34,47,"game_corner",5,11)
	building(44,48,"veilstone_city_prize_exchange",4,8)
	notice(36,49,"down")
	building(24,48,"veilstone_city_southeast_house",4,8)
	building(18,48,"veilstone_city_southwest_house",4,8)
	building(12,36,"veilstone_city_gym",12,30)
	if not seek(19,41):return
	rock(U,19,38)
	if not approach(18,38):return
	take(18,38,U,"FULL_INCENSE")
	if not approach(19,38):return
	rock(D,19,41)
	for x in [46,47]:
		leave(x,62,D,"route_214_gate_to_veilstone_city",5,2)
		crossing(U,"veilstone",46,62)

func check_flights()->void:
	for f in [[28,16,18],[50,20,25],[23,39,40],[38,39,40],[11,50,51],[18,54,55],[33,50,51],[43,50,51]]:
		for i in 3:
			var x:int=f[0]+i
			if not approach(x,f[1]):return
			for y in range(f[1]+1,f[2]+1):
				if not press_step(D):report("stair blocked at "+str(world.player_pos));return
				world.tick_walk(1.)
				if world.player_pos!=Vector2i(x,y):report("moved off step")
				steps+=1
			height_checks+=1

func probe(x:int,y:int,d:String)->bool:
	if not approach(x,y):return false
	if not use_at(x,y,d):return false
	if not feature.begins_with("VeilstoneCity_DeoxysMeteorite"):
		report("meteorite missing at "+str(world.player_pos)+" "+feature)
		return false
	meteor_checks+=1
	return true

func forms()->void:
	var Team=load("res://core/party.gd")
	var Seen=load("res://core/dex_variants.gd")
	if not probe(57,41,"up"):return
	expect_message()
	var records:Dictionary=game.save_data.dex_variants
	if not records.keys().filter(func(k):return str(k).begins_with("386|")).is_empty():report("registered without showing");return
	var team:Array=game.save_data.party
	for i in range(2,10):team[i]=Team.make(25,12,[84])
	team[10]=Team.make(386,54,[94])
	team[11]=Team.make(386,63,[94,15])
	var selected:Dictionary=team[11]
	selected.name="旅星"
	selected.hp=19
	selected.pp[0]=2
	selected.held="心之鳞片"
	Team.set_shiny_kind(selected,"square")
	Seen.record(game.save_data,selected,true)
	Seen.record(game.save_data,team[10],true)
	if not probe(57,41,"up") or not push("返回"):return
	if selected.form!="" or Seen.status(records,386,"DEOXYS_SPEED","square")!=0:report("cancel changed form")
	for row in [[57,41,"up","DEOXYS_SPEED","spe"],[59,53,"left","DEOXYS_DEFENSE","def"],
			[60,53,"up","DEOXYS_ATTACK","atk"],[59,47,"up","","spa"]]:
		var key:String=row[3]
		if key!="" and Seen.status(records,386,key,"square")!=0:report("form recorded in advance")
		if not probe(row[0],row[1],row[2]) or not push("12　旅星"):return
		expect_message()
		var stored:Dictionary=Save.load_game()
		var copy:Dictionary=stored.party[11]
		var ref:Dictionary=Team.make(386,63,[94,15],key)
		if int(copy.species_id)!=386 or copy.form!=key or copy.name!="旅星" or copy.stats[row[4]]!=ref.stats[row[4]] or copy.get("sprite","")!=db.sprite_path(386,key):report("wrong variant "+key);return
		if copy.hp!=19 or copy.held!="心之鳞片" or copy.pp[0]!=2 or copy.moves.size()!=2 or Team.shiny_kind(copy)!="square" or stored.party[10].form!="":report("team modified at "+key)
		if Seen.status(stored.dex_variants,386,key,"square")!=2 or Seen.status(stored.dex_variants,386,key,"star")!=0:report("wrong shine "+key)
		if key!="" and Seen.status(stored.dex_variants,386,key)!=0:report("unseen non-shiny form")
		changed+=1
	if not probe(59,47,"up"):return
	expect_message()
	if not approach(60,53):return
	take(60,53,D,"STAR_PIECE",true)
	if not approach(46,59):return
	leave(46,62,D,"route_214_gate_to_veilstone_city",5,2)
	leave(5,12,D,"214",14,5)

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
	game._flags().merge({"s_rival_209":true,"s_solaceon":true,"s_dex_lost":true,"s_dex_recovered":true,
		"s_veil_wake":true,"s_storage":true,"s_warehouse_open":true,"s_badge_4":true,"s_badge_7":true,"s_hm_8":true},true)
	frontages()
	check_flights()
	forms()
	if issues.is_empty() and (height_checks!=24 or changed!=4 or buildings!=13 or finds!=6):report("incomplete")
	print("CRATERS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," transfers=",transitions,
		" buildings=",buildings," signs=",posted," stairs=",height_checks," climbs=",climbs," finds=",finds," meteors=",meteor_checks," forms=",changed," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
