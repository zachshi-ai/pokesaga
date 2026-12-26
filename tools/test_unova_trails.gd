extends "res://tools/test_unova_tides.gd"
## Pavement, optional stops, equipment and both sides of each crossing.
var visits:=0
var under:=0
var above:=0
var talks:=0
var gathered:=0

func use_van(kitchen:bool)->void:
	if not seek(45 if kitchen else 39,19 if kitchen else 13):return
	leave(Vector2i.UP,zone(330 if kitchen else 367),4,4)
	if not seek(2,3):return
	world.facing="up"
	game._on_action()
	if game._dialogs.is_empty():report("missing board")
	game._close_all_dialogs()
	if not seek(7,4):return
	world.facing="up"
	if kitchen:
		var berries:int=game._bag_count("橙橙果")
		var juice:int=game._bag_count("树果汁")
		load("res://core/unova_side.gd").give(game,"ORAN_BERRY")
		game._on_action()
		press("留着树果","用一颗橙橙果")
		if game._bag_count("橙橙果")!=berries+1 or game._bag_count("树果汁")!=juice:report("charged on cancel")
		game._on_action()
		press("榨一瓶","用一颗橙橙果")
		game._close_all_dialogs()
		resume()
		if game._bag_count("橙橙果")!=berries or game._bag_count("树果汁")!=juice+1:report("missing juice")
	else:
		var center:Dictionary=game.save_data.get("last_pokemon_center",{}).duplicate(true)
		game.save_data.party[0].hp=1
		game._on_action()
		press("继续赶路","在营车里歇")
		if game.save_data.party[0].hp!=1:report("early heal")
		game._on_action()
		press("和伙伴休息","在营车里歇")
		game._close_all_dialogs()
		resume()
		var mon:Dictionary=game.save_data.party[0]
		if mon.hp!=mon.max_hp or game.save_data.get("last_pokemon_center",{})!=center:report("rest did not work")
	if not seek(4,4):return
	leave(Vector2i.DOWN,"5" if kitchen else "11",45 if kitchen else 39,19 if kitchen else 13)
	visits+=1

func take_loot(x:int,y:int)->void:
	if not seek(x,y,true):return
	var item:Dictionary=world.object_at(world.player_pos)
	if not item.has("unova_item"):report("pickup "+str(world.player_pos));return
	var name:String=load("res://core/unova_side.gd").item_name(item.unova_item)
	var machine:bool=item.unova_item.begins_with("TM") or item.unova_item.begins_with("HM")
	if machine:name=Field.machine_name(game,int(item.unova_item.substr(2)),item.unova_item.begins_with("HM"))
	var before:int=game._bag_count(name)
	var expected:=maxi(1,before) if machine else before+int(item.count)
	act("up")
	if not game._flags().get(item.flag,false) or game._bag_count(name)!=expected:
		report("pickup failed "+str(item));return
	gathered+=1

func overhead(x:int,y:int)->void:
	if not seek(x,y,true):return
	var pt:=Vector2i(x,y)
	if not world.below_deck():report("ended on deck "+str(pt));return
	if world.surfing!=(x<40):report("dry/wet channel");return
	if world.is_blocked(pt) or not world._npc_at(pt).is_empty():report("person overhead")
	var person:int=world.npcs.find_custom(func(row):return vec(row.at)==pt)
	if person>=0:
		if world.actor_level(pt) or world._npc_nodes[person*2+1].visible:
			report("trainer on wrong layer");return
		talks+=1
	resume()
	if not world.below_deck():report("moved to deck")
	if not world._npc_at(pt).is_empty():report("trainer after restore")
	under+=1

func blind_side(x:int,y:int,key:String)->void:
	if not seek(x,y,true):return
	var prior:Variant=game._flags().get(key,null)
	game._flags()[key]=495
	if game.panel_open or not game.cur_story.is_empty() or not world.below_deck():
		report("trainer check conditions")
	elif load("res://core/unova_trainers.gd").challenge(game):
		report("trainer sees through deck")
	else:denied+=1
	if prior==null:game._flags().erase(key)
	else:game._flags()[key]=prior

func edge(x:int,y:int,d:Vector2i)->void:
	if not seek(x,y):return
	resume()
	if world.below_deck() or world.surfing or world.is_water(world.player_pos):
		report("lost upper walkway "+str(world.player_pos));return
	above+=1
	if world.can_step(d) or world.step(d):report("jumped from span "+str(world.player_pos))
	else:denied+=1

func valley(late:bool)->void:
	load_walk(zone(133),Vector2i(14,4))
	leave(Vector2i.RIGHT,"11",7,14)
	take_loot(8,8)
	for x in [28,46]:
		edge(x,13,Vector2i.UP)
		edge(x,17,Vector2i.DOWN)
	use_van(false)
	if not seek(37,20):return
	if world.step(Vector2i.DOWN):report("walking on river");return
	world.facing="down"
	world.toggle_surf()
	world.tick_walk(1.)
	if not world.surfing:report("no surf")
	seek(27,18,true)
	overhead(27,17)
	if not late:blind_side(27,16,"u1_starter")
	edge_water()
	cascade(28,9,7)
	take_loot(36 if late else 35,6)
	take_loot(17,8)
	if not seek(28,7,true):return
	downstream(12)
	overhead(29,15)
	take_loot(12 if late else 15,19)
	if not seek(46,20,true):return
	overhead(44 if late else 45,13 if late else 15)
	if late:blind_side(44,14,"u2_starter")
	take_loot(52 if late else 54,6 if late else 5)
	overhead(47,16)
	if not seek(46,19,true):return
	if not seek(37,19,true):return
	if not seek(54,14):return
	leave(Vector2i.RIGHT,zone(366),2,4)
	leave(Vector2i.LEFT,"11",54,14)
	if not seek(7,14):return
	leave(Vector2i.LEFT,zone(133),14,4)

func edge_water()->void:
	if not seek(26,15,true):return
	if world.step(Vector2i.LEFT):report("departed river through bridge")
	else:denied+=1

func tour(period:String)->void:
	era=period
	var late:=era=="b2"
	game._flags().merge({"u1_started":true,"u1_badge_3":true,"u1_bridge":true,"u1_ghetsis":true,
		"u1_hm_3":true,"u2_started":late,"u2_charles":late,"u2_undella":late,"u2_plasma_park":late,
		"u2_hm_3":late,"u2_champion":late},true)
	db.set_unova_era(era)
	load_walk(zone(91),Vector2i(2,4))
	leave(Vector2i.LEFT,"5",56,21)
	use_van(true)
	seek(32,18)
	seek(10,15)
	if not issues.is_empty():return
	leave(Vector2i.LEFT,"driftveil_bridge",211,44)
	leave(Vector2i.RIGHT,"5",10,15)
	seek(56,21)
	leave(Vector2i.RIGHT,zone(91),2,4)
	valley(late)
	if not issues.is_empty():return
	load_walk(zone(369),Vector2i(14,4))
	leave(Vector2i.RIGHT,"12",8,14)
	take_loot(13,20)
	take_loot(27,5)
	take_loot(58 if late else 57,7)
	seek(53,20)
	seek(63,27)
	seek(24,23)
	seek(8,14)
	leave(Vector2i.LEFT,zone(369),14,4)

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57,127])]
	world=game.world
	tour("bw")
	if issues.is_empty():tour("b2")
	Save.clear_test_slot()
	if visits!=4 or climbs!=2 or under!=8 or talks<3 or gathered!=16 or denied!=16 or restores!=20 or above!=8:
		report("incomplete visit")
	print("UNOVA TRAILS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," transfers=",transitions,
		" trailers=",visits," pickups=",gathered," above=",above," below=",under," trainers=",talks," saves=",restores," climbs=",climbs," refused=",denied)
	quit(0 if issues.is_empty() else 1)
