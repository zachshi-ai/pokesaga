extends "res://tools/test_unova_foothills.gd"
## Visit every edge of the strait by steering from the last landing. On
## the outward voyage check all one-way strips and their reverse blocking.
var water_links:=0
var shoots:=0

func strip(w:Dictionary)->void:
	var d:Vector2i=world.WARP_DIR[w.trigger]
	var src:Vector2i=vec(w.at)
	var dst:Vector2i=vec(w.to.at)
	if not seek(src.x,src.y,true):return
	if not world.surfing or not world.is_water(dst) or not world.is_water(src):report("dry seam "+str(src));return
	if not world.can_step(d) or not world.step(d):report("eddy blocked "+str(src));return
	world.tick_walk(0.07)
	if not world.riding_current or world.jumping or world.jump_lift!=0 or not world.surfing or not world.walking:
		report("jump over water "+str(src));return
	world.tick_walk(1.)
	if world.player_pos!=dst or world.walk_carry>0 or world.riding_current or world.step(-d):
		report("reversed current or running overshoot "+str(src));return
	shoots+=1

func transit(to:String)->void:
	var edges:Array=world.map_data.warps
	var before:=current.substr(6)
	for entry in edges:
		if not issues.is_empty():return
		if entry.get("source_warp")!="matrix" or entry.to.map!="unova_"+to:continue
		var a:Vector2i=vec(entry.at)
		var b:Vector2i=vec(entry.to.at)
		var d:Vector2i=world.WARP_DIR[entry.trigger]
		if not seek(a.x,a.y,true):return
		world.running=water_links%2==0
		arrival(d,to,b.x,b.y,true)
		if world.walking or world.jumping or world.walk_carry>0:report("late movement "+str(b));return
		if water_links%16==0:resume()
		arrival(-d,before,a.x,a.y,true)
		water_links+=1

func passage(period:String)->void:
	era=period
	var late:=era=="b2"
	var prefix:="u2_" if late else "u1_"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u2_started":late,"u2_undella":late,
		"u2_ship_ice":late,"u2_ghetsis":late,"u2_champion":late,"u2_pwt":late},true)
	for id in ["surf","hm_3","hm_4"]:game._flags()[prefix+id]=true
	for i in range(1,9):game._flags()[prefix+"badge_"+str(i)]=true
	load_walk(zone(318),Vector2i(2,4))
	leave(L,"17",62,43)
	read_at(59,43,"up")
	seek(56,43)
	if world.can_step(L):report("walk on sea")
	for w in world.map_data.warps:
		if w.get("water_current"):strip(w)
	if not issues.is_empty():return
	transit("18")
	transit(zone(238))
	if not seek(0,44,true):return
	arrival(L,"18",63,44,true)
	seek(55,45,true)
	read_at(52,51,"left")
	pass_at(28,34,U,388,3,9)
	read_at(4,3,"up")
	resume()
	pass_at(5,9,D,"18",28,34)
	roll(24,47,D,1)
	seek(24,51)
	take_loot(34,57)
	seek(5,48)
	if Field.allowed(game,"WATERFALL"):report("waterfall before machine");return
	take_loot(5,49)
	resume()
	if Field.allowed(game,"WATERFALL")==late:report("wrong era for waterfall");return
	roll(15,42,R,2)
	seek(18,42)
	seek(26,6)
	if not seek(63,12,true):return
	arrival(R,"17",0,12,true)
	if not seek(31,12,true):return
	arrival(R,zone(238),0,12,true)
	for w in world.map_data.warps:
		if w.get("water_current"):strip(w)
	if not issues.is_empty():return
	seek(10,12,true)
	read_at(19,12,"up")
	seek(21,10)
	await field_view(era+"-peninsula")
	pass_at(21,8,U,239,5,8)
	seek(6,5)
	await field_view(era+"-terminal")
	read_at(6,3,"up")
	read_at(9,7,"right")
	resume()
	pass_at(7,8,D,238,21,8)
	if late:
		pass_at(24,12,R,"frigate_p2",9,29)
		leave(L,zone(238),24,12)
	if not seek(5,31,true):return
	arrival(D,"17",37,32,true)
	seek(62,43,true)
	leave(R,zone(318),2,4)

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,70,[33,57,70,127])]
	world=game.world
	await passage("bw")
	if issues.is_empty():await passage("b2")
	Save.clear_test_slot()
	if water_links!=144 or shoots!=120 or solutions!=4 or gathered!=4:report("incomplete transit")
	print("UNOVA RIPTIDE ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" currents=",shoots," sea_pairs=",water_links," pushes=",rock_moves," solved=",solutions," supplies=",gathered,
		" water_steps=",afloat," saves=",restores)
	quit(0 if issues.is_empty() else 1)
