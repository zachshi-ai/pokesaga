extends "res://tools/test_sinnoh_theatre.gd"

const PARK:="battle_frontier"
var fronts:=0
var ledgers:=0
var guests:=0
var ramps:=0
var enquiries:=0
const GATE:="battle_frontier_gate_to_fight_area"

func counter(x:int,y:int,dir:String,doubles:bool)->void:
	if not use_at(x,y,dir):return
	var expected:="_MultiAttendant" if doubles else "_SingleAttendant"
	if not speaker.ends_with(expected):report("wrong counter "+speaker);return
	if not push("查看开拓记录"):return
	expect_message()
	if not use_at(x,y,dir):return
	if not push("返回"):return
	fronts+=1

func board(x:int,y:int,dir:="up")->void:
	if not use_at(x,y,dir):return
	expect_message()
	ledgers+=1

func entry_hall(id:String)->void:
	match id:
		"tower":
			counter(15,7,"up",false)
			counter(11,7,"up",true)
			for x in [13,17,21]:board(x,6)
			board(19,7)
			board(24,8)
			pc(22,7)
		"factory":
			counter(21,8,"up",false)
			counter(23,8,"up",true)
			board(22,7)
			pc(16,5)
		"hall":
			counter(8,9,"left",false)
			counter(8,10,"left",true)
			board(7,7,"down")
			board(9,8,"left")
			pc(8,4)
		"arcade":
			counter(14,7,"up",false)
			counter(15,7,"up",true)
			board(16,6)
			pc(17,6)
		"castle":
			counter(7,9,"left",false)
			counter(7,10,"left",true)
			board(6,7,"down")
			pc(7,9)

func guidance(x:int,y:int,dir:String,script:String)->void:
	for label in load("res://core/sinnoh_frontier.gd").TOUR:
		if not use_at(x,y,dir):return
		if not (speaker+feature).contains(script):report("wrong guide "+speaker+"/"+feature);return
		if not push(label):return
		expect_message()
		enquiries+=1
	if not use_at(x,y,dir):return
	push("返回")

func park()->void:
	load_start("fight",11,18)
	board(19,18)
	leave(46,7,U,GATE,7,20)
	leave(7,2,U,PARK,48,52)
	board(47,51,"down")
	board(50,51,"down")
	board(46,47,"down")
	board(51,47,"down")
	for info in [[47,"left"],[50,"right"]]:
		if not use_at(info[0],43,info[1]):return
		if not push("返回"):return
	guidance(47,37,"left","ScratchOffCards")
	guidance(49,37,"right","ScaleModel")
	if not seek(48,18):return
	crossing(U,"battle_tower",15,19)
	entry_hall("tower")
	leave(16,19,D,PARK,48,18)
	for info in [["hall",L,23,34,25,9],["factory",R,73,34,1,7],["arcade",R,60,62,1,6],["castle",L,36,62,21,9]]:
		if not issues.is_empty():return
		var dir:Vector2i=info[1]
		var pos:=Vector2i(info[2],info[3])
		for offset in [-1,0,1]:
			leave(pos.x-dir.x,pos.y,dir,"battle_"+info[0],info[4],info[5])
			if offset==0:entry_hall(info[0])
			leave(info[4],info[5]+offset,-dir,PARK,pos.x,pos.y)
			if not issues.is_empty():return
			ramps+=1
	leave(49,52,D,GATE,7,2)
	leave(7,20,D,"fight",46,7)

func club()->void:
	if not issues.is_empty():return
	load_start("survival",12,20)
	if not seek(12,19):return
	crossing(U,"battleground",7,11)
	for n in world.npcs:
		if not n.has("s_club"):continue
		var p:=Gym.point(n.at)
		for dir in [U,R,L,D]:
			var stop:Vector2i=p-dir
			if world.is_blocked(stop) or stop==Vector2i(7,11):continue
			if not use_at(stop.x,stop.y,DIR[dir]):return
			if not push("稍后"):return
			guests+=1
			break
	if guests!=Side.lineup(game._flags()).filter(func(i):return i>=0).size():report("missing gym visitors")
	leave(7,11,D,"survival",12,19)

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
	game._flags().merge({"s_champion":true,"s_national_dex":true,"s_fight_area_arrived":true,"s_fight_area_tag":true,"s_stark_finished":true,
		"s_forest_exit":true,"s_mira_done":true,"s_iron_won":true,"s_marley_done":true},true)
	park()
	club()
	if issues.is_empty() and [fronts,computers,ledgers,ramps,transitions,enquiries]!=[10,5,15,12,32,14]:report("missing stop")
	print("FRONTIER LOBBIES ","PASS" if issues.is_empty() else "FAIL"," crossings=",transitions," desks=",fronts," ramps=",ramps,
		" tours=",enquiries," signs/boards=",ledgers," PC=",computers," visitors=",guests," steps=",steps," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
