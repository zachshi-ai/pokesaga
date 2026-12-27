extends "res://tools/island_visit.gd"
## Approach every clinic from the street, queue for each service, walk back out.
var cures:=0
var terminals:=0
var shops:=0
var cups:=0
var saves:=0

func buy(x:int,drink:bool)->void:
	if not walk(Vector2i(x,10)):return
	world.step_interact()
	if not world.last_npc.get("shop",false) or world.last_npc.has("counter_goods")!=drink:issue("wrong shop");return
	game.save_data.money=6000
	var old:int=game._bag_count("美味之水")
	game._on_action()
	await process_frame
	if game.panel_open!=1:issue("shop panel");return
	var shop=game.menu_layer.get_child(-1)
	var exit_button
	var water
	var offers:=0
	for btn in shop.find_children("*","Button",true,false):
		if str(btn.text).contains("200 元"):water=btn
		if str(btn.text).ends_with(" 元"):offers+=1
		if str(btn.text).contains("返回"):exit_button=btn
	if (not exit_button and not drink) or not offers:issue("inventory");return
	if drink:
		if not water or water.size.y<44:issue("no water");return
		if not cups:await photo("order")
		water.pressed.emit()
		if game.save_data.money!=6000 or not shop.overlay:issue("drink payment before confirmation");return
		shop.purchase.pressed.emit()
		if game._bag_count("美味之水")!=old+1 or game.save_data.money!=5800:issue("payment")
		else:cups+=1
	else:shops+=1
	if drink:game._on_back()
	else:exit_button.pressed.emit()
	await process_frame
	if game.panel_open:issue("shop still open")

func visit(town:String)->void:
	var outside:String="lanakila_119" if town=="lanakila" else town
	enter("alola_"+outside,{"a_starter":722,"a_started":true,"a_festival":true})
	if not through("center_"+town,Vector2i.UP):return
	if world.player_pos!=Vector2i(12,19):issue("mat")
	if not walk(Vector2i(10,10)):return
	await photo("counter"+town)
	game.save_data.party[0].hp=1
	game._on_action()
	if not game._dialogs.is_empty() and game._dialogs[-1].ask_mode:game._dialogs[-1].answered.emit(true)
	game._close_all_dialogs()
	if int(game.save_data.party[0].hp)!=int(game.save_data.party[0].max_hp):issue("no cure")
	else:cures+=1
	await buy(5,true)
	if not walk(Vector2i(15,9)):return
	if world.can_enter(Vector2i(15,8),Vector2i.UP):issue("standing on computer")
	game._on_action()
	await process_frame
	if not game.menu_layer.get_child_count():issue("no computer");return
	var ui=game.menu_layer.get_child(-1)
	if not ui.get_script() or not ui.get_script().resource_path.ends_with("pc_ui.gd"):issue("no PC");return
	ui.closed.emit()
	ui.queue_free()
	await process_frame
	terminals+=1
	await buy(19,false)
	if walk(Vector2i(18,15)):await photo("bay"+town)
	if not walk(Vector2i(12,19)):return
	if not game._persist():issue("save");return
	game._restore_from_save()
	if world.map_data.id!=current or world.player_pos!=Vector2i(12,19):issue("restore")
	else:saves+=1
	through(outside,Vector2i.DOWN)

func run()->void:
	await begin("alola","ultra_sun")
	game.save_data.party=[load("res://core/party.gd").make(722,36,[33])]
	for town in ["10","16","2","5","8","hauoli","heahea","hokulani","konikoni","lanakila","malie","paniola","royal","seafolk","tapu"]:
		await visit(town)
		if not problems.is_empty():break
	if transitions!=30 or saves!=15 or cups!=15 or shops!=15 or cures!=15 or terminals!=15:issue("coverage")
	print("ISLAND CARE ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," trips=",transitions,
		" PC=",terminals," cures=",cures," shops=",shops," drinks=",cups," saves=",saves," issues=",problems.size())
	await done()
