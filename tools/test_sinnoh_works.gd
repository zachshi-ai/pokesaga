extends "res://tools/test_sinnoh_mines.gd"
## Route on the floor that is actually left after each pickup. Only a
## collision or the end of a spin is an input point. Exercise every arrow.
var crossed:={}
var pulls:=0
var chains:=0
var reloaded:=false

func slide(start:Vector2i,d:Vector2i)->Array:
	var pt:=start+d
	if not world.can_enter(pt,d):return []
	var line:=[pt]
	var forced:Vector2i=world.spin_on(pt)
	while forced!=Vector2i.ZERO:
		pt+=forced
		line.append(pt)
		if line.size()>128:
			report("spin cycle "+str(start))
			return []
		forced=world.spin_on(pt,forced)
	return line

func tile_at(pt:Vector2i)->bool:
	return world.map_data.spin_tiles.has(str(pt.x+pt.y*world.tile_size.x))

func play(line:Array)->void:
	if not issues.is_empty():return
	var pads_hit:=0
	for i in line.size():
		var p:Vector2i=line[i]
		var d:Vector2i=p-world.player_pos
		if i:
			if not reloaded and i>=2 and i<line.size()-1 and not tile_at(world.player_pos):
				game._persist()
				game._restore_from_save()
				game._close_all_dialogs()
				world.finish_walk()
				reloaded=true
			if world.auto_step_dir()!=d or world.step(Vector2i(-d.y,d.x)) or world.step(-d):
				report("unlocked during ride "+str(p))
				return
			pulls+=1
		if not world.step(d):
			report("stopped short at "+str(world.player_pos)+" for "+str(p))
			return
		world.tick_walk(1.)
		steps+=1
		if world.player_pos!=p:report("moved off track "+str(p));return
		if tile_at(p):
			pads_hit+=1
			crossed[p]=true
	if pads_hit>1:chains+=1
	if world.auto_step_dir()!=Vector2i.ZERO:report("missed stop "+str(line[-1]))

func approach(target:Vector2i,mode:String)->Vector2i:
	if not issues.is_empty():return Vector2i.ZERO
	var first:Vector2i=world.player_pos
	var queue:=[first]
	var previous:={first:null}
	var head:=0
	var last:=first
	var found:=false
	var final:=[]
	while head<queue.size() and not found:
		last=queue[head]
		head+=1
		if (last==target and mode=="rest") or ((target-last) in DIR and mode=="face"):
			found=true
			break
		for d in DIR:
			var line:=slide(last,d)
			if line.is_empty():continue
			if mode=="ride" and target in line:
				found=true
				final=line
				break
			if previous.has(line[-1]):continue
			previous[line[-1]]=[last,line]
			queue.append(line[-1])
	if not found:
		report("no legal way to "+str(target)+" from "+str(first))
		return Vector2i.ZERO
	var route:=[] if final.is_empty() else [final]
	while last!=first:
		route.push_front(previous[last][1])
		last=previous[last][0]
	for line in route:play(line)
	return target-world.player_pos

func fetch(x:int,y:int,name:String,hidden:=false)->void:
	var face:=approach(Vector2i(x,y),"face")
	if not issues.is_empty():return
	take(world.player_pos.x,world.player_pos.y,face,name,hidden)

func exchange()->void:
	var face:=approach(Vector2i(25,19),"face")
	if not issues.is_empty():return
	world.facing=DIR[face]
	var shards:=["GREEN_SHARD","RED_SHARD","YELLOW_SHARD","BLUE_SHARD"]
	var initial:={}
	for s in shards:initial[s]=game._bag_count(Side.item_name(s))
	var key:String=Side.item_name("STAR_PIECE")
	var count:int=game._bag_count(key)
	game._on_action()
	game._close_all_dialogs()
	if count!=1 or game._bag_count(key)!=2:report("missing initial star")
	var deals:=0
	for pick in ["先留着","交换","交换",""]:
		game._on_action()
		if pick!="":
			var ui=game.menu_layer.get_child(-1)
			var button:=false
			for b in ui.find_children("*","Button",true,false):
				if str(b.text).contains(pick) and not b.disabled:
					button=true
					b.pressed.emit()
					break
			if not button:report("no trade "+pick);return
			if pick=="交换":deals+=1
		game._close_all_dialogs()
		if game._bag_count(key)!=2-deals:report("invalid payment")
		for s in shards:
			if game._bag_count(Side.item_name(s))!=initial[s]+deals:report("bad yield "+s)
	game._persist()
	game._restore_from_save()
	world.finish_walk()
	game._close_all_dialogs()
	world.facing=DIR[face]
	game._on_action()
	game._close_all_dialogs()
	if game._bag_count(key)>0:report("duplicate gift")

func foundry()->void:
	load_start("fuego_ironworks_outside",9,11)
	game._refresh_hud()
	await preload("walk_photo.gd").save(self,"foundry")
	if not preload("walk_photo.gd").fits(world,-48):report("ironworks cropped")
	crossing(U,"fuego_ironworks_building",26,26)
	if not issues.is_empty():return
	for key in world.map_data.spin_tiles:
		var i:=int(key)
		var pt:=Vector2i(i%64,floori(i/64.0))
		if not crossed.has(pt):approach(pt,"ride")
	fetch(11,18,"YELLOW_SHARD")
	fetch(22,3,"PROTEIN",true)
	fetch(11,7,"CALCIUM")
	fetch(40,18,"BLUE_SHARD")
	fetch(44,15,"STAR_PIECE",true)
	fetch(46,20,"ROCK_INCENSE")
	fetch(51,6,"FIRE_STONE")
	fetch(44,6,"GREEN_SHARD")
	fetch(27,16,"RED_SHARD")
	fetch(21,21,"TM35")
	exchange()
	approach(Vector2i(26,26),"rest")
	crossing(D,"fuego_ironworks_outside",9,11)

func present(x:int,y:int,id:String)->void:
	if not issues.is_empty():return
	var who:String=world._npc_at(Vector2i(x,y)).get("local_id","")
	if who!=id:report("at "+str(Vector2i(x,y))+" expected "+id+" found "+who)

func wind()->void:
	if not issues.is_empty():return
	game._flags().merge({"s_jubilife_grunts":true,"s_wind_guard":true},true)
	load_start("windworks",19,15)
	if not world.step(U):report("no threshold at power station")
	world.tick_walk(1.)
	world.finish_walk()
	if world.map_data.id!="sinnoh_windworks":report("entered without key")
	game._close_all_dialogs()
	game._flags().s_works_key=true
	crossing(U,"valley_windworks_building",12,16)
	present(12,14,"LOCALID_GALACTIC_GRUNT_1")
	present(18,8,"")
	present(20,3,"")
	present(21,5,"LOCALID_CHARON")
	present(20,7,"LOCALID_MARS")
	game._move("up")
	world.tick_walk(1.)
	game._close_all_dialogs()
	present(12,14,"")
	present(18,8,"LOCALID_GRUNT_M")
	if not seek(18,6):return
	game._move("right")
	world.tick_walk(1.)
	game._close_all_dialogs()
	var ui=game.active_battle
	if not is_instance_valid(ui):report("missing Mars at the east turbine");return
	for i in 1200:
		if ui.is_queued_for_deletion() or game.active_battle==null:break
		if ui.state=="menu":
			ui._on_command_kind("fight")
			ui._on_move(0)
		else:ui._process(2.0)
	game._close_all_dialogs()
	if not game._flags().get("s_mars_wind",false):report("not rescued")
	leave(12,16,D,"windworks",19,15)
	leave(19,15,U,"valley_windworks_building",12,16)
	for at in [[12,14],[18,8],[3,8],[12,3],[21,5],[20,7]]:present(at[0],at[1],"")
	present(20,3,"LOCALID_LITTLE_GIRL")
	present(21,3,"LOCALID_SCIENTIST_PAPA")
	for x in [20,21,19,22]:
		if not seek(x,4 if x in [20,21] else 8):return
		world.facing="up" if x in [20,21] else "down"
		game._on_action()
		if game._dialogs.is_empty():report("silent interaction "+str(x))
		game._close_all_dialogs()
	leave(12,16,D,"windworks",19,15)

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
	game.save_data.party=members.compact([members.make(392,72,[53,370])])
	game._flags().s_surf=true
	await foundry()
	wind()
	if crossed.size()!=58 or finds!=10 or not reloaded or transitions!=6:report("unfinished")
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	print("IRONWORKS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," pads=",crossed.size()," spinning=",pulls,
		" chains=",chains," items=",finds," crossings=",transitions," ",issues)
	quit(int(not issues.is_empty()))
