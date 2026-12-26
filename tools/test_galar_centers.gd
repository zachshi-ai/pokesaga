extends "res://tools/field_visit.gd"
## From each street, walk up to the four desks and leave by both door tiles.
var terminals:=0
var advisors:=0
var cured:=0
var stocked:=0
var reloads:=0
var names:={}
var branches:={}
var former:=0
var movesets:=0
var locked:=0
var party

func judge()->void:
	var lead:Dictionary=game.save_data.party[0]
	var old_money:int=game.save_data.money
	var old_scales:int=game._bag_count("心之鳞片")
	var learn=load("res://core/galar_moves.gd")
	if learn.recall_options(lead)!=[45,52,98]:issue("level table "+str(learn.recall_options(lead)));return
	if not choose("回忆招式") or not choose(lead.name):return
	if not choose(db.move_of(52).name):return
	game._close_all_dialogs()
	if int(lead.moves[-1])!=52 or lead.moves.size()!=lead.pp.size() or 52 in learn.recall_options(lead):issue("relearn");return
	if game.save_data.money!=old_money or game._bag_count("心之鳞片")!=old_scales:issue("fee");return
	for answer in ["保留","确认遗忘"]:
		game._on_action()
		if not choose("遗忘招式") or not choose(lead.name) or not choose(db.move_of(52).name) or not choose(answer):return
		if (52 in lead.moves)!=(answer=="保留") or lead.pp.size()!=lead.moves.size():issue("removal");return
		game._close_all_dialogs()
	game._on_action()
	if not choose("遗忘招式") or not choose(lead.name):return
	if not str(game._last_dialog_lines()).contains("留下一项"):issue("last move");return
	game._close_all_dialogs()
	# A traded monster from a different trainer must keep its name.
	lead.ot_id=int(game.save_data.get("js_trainer_id",0))+1
	game._on_action()
	if not choose("评定名字") or not choose(lead.name):return
	if not str(game._last_dialog_lines()).contains("原训练家"):issue("traded partner");return
	game._close_all_dialogs()
	lead.erase("ot_id")
	game._on_action()
	if not choose("回忆招式") or not choose(lead.name) or not choose(db.move_of(98).name):return
	game._close_all_dialogs()
	movesets+=1

func medical()->void:
	if not walk(Vector2i(7,4)):return
	var lead:Dictionary=game.save_data.party[0]
	lead.hp=1
	lead.pp[0]=0
	game._on_action()
	if not game._dialogs.is_empty() and game._dialogs[-1].ask_mode:game._dialogs[-1].answered.emit(true)
	game._close_all_dialogs()
	if int(lead.hp)!=int(lead.max_hp) or int(lead.pp[0])==0:issue("clinic");return
	cured+=1
	if not walk(Vector2i(2,6)):return
	game.save_data.money=2000
	game._on_action()
	await process_frame
	if game.panel_open!=1:issue("mart");return
	var list=game.menu_layer.get_child(-1)
	var offers:=0
	var exit_button
	for btn in list.find_children("*","Button",true,false):
		if str(btn.text).ends_with(" 元"):offers+=1
		if str(btn.text).contains("返回"):exit_button=btn
	if not offers or not exit_button:issue("stock");return
	exit_button.pressed.emit()
	await process_frame
	stocked+=1

func storage()->void:
	if not walk(Vector2i(11,4)):return
	if not world.is_blocked(Vector2i(11,3)):issue("walk through PC")
	if not locked:
		var initial=game._flags().g_starter
		game._flags().erase("g_starter")
		game._on_action()
		if game.panel_open!=1 or not str(game._last_dialog_lines()).contains("第一位伙伴"):issue("starter bypass")
		game._close_all_dialogs()
		game._flags().g_starter=initial
		locked+=1
	game._on_action()
	await process_frame
	if not game.menu_layer.get_child_count():issue("PC");return
	var ui=game.menu_layer.get_child(-1)
	if not ui.get_script() or not ui.get_script().resource_path.ends_with("pc_ui.gd"):issue("terminal");return
	ui.closed.emit()
	ui.queue_free()
	await process_frame
	terminals+=1

func visit(mid:String)->void:
	var room:Dictionary=db.load_map("galar",mid)
	var town:String=room.warps[0].to.map
	branches[town]=true
	var texture:String=room.hoenn_art.scene[0]
	if names.has(texture):issue("shared floor")
	names[texture]=true
	enter(town,{"g_started":true,"g_starter":813,"g_version":"sword"})
	for lap in 2:
		var block:Dictionary
		for w in world.map_data.warps:
			if w.to.map==mid:block=w
		if block.is_empty():issue("missing entrance");return
		if not walk(vec(block.at)+Vector2i.DOWN):return
		if not go_across(Vector2i.UP,mid,vec(room.spawn)):return
		if not lap:
			if world.street_landing(Vector2i(7,7),false)!=vec(room.spawn):issue("old entrance");return
			former+=1
			await medical()
			await storage()
			if problems:return
			var row:Dictionary=world.npcs.filter(func(n):return n.get("galar_move_advisor",false)).front()
			if not walk(vec(row.at)+Vector2i(0,2)):return
			await photo(mid)
			game._on_action()
			if game.panel_open!=1:issue("advisor");return
			advisors+=1
			if not movesets:judge()
			else:game._on_back()
			await process_frame
			if problems:return
			if not game._persist():issue("save");return
			var at:Vector2i=world.player_pos
			game._restore_from_save()
			var m:Dictionary=game.save_data.party[0]
			if world.map_data.id!=mid or world.player_pos!=at or m.moves.map(func(v):return int(v))!=[33,98] or m.pp.size()!=2:issue("reload");return
			reloads+=1
		var door:Dictionary=room.warps[lap]
		if not walk(vec(door.at)+Vector2i.UP):return
		if not go_across(Vector2i.DOWN,town,vec(door.to.at)):return

func run()->void:
	await begin("galar")
	party=load("res://core/party.gd")
	game.save_data.party=[party.make(813,9,[33])]
	for mid in db.load_region("galar").map_ids:
		if "_center_" in mid:await visit(mid)
		if problems:break
	if transitions!=56 or branches.size()!=10 or not movesets or terminals!=14 or cured!=14 or stocked!=14 or advisors!=14 or reloads!=14:issue("coverage")
	print("GALAR CLINICS ","PASS" if problems.is_empty() else "FAIL"," towns=",branches.size()," rooms=",names.size()," steps=",steps,
		" trips=",transitions," entrances=",former," cures=",cured," marts=",stocked," PC=",terminals," advisors=",advisors," saved=",reloads)
	await done()
