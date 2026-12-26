extends SceneTree
## Exercise map selection and travel advice through the same controls as the phone UI.
var failed := false
var trips := 0
var suite
var book: Dictionary
var markers := 0
var routes := 0
var rooms := 0

func _initialize() -> void:
	call_deferred("run")

func check(ok: bool, message: String) -> void:
	if not ok:
		failed=true
		push_error(message)

func open_map(region: String, id: String, flags: Dictionary):
	var map: Dictionary=root.get_node("Data").load_map(region,id)
	var panel=suite.new()
	root.add_child(panel)
	panel.setup(book,map,false,Vector2i(int(map.spawn[0]),int(map.spawn[1])),map.name,flags)
	panel.trip_requested.connect(func(_region): trips+=1)
	panel._select_region(region)
	return panel

func tap(panel, point: Vector2) -> void:
	for state in [true,false]:
		var event:=InputEventMouseButton.new()
		event.button_index=MOUSE_BUTTON_LEFT
		event.position=point
		event.pressed=state
		panel.chart._gui_input(event)

func run() -> void:
	book=root.get_node("Data").travel_regions()
	suite=load("res://scenes/world_atlas.gd")
	for rid in ["galar","armor","crown"]:
		var region: Dictionary=book[rid]
		var hub: String=region.hub.map
		var panel=open_map(rid,hub,{"g_started":true,"g_water_bike":true})
		check(panel.place_id==hub, rid+" hub")
		for point in region.locations:
			var id: String=point.id
			var pos: Vector2=panel.chart._pos(id)
			check(Rect2(Vector2.ZERO,panel.chart.size).has_point(pos), "off chart "+id)
			tap(panel,pos)
			check(panel.place_id==id and panel.chart.selected==id, "tap "+id)
			check(not panel.route.is_empty() and panel.route[0]==hub and panel.route[-1]==id, "directions "+id)
			for i in range(1,panel.route.size()):
				check(region.approaches[panel.route[i-1]].has(panel.route[i]), "invented leg to "+id)
			markers+=1
			await process_frame
		for pair in region.connections:
			for way in [0,1]:
				var source: String=pair[way]
				var goal: String=pair[1-way]
				check(region.approaches[source].has(goal) and not region.approaches[source][goal].is_empty(), "no departure hint "+source+" "+goal)
				check(panel._directions(region,source,goal,true)==[source,goal], "shortcut "+source+" "+goal)
			routes+=1
		for mid in region.indoor:
			panel.here_map=mid
			var street: String=panel._current_place()
			check(panel.chart.points.has(street) and street==region.indoor[mid], "indoor parent "+mid)
			rooms+=1
		panel.queue_free()
		await process_frame
	var flags:={"g_started":true}
	var home=open_map("galar","galar_player_home",flags)
	home._select_place("galar_wyndon")
	check(home.chart.closed_from>0 and not home.obstruction.is_empty(), "missing story gate")
	var clicked:=false
	for b in home.find_children("*","Button",true,false):
		if b.text.begins_with("未通行"):
			b.pressed.emit()
			clicked=true
			break
	check(clicked and is_instance_valid(home.street_notice),"gate detail button")
	home.handle_back()
	check(not is_instance_valid(home.street_notice) and home.region_id=="galar", "back from gate")
	home.chart.magnify(1.5)
	home._select_place("galar_postwick")
	check(home.chart.zoom==2.5 and Rect2(Vector2.ZERO,home.chart.size).has_point(home.chart._pos("galar_postwick")), "zoom lost selection")
	check(flags=={"g_started":true}, "viewing mutates progress")
	home.queue_free()
	for bike in [false,true]:
		var island=open_map("armor","armor_fields",{"g_water_bike":bike})
		island._select_place("armor_honey_island")
		check((island.chart.closed_from>0)==(not bike), "water bike gate")
		check(bike or island.obstruction.contains("自行车"),"no bike hint")
		island.queue_free()
	var champion=open_map("galar","galar_battle_tower",{"g_started":true,"g_champion":true})
	check(champion.place_id=="galar_rose" and champion.chart.points.galar_rose.name=="对战塔", "tower title")
	champion.queue_free()
	await process_frame
	check(trips==0,"selection caused immediate travel")
	print("FIELD NAVIGATION ", "FAIL" if failed else "PASS", " markers=",markers," routes=",routes," indoors=",rooms)
	quit(int(failed))
