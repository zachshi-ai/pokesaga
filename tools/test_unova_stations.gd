extends "res://tools/test_unova_coaster.gd"
## Exercise every gate and platform from the same ring. Both lines of
## trains run below the bridge, never in front of a walking passenger.
const GATES=[[23,23,D],[27,18,R],[25,10,R],[22,7,U],[5,20,D],[5,11,L],[9,24,D],[9,7,L]]
var Services
var stops:=0
var blocked_services:=0
var crossings_above:=0
var homes:=0
var boardings:=0
var commands:=0

func photo(key:String)->void:
	if not issues.is_empty():return
	# The lamp controller updates during _process, even with no image output.
	await process_frame
	await process_frame
	if snapshots!="":await shoot(era+"-"+key)

func action_from(x:int,y:int)->void:
	if not seek(x,y):return
	world.facing="up"
	game._on_action()

func visit_counter(i:int)->void:
	if i==7 or not issues.is_empty():return
	var record_key:="us_record_"+era
	if i<4 and i%2:
		var key:String=record_key+Services.SERVICES[i-1]
		game.save_data[key]=20
		action_from(7,8)
		if game._dialogs.is_empty():report("premature super line");return
		game._close_all_dialogs()
		game.save_data[key]=21
		blocked_services+=1
	action_from(16,15)
	if i<4:
		press("离开","对战地铁")
	elif i==4:
		if game._dialogs.is_empty():report("no records")
		game._close_all_dialogs()
	elif i==5:press("离开","工分兑换")
	else:
		game.save_data.party[0].hp=1
		press("休息一会儿","要在休息室")
		if game.save_data.party[0].hp<=1:report("did not rest")
		game._close_all_dialogs()
	if game.panel_open!=0:report("modal "+str(i));return
	commands+=1

func house_visit(n:int,x:int,y:int,cx:int)->void:
	pass_at(x,y+1,U,n,4,8)
	read_at(cx,3,"up")
	resume()
	pass_at(4+(n%3),8,D,418,x,y+1)
	homes+=1

func terminus()->void:
	if not seek(16,15):return
	await photo("train")
	leave(U,zone(418),16,39)
	read_at(14,40,"up")
	boardings+=1
	resume()
	await photo("landing")
	seek(11,50)
	seek(21,50)
	seek(27,39)
	resume()
	if not issues.is_empty():return
	for y in [36,40]:
		for x in range(24,30):
			if not world.is_blocked(Vector2i(x,y)):report("no safety railing")
		crossings_above+=1
	await photo("train-bridge")
	seek(33,38)
	read_at(33,17,"up")
	read_at(41,21,"up")
	await photo("depot")
	if era=="bw":take_loot(47,16)
	else:seek(47,16)
	seek(46,35)
	read_at(38,38,"up")
	house_visit(419,40,37,6)
	read_at(37,48,"up")
	house_visit(420,35,47,5)
	house_visit(421,44,47,3)
	seek(39,49)
	await photo("houses")
	seek(27,37)
	pass_at(16,39,U,74,16,15)
	boardings+=1
	resume()

func stations(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_father":true,"u1_ferris":true,"u1_badge_3":true,
		"u1_ghetsis":late,"u2_started":late,"u2_colress_4":late,"u2_subway":late,"u2_badge_3":late},true)
	load_walk("nimbasa",Vector2i(38,43))
	var outside:Vector2=world.cam.zoom
	if not outside.is_equal_approx(Vector2.ONE*1.32):report("wrong plaza framing")
	await photo("steps")
	if not seek(38,50):return
	await photo("tracks")
	if not seek(38,43):return
	leave(U,zone(66),16,36)
	read_at(15,31,"up")
	read_at(17,31,"up")
	seek(16,29)
	await photo("entry")
	if not present(20,21,era+"_subway"):return
	action_from(20,22)
	press("离开","对战地铁")
	resume()
	for i in GATES.size():
		var row:Array=GATES[i]
		if not seek(row[0],row[1]):return
		if i in [1,4,7]:await photo("gate"+str(i))
		leave(row[2],zone(i+67),3,11)
		stops+=1
		if i!=7:
			visit_counter(i)
			if not issues.is_empty():return
			if i in [0,2,6]:await photo("platform"+str(i))
		else:await terminus()
		read_at(9,16,"down")
		pass_at(3,11,L,66,row[0],row[1])
	pass_at(16,36,D,"nimbasa",38,43)
	if not world.cam.zoom.is_equal_approx(outside):report("zoom escaped the station")

func run()->void:
	var args:=OS.get_cmdline_user_args()
	if args.size()>0 and args[0].is_absolute_path():
		snapshots=args[0]
		DirAccess.make_dir_recursive_absolute(snapshots)
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Services=load("res://core/unova_side_facilities.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,65,[33,57,70,15])]
	world=game.world
	await stations(false)
	if issues.is_empty():await stations(true)
	Save.clear_test_slot()
	if stops!=16 or commands!=14 or homes!=6 or boardings!=4 or transitions!=52:report("incomplete")
	print("UNOVA STATIONS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" stops=",stops," trains=",boardings," houses=",homes," services=",commands," locks=",blocked_services,
		" rails=",crossings_above," signs=",signs," saves=",restores)
	game.queue_free()
	for n in 15:await process_frame
	quit(0 if issues.is_empty() else 1)
