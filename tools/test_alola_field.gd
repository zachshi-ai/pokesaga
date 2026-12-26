extends "res://tools/test_region_journey.gd"
const Field=preload("res://core/alola_field.gd")
const Machines=preload("res://core/alola_machines.gd")
const Routes=preload("res://core/alola_routes.gd")

func run() -> void:
	Save.use_test_slot()
	await title()
	expect(await preload("regional_start.gd").enter(game,"alola","carried","ultra_sun"),"enter from new shared game")
	game._close_all_dialogs()
	var db=root.get_node("Data")
	var book:Dictionary=Machines.book(game._flags())
	for v in Field.VERSIONS:
		var f:Dictionary={"a_version":v,"a_starter":725}
		for area in [["aether_docks","a_nanu","a_faba",2,"骷髅队员"],
				["aether_lab_b","a_faba","a_lusamine",5,"以太职员"],
				# Route 17 trainer 320 is on the Sun/Moon roster only.
				["17","a_kidnapped","a_lillie_taken",3 if v.begins_with("ultra") else 4,"骷髅队员"],
				["po","a_kidnapped","a_lillie_taken",4,"骷髅队员"],
				["shady_house_131","a_kidnapped","a_lillie_taken",1,"骷髅队员"]]:
			var field:Dictionary=db.load_map("alola","alola_"+str(area[0]))
			var stage:=f.duplicate()
			expect(Routes.roster(field,stage,[]).is_empty(),v+" before "+area[0])
			stage[area[1]]=true
			var present:=Routes.roster(field,stage,[])
			expect(present.size()==int(area[3]),v+" active "+area[0])
			for visitor in present:
				expect(preload("res://core/alola_cast.gd").character(visitor)==area[4],v+" role "+area[0])
			stage[area[2]]=true
			expect(Routes.roster(field,stage,[]).is_empty(),v+" after "+area[0])
		var table:Dictionary=Machines.book(f)
		expect(table.size()==100,v+" has 100 machines")
		for num in table:
			var row:Dictionary=table[num]
			var m:Dictionary=db.load_map("alola",row.map)
			expect(not m.is_empty(),v+" machine map "+num)
			if row.has("at"):
				var xy:Array=row.at
				expect(m.physics.collision[int(xy[1])][int(xy[0])]==0,v+" reachable ground on TM "+num)
	expect(Machines.book({"a_version":"sun"})["24"].map=="alola_poni_plains" and book["24"].map=="alola_sandy_cave","TM24 changes with edition")
	expect(not Machines.take(game,"54") and game._bag_count(Field.machine_name(game,54))==0,"Hala's TM held until grand trial")
	game._close_all_dialogs()
	var cash:int=game.save_data.money
	game.save_data.money=50001
	expect(Machines.take(game,"7") and game._bag_count(Field.machine_name(game,7))==1 and game.save_data.money==1,"Royal Avenue machine purchase charges exact price")
	game._close_all_dialogs()
	var party=load("res://core/party.gd")
	var mon:Dictionary=party.make(725,10,[10])
	game.save_data.party=[mon]
	Field.give_machine(game,1)
	game._use_bag_item(Field.machine_name(game,1))
	var label:=str(mon.name)
	if press(game.menu_layer.get_child(-1),label):
		await process_frame
	expect(526 in mon.moves and game._bag_count(Field.machine_name(game,1))==1,"teaching Work Up uses Gen VII compatibility and preserves TM")
	game._close_all_dialogs()
	var piles:Array=Routes.edition_objects(db.load_map("alola","alola_wilds"),game._flags(),[]).filter(func(o):return o.has("alola_pile") and "coba" in o.alola_pile)
	expect(piles.size()==1,"Coba Berry source for Royal Avenue")
	if piles.size()==1:
		Routes.harvest(game,piles[0])
		var bag:=game.bag_items.duplicate(true) as Array
		Routes.harvest(game,piles[0])
		expect(game.bag_items==bag,"daily harvest cannot repeat")
	await reef_trip(db)
	game.save_data.money=cash
	game.queue_free()
	await process_frame
	Save.clear_test_slot()
	print("ALOLA FIELD ", "FAIL" if failed else "PASS"," checks=",checks)
	quit(1 if failed else 0)

func reef_trip(db) -> void:
	var m:Dictionary=db.load_map("alola","alola_15")
	var w=game.world
	w.taken=game._flags()
	w.load_map(m)
	w.warp_to(Vector2i(36,76))
	w.finish_walk()
	w.facing="left"
	w.toggle_surf()
	w.tick_walk(1.0)
	for i in 9:
		expect(w.step(Vector2i.LEFT),"swim up to reef")
		w.tick_walk(1.0)
	expect(w.surfing and w.player_pos==Vector2i(26,76),"surf at breakwater")
	game._on_action()
	expect(not w.object_at(Vector2i(25,76)).is_empty() and not w.step(Vector2i.LEFT),"cannot break reef before Sharpedo")
	game._close_all_dialogs()
	game._flags().a_ride_sharpedo=true
	game._on_action()
	expect(w.object_at(Vector2i(25,76)).is_empty(),"Sharpedo opens tidal pool")
	for i in 12:
		expect(w.step(Vector2i.LEFT),"cross to sandbar")
		w.tick_walk(1.0)
	var old:int=game._bag_count("大珍珠")
	game._on_action()
	expect(game._bag_count("大珍珠")==old+1 and not w.surfing,"collect pearl after landing")
	w.load_map(m)
	expect(w.object_at(Vector2i(25,76)).is_empty() and w.object_at(Vector2i(13,76)).is_empty(),"reef and pearl persist")
	await process_frame
