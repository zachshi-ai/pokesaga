extends "res://tools/test_sinnoh_towns.gd"
## The beach passes under the solar street. The terrace, clinic forecourt
## and upper promenade must each be reachable without a jump between planes.
var checks:=0
var ocean:=0
var stacks:=0
var fences:=0
var host:=0
var saves:=0

func span_check(under:bool,pt:Vector2i)->void:
	if world.player_pos!=pt or world.below_deck()!=under or world.open_arch().has_area()!=under:
		report("wrong layer at "+str(world.player_pos)+" expected "+str(pt)+" lower="+str(under))
	if pt==Vector2i(21,15) and not world._npc_at(pt).is_empty():report("vent below deck")
	checks+=1

func viaduct()->void:
	load_start("sunyshore",28,49)
	if world.overpass.get("arches",[]).size()!=3:report("expected three decks");return
	for a in world.overpass.arches:
		for under in [true,false]:
			var area:=Rect2i(int(a[0]),int(a[2]),int(a[1])-int(a[0])+1,int(a[3])-int(a[2])+1)
			var across:bool=bool(a[4])==under
			var width:int=area.size.y if across else area.size.x
			var length:int=area.size.x if across else area.size.y
			var f:Vector2i=R if across else D
			var lateral:Vector2i=D if across else R
			for j in width:
				var source:=area.position+j*lateral-f
				var dest:=source+f*(length+1)
				if not under and area.position.y==14 and j==1:
					if not approach(source.x,source.y):return
					present(21,15,"VENT_1")
					if world.step(R):report("vent missing on upper level")
					host+=1
					continue
				if not approach(source.x,source.y):return
				for d in [f,-f]:
					for i in range(1,length+2):
						var start:Vector2i=world.player_pos
						if not press_step(d):report("blocked at "+str(start)+" dir "+str(d));return
						world.tick_walk(1.)
						steps+=1
						if i>length:break
						span_check(under,start+d)
						if j==0 and i==1 and d==f:
							if not game._persist():report("save unavailable");return
							game._restore_from_save()
							game._close_all_dialogs()
							world.finish_walk()
							span_check(under,start+d)
							saves+=1
						for s in [lateral,-lateral]:
							if area.has_point(world.player_pos+s):continue
							if world.can_step(s) or world.step(s):report("crossed height on "+str(world.player_pos));return
							fences+=1
					if world.player_pos!=(dest if d==f else source):report("exit displaced")
					stacks+=1

func ride_home(dest:String,point:Vector2i)->void:
	if not issues.is_empty():return
	for i in 90:
		if not game._escort_active:break
		await process_frame
	current=world.map_data.id
	if current!="sinnoh_"+dest or world.player_pos!=point:report("wrong floor at "+current+" "+str(world.player_pos));return
	world.finish_walk()
	game._close_all_dialogs()
	transitions+=1

func tour()->void:
	if not issues.is_empty():return
	load_start("route_222_gate_to_sunyshore_city",10,7)
	crossing(R,"sunyshore",0,54)
	check_scene("s_flint_visit")
	if not issues.is_empty():return
	present(13,12,"FLINT")
	building(28,49,"sunyshore_city_pokecenter_1f",8,12)
	building(21,33,"sunyshore_city_mart",3,11)
	building(13,33,"sunyshore_city_west_house",4,8)
	building(17,26,"sunyshore_market",5,12)
	leave(18,26,U,"sunyshore_market",5,12)
	leave(5,12,D,"sunyshore",17,26)
	take(22,23,R,"CARBOS",true)
	if not approach(25,23):return
	check_person(25,23,"right","SignboardBlank")
	if not approach(37,27):return
	building(43,8,"sunyshore_city_northwest_house",4,8)
	building(51,8,"sunyshore_city_northeast_house",4,8)
	if not approach(52,34):return
	check_person(52,34,"right","SignboardPokemonRock")
	if not approach(50,43):return
	take(50,43,L,"THUNDERSTONE")
	if not approach(58,40):return
	rock(U,58,36)
	building(56,36,"sunyshore_city_east_house",4,8)
	if not seek(58,36):return
	rock(D,58,40)
	check_person(50,55,"up","SignboardVistaLighthouse")
	if not approach(56,56):return
	take(56,56,R,"ZAP_PLATE",true)
	leave(54,54,U,"vista_lighthouse_elevator",3,5)
	await ride_home("lighthouse",Vector2i(6,10))
	if not seek(6,5):return
	world.facing="up"
	game._on_action()
	game._close_all_dialogs()
	for i in 420:
		if not game._escort_active:break
		await process_frame
	check_scene("s_lighthouse")
	leave(6,10,U,"vista_lighthouse_elevator",3,5)
	await ride_home("sunyshore",Vector2i(54,55))
	present(13,12,"")
	leave(13,12,U,"sunyshore_city_gym_room_1",8,14)
	leave(8,14,D,"sunyshore",13,12)
	if not issues.is_empty():return
	game._flags().s_badge_8=true
	world.refresh_story_actors(game._flags())
	if not seek(22,7):return
	game._after_step()
	check_scene("s_waterfall")
	leave(0,55,L,"route_222_gate_to_sunyshore_city",10,7)
	crossing(R,"sunyshore",0,54)

func crossings_at_sea()->void:
	if not issues.is_empty():return
	var exits:Array=world.map_data.warps.filter(func(t):return world.is_water(vec(t.at)))
	if exits.size()!=23:report("unexpected sea connection count "+str(exits.size()));return
	for t in exits:
		var xy:=vec(t.at)
		var goal:=vec(t.to.at)
		var face:Vector2i=WARP_DIR_SAFE[t.trigger]
		load_start(t.to.map.trim_prefix("sinnoh_"),goal.x,goal.y)
		world.surfing=true
		crossing(-face,"sunyshore",xy.x,xy.y)
		if not world.surfing:report("landed on sea without Surf")
		crossing(face,t.to.map.trim_prefix("sinnoh_"),goal.x,goal.y)
		if not world.surfing:report("lost Surf")
		if not issues.is_empty():return
		ocean+=1

const WARP_DIR_SAFE:={"up":U,"left":L,"down":D,"right":R}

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
	game._flags().merge({"s_reported":true,"s_hm_8":true,"s_hm_3":true,"s_surf":true,
		"s_bike":true,"s_badge_7":true,"s_badge_5":true},true)
	await tour()
	if issues.is_empty():viaduct()
	crossings_at_sea()
	if issues.is_empty() and (stacks!=30 or saves!=6 or checks!=78 or ocean!=23 or finds!=3 or spoken!=3 or climbs!=2 or fences!=56 or host!=1):report("incomplete visit")
	print("SOLAR ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," transfers=",transitions,
		" spans=",stacks," layers=",checks," guards=",fences," vent=",host," saves=",saves," sea=",ocean,
		" climbs=",climbs," people=",spoken," items=",finds," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
