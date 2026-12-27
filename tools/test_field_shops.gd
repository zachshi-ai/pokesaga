extends "res://tools/field_visit.gd"
## Real buttons, live stock and actor changes in three busy rooms.
var purchases:=0
var counters:=0
var shows:=0
var clear:=0
var seats:=0

func served(x:int,y:int,key:String,name:String)->bool:
	if not stand(x,y):return false
	if not world.is_counter(Vector2i(x,y-1)):issue("no service surface");return false
	world.step_interact()
	if world.last_npc.get(key,"")!=name:
		issue("counter "+str([x,y,name,world.last_npc.get("name","")]))
		return false
	counters+=1
	return true

func shop()->void:
	enter("alola_konikoni_gems",{"a_started":true,"a_starter":722})
	if not served(6,7,"name","店员"):return
	await photo("gem-counter")
	game.save_data.money=6000
	var count:int=game._bag_count("火之石")
	game._on_action()
	await process_frame
	if game.panel_open!=1:issue("shopping panel");return
	await photo("gem-stock")
	if not choose("3000 元"):return
	if game.save_data.money!=6000 or not game.menu_layer.get_child(-1).overlay:issue("pending payment");return
	await photo("gem-order")
	if not choose("确认购买　3000 元"):return
	await process_frame
	if game.save_data.money!=3000 or game._bag_count("火之石")!=count+1:issue("purchase")
	else:purchases+=1
	if not choose("返回"):return
	await process_frame
	if game.panel_open:issue("leave shop")
	if world.is_desk(Vector2i(6,10)):issue("speaking through display")
	if not stand(14,8):return
	world.step_interact()
	if world.last_obj.get("kind","")!="sign":issue("no specimen label")
	else:clear+=1
	await photo("specimens")

func seating()->void:
	var hour:int=load("res://core/alola_field.gd").hour({"a_version":"ultra_sun"})
	var flip:=hour<6 or hour>=18
	enter("alola_hauoli_mall",{"a_olivia":true,"a_credits":true,"a_reverse_world":not flip})
	if not stand(10,11):return
	game._on_action()
	if game._dialogs.is_empty() or game._flags().get("as_bear_show",false):issue("night show")
	game._close_all_dialogs()
	await process_frame
	enter("alola_hauoli_mall",{"a_reverse_world":flip})
	if not served(5,7,"alola_side","hyper"):return
	await photo("training")
	for x in [9,10,11,17,18,19]:
		for y in [11,13]:
			if not stand(x,y):return
			world.step_interact()
			if not world.last_obj.get("audience",false):issue("bench out of reach");return
			world.cam.force_update_scroll()
			await process_frame
			if not views.is_empty():
				var actors:=0
				for n in world.npcs:
					if not str(n.get("alola_side","")).begins_with("bear_actor"):continue
					var at:=Vector2(vec(n.at)*16+Vector2i(8,0))
					var pt:Vector2=world.get_global_transform_with_canvas()*at
					if not root.get_visible_rect().grow(-18.).has_point(pt):issue("stage clipped "+str([x,y,pt]))
					actors+=1
				if actors!=2:issue("incomplete show")
			seats+=1
	if not stand(10,13):return
	await photo("audience")
	game._on_action()
	if not choose("稍后再来"):return
	if game._flags().get("as_bear_show",false):issue("cancel show")
	await process_frame
	game._on_action()
	if not choose("观看"):return
	game._close_all_dialogs()
	await process_frame
	if not game._flags().get("as_bear_show",false):issue("show did not play");return
	travel=flood(PackedByteArray(),{})
	if not stand(13,8):return
	world.step_interact()
	if world.last_npc.get("alola_side","")!="bewear":issue("lost actor")
	else:shows+=1
	await photo("encore")
	if world.is_desk(Vector2i(10,10)):issue("talking through seat")

func dojo()->void:
	enter("armor_dojo",{"dlc_dojo":true,"dlc_mushrooms":true,"dlc_pass":true,"g_started":true,"g_version":"sword"})
	if not served(11,16,"role","dlc_heal"):return
	await photo("dojo-nurse")
	if not served(17,16,"role","dlc_soup"):return
	await photo("soup")
	if not stand(14,10):return
	await photo("dojo")
	var door:Dictionary=db.load_map("armor","armor_fields").warps.filter(func(w):return w.to.map==current).front()
	world.arrive(door.to)
	if world.player_pos!=Vector2i(14,19):issue("wrong entrance")
	if world.street_landing(Vector2i(29,11),false)!=world.player_pos:issue("old mat")
	passage={}
	if not world.step(Vector2i.DOWN):issue("door stuck");return
	world.tick_walk(1.)
	if passage.get("map","")!="armor_fields" or vec(passage.at)!=Vector2i(27,13):issue("wrong field")
	else:transitions+=1

func run()->void:
	await begin("alola","ultra_sun")
	await shop()
	if problems.is_empty():await seating()
	if problems.is_empty():await dojo()
	if seats!=12 or shows!=1 or counters!=4 or purchases!=1 or clear!=1 or transitions!=1:issue("coverage")
	print("FIELD SHOPS ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," counters=",counters,
		" seats=",seats," shows=",shows," purchases=",purchases," return=",transitions," views=",shots," errors=",problems.size())
	await done()
