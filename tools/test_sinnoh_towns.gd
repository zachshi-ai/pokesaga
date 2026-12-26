extends "res://tools/test_sinnoh_theatre.gd"
## Visit working front doors starting on the adjacent street. A service,
## person or notice has to answer via the same A action as in the game.
var posted:=0
var rests:=0
var spoken:=0
var belts:=0
var frames:=0
var buildings:=0
var lanes:=0

func check_person(x:int,y:int,dir:String,key:String)->void:
	if not use_at(x,y,dir):return
	if not speaker.ends_with(key):
		report("expected "+key+" got "+speaker)
		return
	expect_message()
	spoken+=1

func notice(x:int,y:int,dir:String)->void:
	if not use_at(x,y,dir):return
	if not world.object_at(world.player_pos+world._dir_vec()).get("street_notice",false):report("no posted sign "+str(world.player_pos));return
	expect_message()
	posted+=1

func building(x:int,y:int,name:String,a:int,b:int)->void:
	var back:=current.trim_prefix("sinnoh_")
	leave(x,y,U,name,a,b)
	leave(a,b,D,back,x,y)
	if issues.is_empty():buildings+=1

func belt(x:int,y:int)->void:
	if not seek(x,y):return
	var field=null
	for n in world.get_children():
		if n.get_script()==preload("res://core/emerald_field.gd") and not n.is_queued_for_deletion():field=n
	if field==null:report("no field");return
	field._process(0)
	if field.animated.size()!=1:report("missing conveyor");return
	var prop:Sprite2D=field.animated.keys()[0]
	var clips:={}
	for i in 6:
		field._process(0.125)
		clips[prop.texture.resource_path]=true
		if prop.position!=Vector2(42*16,34*16) or not prop.visible:report("misaligned coal belt");return
		if not field.shielding.has(prop) or prop.material==null:report("cannot see through belt");return
		frames+=1
	if clips.size()!=6:report("conveyor frozen");return
	belts+=1

func mine()->void:
	load_start("gate",27,22)
	crossing(R,"oreburgh",2,13)
	building(15,11,"oreburgh_city_northwest_house_1f",11,12)
	building(22,11,"oreburgh_city_north_house_1f",11,12)
	building(29,11,"oreburgh_city_mart",3,11)
	building(17,21,"oreburgh_city_west_house",4,8)
	building(26,21,"oreburgh_city_gym",5,24)
	building(37,17,"oreburgh_city_middle_house",4,8)
	building(47,21,"oreburgh_city_pokecenter_1f",8,12)
	building(49,11,"mining_museum",5,13)
	building(56,29,"oreburgh_city_east_house_1f",11,12)
	for x in [41,42,43,44,45,46]:
		leave(x,0,U,"207",x-32,31)
		leave(x-32,31,D,"oreburgh",x,0)
		if not issues.is_empty():return
		lanes+=1
	notice(44,30,"left")
	belt(46,42)
	building(51,37,"oreburgh_city_south_house",4,8)
	check_person(51,41,"left","Worker4")
	belt(51,49)
	if not seek(38,39):return
	check_person(38,39,"left","Worker3")
	take(38,38,R,"DIRE_HIT")
	take(38,38,U,"HEART_SCALE",true)
	take(35,38,U,"YELLOW_SHARD")
	take(35,37,U,"PEARL",true)
	check_person(56,56,"down","Worker2")
	for x in [44,45,46,47,48]:
		var to_x:=clampi(x-34,11,13)
		leave(x,59,D,"mine",to_x,1)
		leave(to_x,1,U,"oreburgh",to_x+34,59)
		if not issues.is_empty():return
		lanes+=1
	leave(2,13,L,"gate",27,22)

func jubilee()->void:
	if not issues.is_empty():return
	load_start("202",13,0)
	crossing(U,"jubilife",45,63)
	take(40,60,U,"STARDUST",true)
	for x in range(42,50):
		leave(x,63,D,"202",x-32,0)
		leave(x-32,0,U,"jubilife",x,63)
		if not issues.is_empty():return
		lanes+=1
	notice(44,53,"left")
	building(39,53,"jubilife_city_south_house_1f",11,12)
	building(40,40,"trainers_school",7,11)
	building(21,42,"global_terminal_1f",13,18)
	building(12,53,"jubilife_city_southwest_house_1f",11,12)
	for x in [23,24]:
		var face: String="left" if x==23 else "right"
		for y in [55,56]:
			game.save_data.party[0].hp=1
			if not use_at(x,y,face):return
			if world.can_step(world._dir_vec()):report("bench without a base");return
			if not push("继续赶路"):return
			game._close_all_dialogs()
			if game.save_data.party[0].hp!=1:report("seating cancel");return
			game._on_action()
			if not push("和伙伴休息"):return
			expect_message()
			if game.save_data.party[0].hp<=1 or world.player_pos!=Vector2i(x,y):report("seating");return
			rests+=1
	building(52,41,"jubilife_city_pokecenter_1f",8,12)
	building(51,31,"jubilife_city_mart",3,11)
	notice(44,28,"left")
	take(14,29,D,"POTION")
	for y in [22,23]:
		leave(0,y,L,"route_218_gate_to_jubilife_city",10,7)
		leave(10,7,R,"jubilife",0,22)
		if not issues.is_empty():return
		lanes+=1
	building(13,16,"poketch_co_1f",3,12)
	building(17,16,"poketch_co_1f",16,12)
	building(36,16,"jubilife_tv_1f",9,18)
	notice(43,17,"up")
	building(52,20,"jubilife_city_condominiums_1f",11,12)
	for y in range(21,25):
		leave(63,y,R,"203",0,y)
		leave(0,y,L,"jubilife",63,y)
		if not issues.is_empty():return
		lanes+=1
	for x in [44,45,46,47,54,55]:
		leave(x,0,U,"204",x-32,31)
		leave(x-32,31,D,"jubilife",x,0)
		if not issues.is_empty():return
		lanes+=1
	leave(45,63,D,"202",13,0)

func ruins()->void:
	if not issues.is_empty():return
	var flags:Dictionary=game._flags()
	flags.s_ducks=true
	load_start("route_210_north",0,18)
	crossing(L,"celestic",31,18)
	present(15,10,"GRUNT_M")
	flags.s_celestic_grunt=true
	world.refresh_story_actors(flags)
	present(15,10,"")
	present(15,11,"ELDER")
	flags.s_old_charm=true
	flags.s_surf=true
	world.refresh_story_actors(flags)
	present(15,11,"")
	building(25,4,"celestic_town_northeast_house",4,8)
	building(15,4,"celestic_town_north_house",5,8)
	building(2,4,"celestic_town_northwest_house",4,8)
	building(6,27,"celestic_town_southwest_house",4,8)
	if not seek(15,23):return
	for i in [14,15,16]:notice(i,18,"up")
	take(22,21,L,"DRAGON_FANG")
	take(8,11,R,"KINGS_ROCK",true)
	for x in [11,12,13,17,18,19]:
		if not use_at(x,10):return
		if not feature.ends_with("Dialga" if x<15 else "Palkia"):report("missed stone carving "+feature);return
		expect_message()
	building(15,9,"celestic_town_cave",10,20)
	building(24,27,"celestic_town_pokecenter_1f",8,12)
	for x in [0,31]:
		for i in range(5):
			var y:int=i+(14 if x==0 else 16)
			var d:Vector2i=L if x==0 else R
			leave(x,y,d,"route_211_east" if x==0 else "route_210_north",31-x,y)
			leave(31-x,y,-d,"celestic",x,y)
			if not issues.is_empty():return
			lanes+=1
	leave(19,1,U,"pass_hisui_jubilife",17,21)
	crossing(D,"celestic",19,1)

func mountain()->void:
	if not issues.is_empty():return
	game._flags().s_stark_finished=true
	load_start("226",0,3)
	crossing(L,"survival",31,3)
	take(10,4,L,"RED_SHARD")
	building(16,6,"survival_area_north_house",4,8)
	leave(31,4,R,"226",0,4)
	load_start("226",0,18)
	crossing(L,"survival",31,18)
	take(23,15,L,"RARE_CANDY")
	building(23,19,"survival_area_mart",3,11)
	building(19,19,"survival_area_pokecenter_1f",8,12)
	building(12,19,"battleground",7,11)
	notice(16,21,"down")
	for x in range(6,16):
		if x==12:
			check_person(12,20,"down","BattleGirl")
			if world.can_step(D):report("walked through local resident")
			continue
		if not seek(x,21):return
		jump(D,x,23)
		var leap:int=6+x%2
		if not seek(leap,24):return
		jump(D,leap,26)
		if x==6:
			take(9,27,U,"PP_UP",true)
			building(15,29,"survival_area_south_house",4,8)
		if not seek(27,19):return
	leave(0,16,L,"225",31,16)
	crossing(R,"survival",0,16)

# The ledge approaches, buried items and postern entrances also use grass.
# Keep the route on marked ground for all ordinary building visits.
func approach(x:int,y:int)->bool:
	if not issues.is_empty():return false
	var grid:=road()
	grid.fill(255)
	return go(Vector2i(x,y),grid)

func garden()->void:
	if not issues.is_empty():return
	load_start("route_204_north",11,0)
	crossing(U,"floaroma",11,63)
	for x in [8,10,11,12]:
		leave(x,63,D,"route_204_north",x,0)
		leave(x,0,U,"floaroma",x,63)
		if not issues.is_empty():return
		lanes+=1
	building(16,59,"floaroma_town_pokecenter_1f",8,12)
	building(24,59,"floaroma_town_southeast_house",4,8)
	building(24,50,"floaroma_town_mart",3,11)
	building(11,47,"floaroma_town_middle_house",4,8)
	building(20,43,"flower_shop",8,11)
	check_person(17,44,"up","SignboardFlowerShop")
	check_person(10,52,"up","Beauty")
	for x in [2,3]:
		present(x,33,"GRUNT_M_"+("WEST" if x==2 else "EAST"))
		if not seek(x,34):return
		if world.can_step(U):report("walked past the two guards")
	for y in range(51,55):
		leave(31,y,R,"205",0,y+32)
		leave(0,y+32,L,"floaroma",31,y)
		if not issues.is_empty():return
		lanes+=1
	game._flags().s_wind_guard=true
	world.refresh_story_actors(game._flags())
	for x in [2,3]:
		present(x,33,"")
		leave(x,33,U,"floaroma_meadow",x+10,54)
		leave(x+10,54,D,"floaroma",x,34)
		if not issues.is_empty():return
		lanes+=1
	game._flags().s_works_key=true
	game._flags().s_mars_wind=true
	load_start("fuego_ironworks_outside",20,31)
	crossing(D,"floaroma",20,0)
	for x in range(18,24):
		leave(x,0,U,"fuego_ironworks_outside",x,31)
		leave(x,31,D,"floaroma",x,0)
		if not issues.is_empty():return
		lanes+=1
	for x in [20,21]:
		leave(x,4,D,"floaroma_meadow",x+30,9)
		leave(x+30,9,U,"floaroma",x,4)
		if not issues.is_empty():return
		lanes+=1

func slope(x:int,y:int)->void:
	if approach(x,y-1):jump(D,x,y+1)

func ranch()->void:
	if not issues.is_empty():return
	game._flags().s_badge_3=true
	load_start("209",47,0)
	if not press_step(U):report("approach to locked town missing");return
	world.finish_walk()
	if world.map_data.id!="sinnoh_209":report("skipped the rival event")
	game._close_all_dialogs()
	game._flags().s_rival_209=true
	crossing(U,"solaceon",15,31)
	if not seek(15,29):return
	game._after_step()
	check_scene("s_solaceon")
	for x in range(13,20):
		if not approach(x,31):return
		crossing(D,"209",x+32,0)
		leave(x+32,0,U,"solaceon",x,31)
		if not approach(x,0):return
		crossing(U,"210",x,95)
		leave(x,95,D,"solaceon",x,0)
		if not issues.is_empty():return
		lanes+=2
	building(9,6,"pokemon_day_care",9,11)
	check_person(12,8,"left","DayCareCommon_Man")
	for visit in [[8,10,"down","蹦了两下"],[9,17,"up","尾尖"],[7,19,"left","手心"]]:
		if not use_at(visit[0],visit[1],visit[2]):return
		if world.can_step(world._dir_vec()) or not str(game._last_dialog_lines()).contains(visit[3]):
			report("pasture rail "+str(visit)+" at "+str(world.player_pos))
			return
		expect_message()
		spoken+=1
	building(21,7,"solaceon_town_north_house",4,8)
	building(22,17,"solaceon_town_pokecenter_1f",8,12)
	building(27,17,"solaceon_town_pokemon_news_press",4,8)
	building(27,26,"solaceon_town_mart",3,11)
	if not approach(49,0):return
	take(49,0,R,"BIG_MUSHROOM",true)
	# Use the two western chutes, then the central and eastern chutes.
	# Every circuit starts and finishes at the same junction by the day care.
	for i in 4:
		var t:int=i%2
		slope(30+t,3)
		slope(30+t,6)
		if i==0:building(35,9,"solaceon_town_northeast_house",4,8)
		slope(34+i,11)
		slope(32+t,14)
		slope(32+t,19)
		if not approach(15,7):return
	for i in 4:
		var t:int=i%2
		slope(40+i,3)
		slope(42+t,6)
		slope(40+t,11)
		if i==0:building(37,17,"solaceon_town_east_house",4,8)
		slope(38+t,19)
		if not approach(15,7):return
	for i in 6:
		var t:int=i%2
		slope(46+t,3)
		slope(46+t,6)
		if i<3:
			slope(42+i,19)
			if i==0:take(41,22,L,"PP_UP")
			slope(40+t,25)
		else:
			slope(47+t,19)
			if i==3:building(51,15,"ruins",5,11)
			slope(42+i,23)
		if not approach(15,7):return
	# The upper balcony is reachable only via the tunnel, not the lower ruins.
	for i in 26:game.save_data.dex_variants["201|UNOWN_%s|none|"%char(65+i)]=1
	load_start("solaceon_ruins_maniac_tunnel_room",5,11)
	crossing(D,"solaceon",53,12)
	take(51,13,L,"RARE_CANDY")
	leave(53,12,U,"solaceon_ruins_maniac_tunnel_room",5,11)

func winter()->void:
	if not issues.is_empty():return
	var f:Dictionary=game._flags()
	f.merge({"s_verity_mars":true,"s_acuity_ledge":true},true)
	f.erase("s_champion")
	f.erase("s_national_dex")
	load_start("acuity_lakefront",63,46)
	crossing(R,"snowpoint",0,46)
	check_person(4,54,"down","SailorSSSpiral")
	take(19,53,R,"ULTRA_BALL")
	notice(15,37,"right")
	building(1,41,"snowpoint_city_mart",3,11)
	building(27,42,"snowpoint_city_pokecenter_1f",8,12)
	building(15,31,"snowpoint_city_gym",11,28)
	if not approach(28,28):return
	take(28,28,R,"RARE_CANDY",true)
	if not approach(20,28):return
	for x in [1,27]:
		building(x,17,"snowpoint_city_"+("west" if x==1 else "east")+"_house",4,8)
	present(15,6,"TEMPLE_GUARD")
	check_person(14,6,"right","TempleGuard")
	for state in 3:
		if state&1:f.s_champion=true
		else:f.erase("s_champion")
		if state&2:f.s_national_dex=true
		else:f.erase("s_national_dex")
		for i in [14,15]:
			if not seek(i,5):return
			game._move("up")
			world.tick_walk(1.)
			if world.map_data.id!=current or world.player_pos!=Vector2i(i,5):report("temple guard bypassed");return
			expect_message()
	f.s_champion=true
	f.s_national_dex=true
	check_person(14,6,"right","TempleGuard")
	for x in [15,14]:
		leave(x,5,U,"temple",8,13)
		leave(8,13,D,"snowpoint",14,5)
	leave(0,46,L,"acuity_lakefront",63,46)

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
	game._flags().merge({"s_badge_1":true,"s_rival_203":true,"s_champion":true,"s_national_dex":true,
		"s_fight_area_arrived":true,"s_fight_area_tag":true,"s_forest_exit":true,"s_bike":true},true)
	game._flags().merge({"s_parcel":true,"s_looker":true,"s_tutorial":true,"s_jubilife_grunts":true},true)
	mine()
	jubilee()
	ruins()
	mountain()
	garden()
	ranch()
	winter()
	print("SINNOH TOWNS ","PASS" if issues.is_empty() else "FAIL"," buildings=",buildings," crossings=",transitions,
		" lanes=",lanes," rests=",rests," signs=",posted," people=",spoken," hops=",hops," finds=",finds," conveyors=",belts," frames=",frames," steps=",steps," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
