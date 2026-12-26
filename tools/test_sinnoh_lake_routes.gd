extends "res://tools/test_sinnoh_ruins.gd"
## Exercise both columns of each junction, including the two variants
## sharing an entrance. Take the item by water and reload on dry land.
const U:=Vector2i.UP
const D:=Vector2i.DOWN
const L:=Vector2i.LEFT
const R:=Vector2i.RIGHT
var resumes:=0
var gates:=0

func seek(x:int,y:int,surf:=false)->bool:
	if not issues.is_empty():return false
	var all:=road()
	all.fill(255)
	return go(Vector2i(x,y),all,surf)

func check_reload()->void:
	if not issues.is_empty():return
	var before:Vector2i=world.player_pos
	game._persist()
	game._restore_from_save()
	game._close_all_dialogs()
	if world.player_pos!=before or world.map_data.id!=current or world.surfing:
		report("shore restore %s %s"%[current,before])
	resumes+=1

func bank(name:String,variant:String,start:Vector2i,gate:Vector2i,d:Vector2i,prize:Array)->void:
	var front:=name+"_lakefront"
	var across:=R if d==U else D
	load_start(front,start.x,start.y)
	for col in 2:
		var pos:Vector2i=start+across*col
		var inside:Vector2i=gate+across*col
		if not seek(pos.x,pos.y):return
		crossing(d,variant,inside.x,inside.y)
		check_reload()
		if name==variant and col==1:
			if not seek(prize[0],prize[1],true):return
			take(prize[0],prize[1],prize[2],prize[3])
			check_reload()
			if not world._npc_at(world.player_pos+prize[2]).is_empty():
				report("item duplicated on restore")
			if not seek(inside.x,inside.y,true):return
		crossing(-d,front,pos.x,pos.y)
		check_reload()

func snow_lock()->void:
	load_start("acuity_lakefront",20,37)
	for x in [20,21]:
		if not seek(x,37):return
		if not press_step(U):report("missing lake entrance")
		world.tick_walk(1.)
		if world.map_data.id!=current or world.player_pos!=Vector2i(x,37) or game._dialogs.is_empty():
			report("entered early")
		game._close_all_dialogs()
		gates+=1

func legacy_shore()->void:
	if not issues.is_empty():return
	# A save with the badge but no lake event can leave the old phase.
	for x in [14,15]:
		load_start("lake_acuity_low_water",x,50)
		check_reload()
		crossing(D,"acuity_lakefront",x+6,37)
		check_reload()
		if not issues.is_empty():return
	game._open_bag()
	game._use_bag_item("地区转移器")
	var atlas=game.menu_layer.get_child(-1)
	for label in ["神奥","出发前往神奥"]:
		var seen:=false
		for button in atlas.find_children("*","Button",true,false):
			if button.is_visible_in_tree() and button.text.strip_edges()==label and not button.disabled:
				button.pressed.emit()
				seen=true
				break
		if not seen:report("missing "+label);return
	current=world.map_data.id
	if current!="sinnoh_twinleaf" or game._flags().get("s_verity_mars",false) or game._bag_count("地区转移器")!=1:
		report("legacy return to Twinleaf")
	check_reload()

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
	var members:=load("res://core/party.gd")
	game.save_data.party=members.compact([members.make(395,79,[57,127,432])])
	game.save_data.js_repel=1500
	game._flags().merge(load("res://core/platinum_door_audit.gd").completed_field(),true)
	game._flags().s_surf=true
	# Isolate each trigger with all other prerequisites in place.
	for v in [["verity","lake_verity_low_water","s_valor_saturn",Vector2i(48,43),Vector2i(46,54),U,[25,53,D,"TM38"]],
			["valor","lake_valor_drained","s_giratina",Vector2i(45,24),Vector2i(52,10),L,[53,45,D,"TM25"]],
			["acuity","lake_acuity_low_water","s_verity_mars",Vector2i(20,37),Vector2i(14,50),U,[38,9,U,"TM14"]]]:
		if not issues.is_empty():break
		if v[0]=="acuity":
			game._flags().erase("s_badge_7")
			snow_lock()
			game._flags().s_badge_7=true
			game._flags().erase(v[2])
			snow_lock()
			legacy_shore()
		else:
			game._flags().erase(v[2])
			bank(v[0],v[1],v[3],v[4],v[5],[])
		game._flags()[v[2]]=true
		bank(v[0],v[0],v[3],v[4],v[5],v[6])
	if [gates,finds,resumes,transitions]!=[4,3,28,22] or afloat==0:report("incomplete")
	print("SINNOH LAKES ","PASS" if issues.is_empty() else "FAIL"," items=",finds," reloads=",resumes," transfers=",transitions," locks=",gates," steps=",steps," surf=",afloat," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
