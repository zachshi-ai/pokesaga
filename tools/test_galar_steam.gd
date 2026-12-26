extends "res://tools/galar_visit.gd"
const Boiler=preload("res://core/galar_steam.gd")
const Field=preload("res://core/emerald_field.gd")
var states:=0
var moved:=0
var seen_gauges:=0
var denied:=0
var manual:=0

func pressure_graph()->void:
	var reachable:=[Boiler.GOAL]
	var j:=0
	while j<reachable.size():
		var current_pressure:Array=reachable[j]
		j+=1
		for src in 3:
			for dst in 3:
				var next:=Boiler.shift(current_pressure,src,dst)
				if next==current_pressure:continue
				if Boiler.shift(next,dst,src)!=current_pressure:issue("lost pressure")
				if next not in reachable:reachable.append(next)
				moved+=1
	states=reachable.size()
	for a in 5:
		for b in 5:
			var c:=6-a-b
			if c>=0 and c<=4 and [a,b,c] not in reachable:issue("stranded "+str([a,b,c]))
	for bad in [null,{},[1],["a",4,1],[3,1,99],[2.1,1,3],[-1,4,3]]:
		if Boiler.read({"g_pressure":bad})!=Boiler.START:issue("invalid dial")

func dial(i:int,label:String,values:Array,reason:="")->bool:
	if not walk(Vector2i(6+i*5,6)):return false
	game._on_action()
	if not choose(label):return false
	if not reason.is_empty():
		if not str(game._last_dialog_lines()).contains(reason):issue("expected "+reason);return false
		game._close_all_dialogs()
		denied+=1
	if Boiler.read(world.taken)!=values:issue("meter "+str([values,Boiler.read(world.taken)]));return false
	manual+=1
	return true

func observe(moving:bool,tag:String)->void:
	for i in 7:await process_frame
	for layer in world.get_children():
		if not layer is Field or layer.is_queued_for_deletion():continue
		for drive in layer.get_children():
			if not drive is Boiler:continue
			if drive.running!=moving or drive.state!=Boiler.read(world.taken):issue("meters "+tag);return
			var initial:int=drive.phase
			for wait in 10:await process_frame
			if (initial!=drive.phase)!=moving:issue("flywheel "+tag)
			seen_gauges+=1
			await photo(tag)
			return
	issue("wheel missing")

func works()->void:
	enter("galar_motostoke",{"g_started":true,"g_version":"sword","g_starter":810,"g_leon_card":true})
	if not door("motostoke_cottage_room",Vector2i.UP):return
	if not read_at(5,4,"主钟指向"):return
	if not door("motostoke",Vector2i.DOWN) or not door("motostoke_works_room",Vector2i.UP):return
	var before:int=game._bag_count("火之石")
	if not read_at(12,12,"左表"):return
	await observe(false,"cold")
	if not dial(1,"送一格给左表",[4,1,1],"满了"):return
	if not dial(2,"送一格给中表",[4,2,0]):return
	if not dial(2,"送一格给中表",[4,2,0],"没有蒸汽"):return
	if not dial(2,"全部复位",[4,1,1]):return
	if not dial(0,"松开阀门",[4,1,1]):return
	if not dial(0,"送一格给中表",[3,2,1]):return
	if not store_here():return
	if not walk(Vector2i(11,6)):return
	await observe(false,"gauge")
	if not dial(0,"送一格给中表",[2,3,1]):return
	if not dial(0,"送一格给右表",[1,3,2]):return
	if not str(game._last_dialog_lines()).contains("火之石"):issue("no gift");return
	game._close_all_dialogs()
	if not walk(Vector2i(12,8)):return
	await observe(true,"hot")
	if not store_here():return
	await observe(true,"again")
	if not door("motostoke",Vector2i.DOWN) or not door("motostoke_works_room",Vector2i.UP):return
	if not read_at(16,6,"飞轮"):return
	if game._bag_count("火之石")!=before+1:issue("stone")
	if not door("motostoke",Vector2i.DOWN):return

func run()->void:
	await begin("galar")
	pressure_graph()
	await works()
	if states!=19 or transitions!=6 or denied!=2 or saved!=2 or seen_gauges!=4 or manual!=8:issue("coverage")
	print("MOTOSTOKE WORKS ","PASS" if problems.is_empty() else "FAIL"," inputs=",steps," doors=",transitions,
		" pressures=",states," shifts=",moved," valves=",manual," denied=",denied," views=",seen_gauges," saved=",saved)
	await done()
