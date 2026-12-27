extends "res://tools/test_unova_highlands.gd"
## Use each till from the public aisle and press visible Buy and Back
## buttons. Keep the same bag and money when the second chapter starts.
var purchases:=0
var duplicates:=0
var hidden:=0

func buy(x:int,y:int,key:String,face:String="up",over_counter:bool=true)->void:
	if not seek(x,y):return
	world.facing=face
	if world.is_counter(world.player_pos+world._dir_vec())!=over_counter:
		report("unexpected desk at "+str(world.player_pos));return
	game._on_action()
	var panel
	for child in game.menu_layer.get_children():
		if child.get_script()==load("res://scenes/shop_ui.gd") and not child.is_queued_for_deletion():panel=child
	if not panel:
		report("no shop from aisle "+str(world.player_pos)+" "+str(world.last_event))
		return
	var model:Dictionary={}
	for good in panel.goods:
		if good.get("unova_item","")==key:model=good
		if good.get("unova_item","")=="TM15" and era=="b2" and not good.get("owned",false):report("forgot first purchase")
	if model.is_empty():report("missing "+key);return
	var before:int=game.save_data.money
	var old:int=game._bag_count(model.name)
	var index:int=panel.rows.get_children().find_custom(func(n):return n is Button and n.get_meta("offer",-1)==panel.goods.find(model) and n.accessibility_name.begins_with(model.name+"，"))
	if index<0:report("missing label "+key);return
	var button:Button=panel.rows.get_child(index)
	if button.disabled or not button.is_visible_in_tree():report("disabled "+key);return
	button.pressed.emit()
	if not panel.overlay or game.save_data.money!=before or game._bag_count(model.name)!=old:report("unconfirmed purchase");return
	if model.has("owned") and panel.limit!=1:report("machine limit");return
	panel.purchase.pressed.emit()
	if game._bag_count(model.name)!=old+1 or game.save_data.money!=before-int(model.price):report("purchase "+key);return
	if model.has("owned"):
		var check:Button=panel.rows.get_child(index)
		if not check.disabled or check.text!="已拥有":report("repeat button "+key);return
		# A second tap in the old frame must also be harmless.
		button.pressed.emit()
		if game.save_data.money!=before-int(model.price):report("charged twice");return
		duplicates+=1
	purchases+=1
	for n in panel.find_children("*","Button",true,false):
		if n.text=="返回":n.pressed.emit()
	if game.panel_open!=0:report("back")
	resume()
	if game._bag_count(model.name)!=old+1 or game.save_data.money!=before-int(model.price):report("lost after reload")

func buried(x:int,y:int,face:String)->void:
	if not seek(x,y):return
	world.facing=face
	var item:Dictionary=world.object_at(world.player_pos+world._dir_vec())
	if item.get("kind","")!="unova_hidden":report("hidden item "+str(item));return
	act(face)
	if not game._flags().get(item.flag,false):report("could not pick up "+str(item));return
	hidden+=1

func tour(period:String)->void:
	era=period
	var late:=era=="b2"
	game._flags().merge({"u1_started":true,"u1_badge_5":true,"u1_surf":true,"u1_light_stone":true,
		"u1_ghetsis":late,"u2_started":late,"u2_zinzolin":late,"u2_champion":late},true)
	db.set_unova_era(era)
	load_walk(zone(349),Vector2i(9,7))
	seek(13,7)
	leave(Vector2i.RIGHT,"9",16,15)
	read_at(20,13,"up")
	if late:
		take_loot(22,10)
		take_loot(28,17)
	else:buried(39,15,"up")
	read_at(35,11,"up")
	seek(37,8)
	leave(Vector2i.UP,zone(350),14,27)
	read_at(20,25,"up")
	read_at(15,22,"up")
	buy(7,14,"POTION")
	buy(9,10,"POKE_BALL")
	buy(7,3,"PROTEIN")
	buy(9,3,"X_SPEED")
	read_at(15,7,"up")
	await field_view(era+"-counters")
	buy(21,10,"TM68" if late else "TM15")
	seek(23,12)
	leave(Vector2i.DOWN,zone(351),5,8)
	read_at(6,3,"up")
	await field_view(era+"-warehouse")
	take_loot(11,2)
	resume()
	seek(7,8)
	leave(Vector2i.DOWN,zone(350),23,12)
	seek(16,27)
	leave(Vector2i.DOWN,"9",37,8)
	read_at(48,16,"down")
	if late:
		take_loot(53,25)
		take_loot(22,21)
		take_loot(24,27)
		buried(36,28,"right")
		if not world.warp_at(Vector2i(26,25)).is_empty():report("unused cave")
	else:
		take_loot(27,22)
		take_loot(37,28)
		buried(22,20,"down")
		if not seek(26,27):return
		if world._npc_at(Vector2i(26,26)).get("name","")!="黑带" or world.step(Vector2i.UP):report("unguarded cave")
		else:denied+=1
		game._flags().u1_ghetsis=true
		world.refresh_story_actors(game._flags())
		seek(26,26)
		leave(Vector2i.UP,zone(352),12,24)
		leave(Vector2i.DOWN,"9",26,27)
	if not seek(56,14):return
	leave(Vector2i.RIGHT,zone(131),2,4)
	leave(Vector2i.LEFT,"9",56,14)
	seek(16,15)
	leave(Vector2i.LEFT,zone(349),13,7)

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
	game.save_data.money=500000
	world=game.world
	await tour("bw")
	if issues.is_empty():await tour("b2")
	Save.clear_test_slot()
	if purchases!=10 or gathered!=9 or hidden!=3 or denied!=1 or signs!=14 or duplicates!=2 or restores!=12 or transitions!=18:report("incomplete")
	print("UNOVA MALL ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," transitions=",transitions,
		" pickups=",gathered," hidden=",hidden," purchases=",purchases," duplicates=",duplicates," denied=",denied,
		" signs=",signs," saves=",restores)
	quit(0 if issues.is_empty() else 1)
