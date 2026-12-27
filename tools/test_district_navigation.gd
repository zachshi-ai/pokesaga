extends "res://tools/test_field_navigation.gd"
## All stops, both Unova editions, return doors and contextual ship stops.
var dirs:=0
var names:=0

func district(key:String,era:String,flags:Dictionary)->void:
	if failed:return
	var db=root.get_node("Data")
	db.set_unova_era(era)
	var region:Dictionary=book[key]
	var hub: String=region.hub.map
	var control=open_map(key,hub,flags)
	var keep:=flags.duplicate(true)
	var points:Dictionary=control.chart.points
	var count:int=points.size()+region.indoor.size()
	check(count==region.titles.size(),"unlisted title "+key)
	names+=count
	for id in points:
		if failed:break
		var point:Vector2=control.chart._pos(id)
		tap(control,point)
		check(control.place_id==id,"missed point "+id)
		check(not control.route.is_empty() and control.route.front()==hub and control.route.back()==id,"route "+id)
		markers+=1
		await process_frame
		if failed:break
		for next in region.approaches[id]:
			var last:String=id
			for step in region.steps[id][next]:
				check(not step.via.is_empty() and region.titles.has(step.map),"bad door "+last)
				last=step.map
				dirs+=1
			check(last==next,"misleading step "+id+" → "+next)
			routes+=1
	for mid in region.indoor:
		if failed:break
		control.here_map=mid
		var active: String=control._current_place()
		check(points.has(active),"room "+mid)
		if mid=="kalos_gym_coumarine":check(active=="kalos_coumarine_hill","hill exit")
		if mid=="unova_b2_zone_518":
			for target in ["unova_5","unova_23","unova_6"]:
				control.grotto_entrance=target
				check(control._current_place()==target,"grotto "+target)
			control.grotto_entrance=""
		if mid=="unova_b2_zone_554":
			for dock in [[{}, "unova_pwt"],[{"u2_mchn":true},"unova_21"],[{"u2_ship_ice":true},"unova_giant"],[{"u2_champion":true},"unova_b2_zone_238"]]:
				control.travel_flags=dock[0]
				check(control._current_place()==dock[1],"ship location")
			control.travel_flags=flags
		rooms+=1
	check(keep==flags,"view changed player story "+key)
	control.queue_free()
	await process_frame

func run()->void:
	book=root.get_node("Data").travel_regions()
	suite=load("res://scenes/world_atlas.gd")
	for key in ["sinnoh","kalos","alola","aether","ultra","dream","distortion","unova"]:
		await district(key,"bw",{"a_started":true,"a_version":"ultra_moon","k_started":true,"s_started":true,"u1_started":true})
	await district("unova","b2",{"u1_started":true,"u2_started":true,"u1_ghetsis":true})
	if not failed:
		var check_ship=book.unova.approaches.unova_b2_zone_238
		check(not check_ship.has("unova_21") and not check_ship.has("unova_pwt"),"shipping lane through ship")
		var snow=open_map("sinnoh","sinnoh_snowpoint",{"s_started":true})
		snow._select_place("sinnoh_fight")
		check(snow.chart.closed_from==1 and not snow.obstruction.is_empty(),"early ferry")
		snow.queue_free()
		var home=open_map("kalos","kalos_center_coumarine",{"k_started":true})
		check(home.place_id=="kalos_coumarine_hill","centre")
		home._select_place("kalos_coumarine")
		check(home.route==["kalos_coumarine_hill","kalos_coumarine"] and book.kalos.approaches.kalos_coumarine_hill.kalos_coumarine=="单轨列车","station")
		home.queue_free()
		check(trips==0,"marker became a warp")
	await process_frame
	print("DISTRICT NAVIGATION ", "FAIL" if failed else "PASS"," markers=",markers," doors=",dirs," legs=",routes," rooms=",rooms," titles=",names)
	quit(int(failed))
