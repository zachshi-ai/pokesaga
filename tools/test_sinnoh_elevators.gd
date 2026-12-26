extends "res://tools/test_clinics.gd"
## A real trip from a lift door to the call panel, the hall, the counters
## and back. Try both the floor button and walking out without selecting.
var rides:=0
var stops:=0
var calls:=0
var displays:=0
var purchases:=0
const SHOP:="veilstone_store_"
const BROADCAST:="jubilife_tv_"
const RESORT:="resort_area_ribbon_syndicate_"

func use_at(x:int,y:int,dir:="up")->bool:
	if not seek(x,y):return false
	world.facing=dir
	world.last_npc={}
	world.last_obj={}
	world.step_interact()
	speaker=Side.script_of(world.last_npc)
	feature=Side.script_of(world.last_obj)
	world.last_event=""
	game._on_action()
	calls+=1
	return true

func push(label:String)->bool:
	if not issues.is_empty():return false
	var seen:=[]
	if game.panel_open:
		var ui=game.menu_layer.get_child(-1)
		for btn in ui.find_children("*","Button",true,false):
			seen.append(btn.text)
			if btn.text.contains(label):
				btn.pressed.emit()
				return true
	report("button "+label+" not in "+str(seen).left(98)+" at "+str(world.player_pos)+" "+speaker+"/"+feature)
	return false

func expect_message()->void:
	if not issues.is_empty():return
	if game._dialogs.is_empty():
		report("no answer at "+str(world.player_pos)+" "+speaker+"/"+feature)
		return
	game._close_all_dialogs()
	displays+=1

func check_lift(cab:String)->void:
	var routes:Array=db.load_map("sinnoh","sinnoh_"+cab).lift_stops.duplicate()
	var origin:Dictionary=routes[0]
	load_start(origin.map.trim_prefix("sinnoh_"),origin.at[0],origin.at[1])
	routes.push_back(routes.pop_front())
	for stop in routes:
		if not issues.is_empty():return
		crossing(Vector2i.UP,cab,3,5)
		if not use_at(2,5,"left") or not push(stop.lift_label):return
		world.tick_walk(1.)
		world.finish_walk()
		current=world.map_data.id
		var x:=int(stop.at[0])
		var y:=int(stop.at[1])
		if current!=stop.map or world.player_pos!=Vector2i(x,y) or game.panel_open or world.is_blocked(world.player_pos):
			report("lift "+str(stop.map)+" got "+str(world.player_pos))
			return
		if not seek(x,y+1):return
		if not seek(x,y):return
		rides+=1
		crossing(Vector2i.UP,cab,3,5)
		if world.map_data.get("npcs",[]).size()>0:
			if not use_at(2,6,"left") or not push("返回"):return
		leave(3,6,Vector2i.DOWN,stop.map.trim_prefix("sinnoh_"),x,y)
		stops+=1
		await process_frame

func lighthouse()->void:
	load_start("sunyshore",54,54)
	for up in [true,false]:
		if not issues.is_empty():return
		crossing(Vector2i.UP,"vista_lighthouse_elevator",3,5)
		for count in 120:
			if not game._escort_active:break
			await process_frame
		world.finish_walk()
		current=world.map_data.id
		if game._escort_active or game.panel_open or current!=("sinnoh_lighthouse" if up else "sinnoh_sunyshore") or world.player_pos!=(Vector2i(6,10) if up else Vector2i(54,55)):
			report("automatic cab "+str(world.player_pos))
			return
		if up:
			if use_at(6,4):expect_message()
			seek(6,10)
		rides+=1

func pay(x:int,y:int,face:String,from_till:=true,food:="",cost:=0)->void:
	if not use_at(x,y,face):return
	if from_till:
		if not Side.data().sellers.has(speaker):
			report("counter not manned "+str(world.player_pos))
			return
		var key:String=load("res://core/sinnoh_services.gd").goods(Side,speaker,game._flags())[0]
		food=Side.item_name(key)
		cost=int(Side.data().prices[key])
	var wallet:=int(game.save_data.money)
	var n:=int(game._bag_count(food))
	if not push(food):return
	if from_till and not push("1 件"):return
	if int(game.save_data.money)!=wallet-cost or int(game._bag_count(food))!=n+1:
		report("incorrect sale "+food+" qty="+str(game._bag_count(food))+" wallet="+str(wallet-int(game.save_data.money)))
	purchases+=1

func arcade()->void:
	load_start(SHOP+"1f",10,12)
	for x in [2,3]:pay(x,7,"up")
	if use_at(10,10):expect_message()
	leave(6,8,Vector2i.RIGHT,SHOP+"b1f",12,8)
	pay(5,13,"up")
	if use_at(15,13):expect_message()
	game._give_item("宝芬盒",1,"key")
	if use_at(15,13) and push("辣·涩"):
		expect_message()
		if game.save_data.get("sinnoh_poffins",[]).size()!=1:report("poffin")
	if use_at(18,6,"right"):expect_message()
	pay(20,9,"down",false,"釜炎仙贝",200)
	if not issues.is_empty():return
	var member:Dictionary=game.save_data.party[0]
	member.status="poison"
	game._item_heal("釜炎仙贝")
	if not push(member.name):return
	if member.get("status","") not in ["","none"]:report("cookie cure")
	game._close_all_dialogs()
	if use_at(12,3):expect_message()
	leave(12,8,Vector2i.LEFT,SHOP+"1f",6,8)
	for floor_no in range(1,6):
		if not issues.is_empty():return
		if use_at(13,3):expect_message()
		match floor_no:
			2:
				for y in [4,6]:pay(4,y,"left")
				if use_at(4,8,"left"):expect_message()
				if not game.save_data.get("s_apps",[]).has("计数器"):report("no counter")
				if use_at(4,8,"left") and push("加一") and push("加一") and push("清零") and push("保留") and push("收起"):
					if int(game.save_data.get("s_count_taps",0))!=2:report("lost taps")
			3:
				pay(3,6,"up")
				pay(3,9,"down")
			4:
				if use_at(5,5,"left") and push("桌"):expect_message()
				if use_at(2,10) and push("电视"):expect_message()
			5:
				pay(5,4,"up",false,"美味之水",200)
				pay(6,4,"up",false,"柠檬汁",350)
		if floor_no<5:leave(13,8,Vector2i.LEFT,SHOP+str(floor_no+1)+"f",6,8)
		await process_frame
	for floor_no in [4,3,2,1]:leave(6,8,Vector2i.RIGHT,SHOP+str(floor_no)+"f",13,8)
	seek(10,12)

func stations()->void:
	load_start(BROADCAST+"1f",9,18)
	if use_at(9,9):push("下次再来")
	leave(14,4,Vector2i.LEFT,BROADCAST+"2f",7,3)
	leave(3,2,Vector2i.UP,BROADCAST+"2f_gallery",3,13)
	for x in [5,9,11,13,15,17]:
		if not use_at(x,5 if x==5 else 3):return
		if x==5:
			if not push("拍摄新照片") or not push(game.save_data.party[0].name):return
			var snapshot=game.menu_layer.get_child(-1)
			if snapshot.get("mode")!="photo":report("no picture");return
			if not push("收起照片"):return
		else:push("先留空")
	for x in range(10,19,2):
		if use_at(x,9):expect_message()
	if use_at(5,5) and push("换一张") and push("确定") and push("返回"):
		if game.save_data.s_tv_portraits["0"].name!=game.save_data.party[0].name:report("cancel lost photo")
	leave(3,13,Vector2i.DOWN,BROADCAST+"2f",3,2)
	leave(14,3,Vector2i.LEFT,BROADCAST+"3f",7,3)
	for x in [2,5]:
		leave(x,2,Vector2i.UP,BROADCAST+"3f_"+("global" if x==2 else "group")+"_ranking_room",8,10)
		for u in [3,8,13]:
			if use_at(u,6 if u==8 else 4):expect_message()
		leave(8,10,Vector2i.DOWN,BROADCAST+"3f",x,2)
	leave(14,3,Vector2i.LEFT,BROADCAST+"4f",7,3)
	seek(14,7)
	for floor_no in [3,2,1]:leave(7,3,Vector2i.RIGHT,BROADCAST+str(floor_no)+"f",14,4 if floor_no==1 else 3)
	seek(9,18)
	load_start(RESORT+"1f",15,15)
	if use_at(15,6):push("离开")
	leave(5,3,Vector2i.UP,RESORT+"elevator",3,5)
	if not use_at(2,5,"left") or not push("护理"):return
	world.finish_walk()
	current=world.map_data.id
	var m:Dictionary=game.save_data.party[0]
	m.friendship=70
	if use_at(12,6) and push(m.name):expect_message()
	if use_at(16,6):expect_message()
	if use_at(12,12):expect_message()
	if use_at(16,13):expect_message()
	if int(m.friendship)!=100:report("spa not once per day")
	seek(5,3)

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
	game._flags().s_ribbon_club=true
	game.save_data.money=200000
	for cab in ["hearthome_city_northeast_house","hearthome_city_southeast_house","jubilife_tv","resort_area_ribbon_syndicate","veilstone_store"]:
		await check_lift(cab+"_elevator")
	await lighthouse()
	await arcade()
	stations()
	if issues.is_empty() and [rides,stops,purchases]!=[18,16,10]:report("incomplete visits")
	print("SINNOH ELEVATORS ","PASS" if issues.is_empty() else "FAIL"," rides=",rides," returns=",stops," crossings=",transitions," calls=",calls," answers=",displays," purchases=",purchases," steps=",steps)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
