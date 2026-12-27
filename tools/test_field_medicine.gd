extends "res://tools/field_visit.gd"
## Exercise the actual inventory rows and the twelfth party member, including
## the stack created by the Kalos letter gift before the first gym.
var uses := 0
var reloads := 0
var refused := 0

func select_dose(label:String, index:int, cancel:=false)->void:
	game._open_bag()
	await process_frame
	var ui=game._bag_ui
	var n:=0
	for row in ui.row_box.get_children():
		if row.is_queued_for_deletion() or not row is Button: continue
		for l in row.get_children():
			if l is Label and l.text==label:
				row.pressed.emit()
				n+=1
	if n!=1 or game.panel_open!=2:
		issue("no target picker "+str([label,n,game.panel_open]))
		return
	await process_frame
	var menu=game.menu_layer.get_child(-1)
	var targets=menu.find_children("*","Button",true,false)
	if targets.size()!=13 or not targets[index].text.begins_with(game.save_data.party[index].name+" "):
		issue("party slots "+label)
		return
	menu.get_child(2).ensure_control_visible(targets[index])
	await process_frame
	if cancel:
		await photo("last-slot")
		game._on_back()
	else:
		targets[index].pressed.emit()
	await process_frame
	if not cancel and label=="ＰＰ单项小补剂":
		if game.panel_open!=2:issue("no move selection");return
		var choose=game.menu_layer.get_child(-1).find_children("*","Button",true,false)
		if choose.size()!=3 or not choose[0].text.contains("PP"):issue("missing PP amounts");return
		choose[0].pressed.emit()
		await process_frame
	if game.panel_open!=1:issue("target did not close")
	ui.handle_back()
	await process_frame

func reload_file()->void:
	if not game._persist():
		issue("save")
		return
	game._restore_from_save()
	await process_frame
	game._close_all_dialogs()
	reloads+=1

func doses()->void:
	game.save_data.party=[]
	for i in 12:
		var mon: Dictionary=load("res://core/party.gd").make(i+1,50,[33,85])
		mon.hp=3
		game.save_data.party.append(mon)
	game.bag_items=[{"name":"伤药","count":1,"category":"medicine"}]
	await select_dose("伤药",11,true)
	if game._bag_count("伤药")!=1 or game.save_data.party[11].hp!=3:issue("cancel used dose")
	await select_dose("伤药",11)
	if game._bag_count("伤药") or game.save_data.party[11].hp!=23:issue("old label")
	uses+=1
	for j in 11:
		if game.save_data.party[j].hp!=3:issue("wrong member")
	game.bag_items=[{"name":"伤药","count":1,"category":"medicine"},{"name":"伤药","count":2,"category":"heal"}]
	await reload_file()
	game._give_item("伤药",1,"medicine")
	game._give_bag_item("伤药","heal")
	if game._bag_count("伤药")!=5:issue("old & new quantities");return
	await photo("before")
	for j in [0,4,11]:
		await select_dose("伤药",j)
		uses+=1
	await reload_file()
	if game._bag_count("伤药")!=2 or game.save_data.party[11].hp!=43 or game.save_data.party[4].hp!=23:issue("save lost use")
	var mon: Dictionary=game.save_data.party[1]
	mon.status="brn"
	game._give_item("解麻药",1,"medicine")
	await select_dose("解麻药",1)
	if mon.get("status","")!="brn" or mon.hp!=3 or game._bag_count("解麻药")!=1:issue("treated wrong ailment")
	refused+=1
	mon.status="par"
	await select_dose("解麻药",1)
	if mon.has("status") or mon.hp!=3 or game._bag_count("解麻药")!=0:issue("paralysis")
	uses+=1
	mon.pp_bonus={"33":3}
	var top:=int(db.move_of(33).pp)+3
	mon.pp=[top-1,1]
	for med in ["ＰＰ单项小补剂","PP 多项全补剂"]:
		game._give_item(med,1,"medicine")
		await select_dose(med,1)
		if mon.pp[0]!=top or mon.pp[1]!=(1 if med.begins_with("Ｐ") else int(db.move_of(85).pp)) or game._bag_count(med):
			issue("bonus or field spelling "+med)
		uses+=1
	mon.hp=0
	await select_dose("伤药",1)
	if game._bag_count("伤药")!=2 or mon.hp:issue("fainted")
	refused+=1
	game._give_item("活力碎片",1,"medicine")
	await select_dose("活力碎片",1)
	if mon.hp!=int(mon.max_hp/2) or game._bag_count("活力碎片"):issue("revive")
	uses+=1
	await reload_file()
	if game.save_data.party[1].hp!=mon.hp or game.save_data.party[1].pp[0]!=top:issue("reload")

func run()->void:
	await begin("kalos","x")
	await doses()
	if uses!=8 or reloads!=3 or refused!=2:issue("coverage")
	print("FIELD MEDICINE ","PASS" if problems.is_empty() else "FAIL"," slots=12 uses=",uses,
		" reloads=",reloads," refused=",refused," errors=",problems.size())
	await done()
