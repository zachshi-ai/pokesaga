extends "res://tools/test_sinnoh_shelters.gd"
## Follow the two routes through the lobby. During the pursuit and
## the key handoff each actor must go to the appropriate side.
const HOTEL:="grand_lake_route_213_"
const ROOM:="grand_lake_valor_lakefront_east_house"
var sittings:=0

func looker(seashore:bool,lobby:bool)->void:
	var stage=load("res://core/sinnoh_campaign.gd")
	for label in ["213",HOTEL+"lobby"]:
		var m:Dictionary=db.load_map("sinnoh","sinnoh_"+label)
		var group:Array=stage.roster(m,game._flags(),m.npcs)
		var count:=0
		for n in group:
			if n.get("local_id","")=="LOCALID_LOOKER":count+=1
		if count!=int(seashore if label=="213" else lobby):report("wrong detective on "+label)

func seating()->void:
	if not issues.is_empty():return
	var diner=load("res://core/sinnoh_restaurant.gd")
	var date:={"year":2026,"month":7,"day":3,"hour":12}
	diner.clock=func():return date
	leave(34,55,Vector2i.UP,"restaurant",9,12)
	if not issues.is_empty():return
	var names:Array=diner.data().pairs.keys()
	for bits in 1<<names.size():
		if str(String.num_int64(bits,2)).count("1")!=5:continue
		var guests:={}
		for i in names.size():
			if (1<<i)&bits:guests[names[i]]=1
		game._flags().s_restaurant={"day":diner.date_key(date),"guests":guests,"won":[]}
		world.refresh_story_actors(game._flags())
		var visitors:={}
		var q:=[Vector2i(9,12)]
		var visited:={q[0]:true}
		for pos in q:
			for dir in DIR.keys():
				var point:Vector2i=pos+dir
				var n:Dictionary=world._npc_at(point)
				if not n.is_empty():
					visitors[n.local_id]=true
					continue
				if not visited.has(point) and not world.is_blocked(point):
					visited[point]=true
					q.append(point)
		if visitors.size()!=11:report("table unreachable "+str(bits));break
		sittings+=1
	leave(9,12,Vector2i.DOWN,"valor_lakefront",34,55)
	diner.clock=Callable()

func follow()->void:
	var f:Dictionary=game._flags()
	f.erase("s_chase_east")
	f.erase("s_secret")
	f.erase("s_suite_returned")
	looker(true,false)
	f.s_chase_east=true
	looker(false,true)
	load_start("213",66,19)
	crossing(Vector2i.UP,HOTEL+"lobby",8,11)
	rest(3,7,"up")
	if interact(9,5,"up"):
		if game._dialogs.is_empty():report("no detective")
		game._close_all_dialogs()
	leave(8,2,Vector2i.UP,"213",66,13)
	take(66,12,Vector2i.LEFT,"SUITE_KEY",true)
	if seek(75,0):rock(Vector2i.DOWN,75,3)
	if seek(77,3):rock(Vector2i.RIGHT,80,3)
	if seek(81,2):rock(Vector2i.UP,81,0)
	leave(81,0,Vector2i.UP,"valor_lakefront",49,63)
	if seek(48,62):rock(Vector2i.UP,48,60)
	take(48,59,Vector2i.UP,"SUN_STONE",true)
	if seek(48,60):rock(Vector2i.DOWN,48,62)
	leave(49,63,Vector2i.DOWN,"213",81,0)
	if seek(81,0):rock(Vector2i.DOWN,81,2)
	if seek(80,3):rock(Vector2i.LEFT,77,3)
	if seek(76,6):rock(Vector2i.DOWN,76,9)
	take(77,12,Vector2i.DOWN,"PROTEIN")
	if seek(76,9):rock(Vector2i.UP,76,6)
	leave(72,6,Vector2i.UP,HOTEL+"northeast_house",6,8)
	take(9,7,Vector2i.UP,"MAX_REVIVE",true)
	leave(6,8,Vector2i.DOWN,"213",72,6)
	if seek(75,3):rock(Vector2i.UP,75,0)
	leave(66,0,Vector2i.UP,"valor_lakefront",34,63)
	if interact(43,47,"up"):
		game._close_all_dialogs()
		if not f.get("s_suite_returned",false) or game._bag_count(Side.item_name("SUITE_KEY"))!=0:report("key handoff")
	leave(43,46,Vector2i.UP,ROOM,6,8)
	if interact(5,4,"up"):
		game._close_all_dialogs()
		if game._bag_count(Side.item_name("WHITE_FLUTE"))!=1:report("flute")
	leave(6,8,Vector2i.DOWN,"valor_lakefront",43,46)
	seating()
	f.s_secret=true
	looker(false,false)
	leave(34,63,Vector2i.DOWN,"213",66,0)
	leave(66,13,Vector2i.DOWN,HOTEL+"lobby",8,2)
	leave(8,11,Vector2i.DOWN,"213",66,19)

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
	game._flags().merge({"s_waterfall":true,"s_bike":true,"s_surf":true},true)
	for i in range(1,9):
		game._flags()["s_badge_"+str(i)]=true
		game._flags()["s_hm_"+str(i)]=true
	game._give_item("自行车",1,"key")
	game._flags().merge(load("res://core/platinum_door_audit.gd").completed_field(),true)
	follow()
	if issues.is_empty():
		load_start("210",22,48)
		crossing(Vector2i.UP,"cafe",5,8)
		game.save_data.money=500
		var n:int=game._bag_count("哞哞鲜奶")
		if interact(8,6,"up") and game.panel_open:
			for b in game.menu_layer.get_child(-1).find_children("*","Button",true,false):
				if b.text.contains("鲜奶"):b.pressed.emit();break
		if game._bag_count("哞哞鲜奶")!=n+1 or game.save_data.money!=0:report("dairy purchase")
		leave(5,8,Vector2i.DOWN,"210",22,48)
	if issues.is_empty() and [naps,finds,sittings]!=[1,4,126]:report("incomplete visits")
	print("SINNOH HOTEL ","PASS" if issues.is_empty() else "FAIL"," rest=",naps," finds=",finds," sittings=",sittings," crossings=",transitions," steps=",steps)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
