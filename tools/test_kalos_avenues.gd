extends "res://tools/test_kalos_tides.gd"
var samples:=0
var pours:=0
var types:=0
var thrown:=0
var Market

func pairings()->void:
	var names:Array=Orchard.data().berries.keys()
	for a in names:
		for b in names:
			var mix:Dictionary=Market.blend(a,b)
			if not check(not mix.is_empty() and mix==Market.blend(b,a),"asymmetric "+a+" "+b):return
			samples+=1
	for key in [["oran","oran","blue",4],["cheri","leppa","red",8],["chople","pomeg","red",32],
		["pecha","lum","shake",16],["lansat","starf","soda",3],["roseli","enigma","ultra",5],["kee","maranga","reset",0]]:
		var mix:Dictionary=Market.blend(key[0],key[1])
		check(mix.kind==key[2] and mix.amount==key[3],"recipe "+str(key))
	var test_mon:Dictionary=load("res://core/party.gd").make(1,15,[33])
	var old_moves=test_mon.moves.duplicate()
	test_mon.effort={"hp":251,"atk":251,"def":7}
	var limited=Market.blend("cheri","leppa")
	var room:int=Market.available(test_mon,limited)
	if not check(room==1,"effort total"):return
	Market.apply(game,test_mon,limited,room)
	check(Market.available(test_mon,limited)==0 and int(test_mon.effort.atk)==252,"stat cap")
	Market.apply(game,test_mon,Market.blend("kee","maranga"),510)
	check(test_mon.effort.is_empty(),"EV reset")
	Market.apply(game,test_mon,Market.blend("enigma","roseli"),5)
	check(test_mon.level==20 and int(test_mon.species_id)==1 and test_mon.moves==old_moves,"soda changed species")
	test_mon.level=99
	check(Market.available(test_mon,Market.blend("lansat","starf"))==1,"level cap")

func drink_here()->void:
	place(P,162,127)
	way(162,127,U,"zone_122",6,13)
	if not seek(10,8):return
	await shot("juice")
	var label:String=Orchard.label(game,"oran")
	for i in game._bag_count(label):game._consume_item(label)
	Orchard.give(game,"oran",1)
	action("up")
	if not press(label):return
	game._close_all_dialogs()
	if not check(game._bag_count(label)==1 and not game.save_data.has("kalos_juice_days"),"used single"):return
	Orchard.give(game,"oran",1)
	for cancel in [true,false]:
		action("up")
		if not press(label) or not press(label) or not press("01"):return
		if not press("先不喝" if cancel else "给"):return
		game._close_all_dialogs()
		var mon:Dictionary=game.save_data.party[0]
		if not check(game._bag_count(label)==(2 if cancel else 0) and int(mon.get("effort",{}).get("spa",0))==(0 if cancel else 4),"custom charge"):return
		if not cancel:pours+=1
	reload_walk()
	Orchard.give(game,"oran",2)
	action("up")
	if not check(game.panel_open==0 and game._bag_count(label)==2,"repeat blend"):return
	if not seek(5,8):return
	game.save_data.kalos_style=255
	var mon:Dictionary=game.save_data.party[0]
	var old:int=mon.friendship
	for poor in [true,false]:
		game.save_data.money=0 if poor else 90000
		action("up")
		var stock:Array=game.save_data.kalos_juice_stock.items
		if not check(stock.size()==3,"menu"):return
		if poor:await shot("choices")
		if not press("缤纷冰沙") or not press("01") or not press("给"):return
		game._close_all_dialogs()
		if not check(int(mon.friendship)==mini(255,old+(0 if poor else int(stock[0].amount))),"friendship"):return
		if not check(game.save_data.money==(0 if poor else 90000-int(stock[0].price)),"charge"):return
		if not poor:pours+=1
	reload_walk()
	action("up")
	if not check(game.panel_open==0 and game.save_data.kalos_juice_days.size()==2,"repeat after resume"):return
	way(6,13,D,P,162,127)

func ball_shop()->void:
	way(152,120,U,"zone_148",7,14)
	if not seek(5,12):return
	var count:int=game._bag_count("治愈球")+game._bag_count("豪华球")*3
	action("up")
	reload_walk()
	action("up")
	if not check(game._bag_count("治愈球")+game._bag_count("豪华球")*3==count+3,"gift total"):return
	if not seek(7,9):return
	await shot("desk")
	action("up")
	var panel
	for ui in game.menu_layer.get_children():
		if ui.get_script()==load("res://scenes/shop_ui.gd") and not ui.is_queued_for_deletion():panel=ui
	if not check(panel!=null,"no shop panel"):return
	var money:int=game.save_data.money
	var combat=load("res://scenes/battle_ui.gd")
	for i in panel.goods.size():
		var row=panel.goods[i]
		if not check(combat.BALL_BONUS.has(row.name) and row.category=="ball","not throwable"):return
		var before:int=game._bag_count(row.name)
		money-=int(row.price)
		panel._buy(i)
		if not check(game._bag_count(row.name)==before+1 and game.save_data.money==money,"buy "+str(row.name)):return
		types+=1
	if not press("返回"):return
	reload_walk()
	for good in Market.balls():
		if not check(game.bag_items.any(func(it):return it.name==good.name and it.category=="ball"),"lost "+good.name):return
	way(7,14,D,P,152,120)

func throw_stock()->void:
	# Exercise the live battle panel, including the item_used callback and
	# party storage. Fixed RNG and a low-HP common opponent isolate the UI.
	for good in Market.balls():
		if not issues.is_empty():return
		var count:int=game._bag_count(good.name)
		var next:int=game.save_data.party.filter(func(m):return not m.is_empty()).size()
		game._start_wild_battle(10,3)
		var ui=game.active_battle
		if not check(ui!=null,"wild encounter"):return
		ui._process(20.)
		ui.battle.cur_b().hp=1
		ui.battle.cur_b().status="poison"
		ui.battle.rng.seed=3
		ui._on_command_kind("bag")
		var hit:=false
		for button in ui.find_children("*","Button",true,false):
			if button.is_visible_in_tree() and button.text.begins_with(good.name):
				button.pressed.emit()
				hit=true
				break
		if not check(hit and game._bag_count(good.name)==count-1,"throw "+good.name):return
		for i in range(20):
			if ui.is_queued_for_deletion() or not is_instance_valid(game.active_battle):break
			ui._process(20.)
		if not check(game.save_data.party.filter(func(m):return not m.is_empty()).size()==next+1,"catch "+good.name+str([ui.state,ui.battle.winner,next,game.save_data.party.size()])):return
		var caught:Dictionary=game.save_data.party[next]
		if not check(caught.get("capture_ball","")==good.name,"stored ball"):return
		if good.name=="治愈球" and not check(caught.hp==caught.max_hp and caught.status=="","healing"):return
		game._close_all_dialogs()
		await process_frame
		thrown+=1
	reload_walk()
	check(game.save_data.party.filter(func(m):return not m.is_empty()).size()==11,"party reload")

func local_trade()->void:
	Market=load("res://core/kalos_markets.gd")
	pairings()
	await drink_here()
	await ball_shop()
	await throw_stock()

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/kalos_field.gd")
	var args:=OS.get_cmdline_user_args()
	if not args.is_empty() and args[0].is_absolute_path():snapshots=args[0]
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.snd.music_on=false
	game.snd.sfx_on=false
	game.snd.stop_music()
	await preload("regional_start.gd").enter(game,"kalos")
	game._close_all_dialogs()
	world=game.world
	game._flags().merge({"k_starter":656,"k_plant":true,"k_prism":true,"k_rules":true,"k_dressed":true,"k_dex_helpers":true,"k_badge_1":true,"k_badge_2":true,"k_badge_3":true,"k_hm_1":true,"k_hm_3":true,"k_hm_4":true,"k_factory_reward":true,"k_skates":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,15,249])]
	await local_trade()
	check(types==10 and thrown==10 and pours==2 and samples==2401,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS AVENUES ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," berries=",samples," drinks=",pours," balls=",types," throws=",thrown)
	quit(0 if issues.is_empty() else 1)
