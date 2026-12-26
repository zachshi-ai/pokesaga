extends "res://tools/test_ranch_gates.gd"
## Separate address books, shared walking clock. Keep the Route 5 gift
## standing apart from the nursery and medicine queues.
const FARM:="galar_5_nursery_room"
const BRIDGE:="galar_bridge_nursery_room"
var rooms:=0
var checks:=0
var old:=0

func ledger()->Dictionary:
	return game.save_data.get("regional_nurseries",{}).get(current,{})

func desk()->bool:
	if not walk(Vector2i(6 if current==FARM else 19,12)):return false
	game._on_action()
	await process_frame
	if game.panel_open!=1 or game._dialogs:issue("reception "+str(game._last_dialog_lines()));return false
	return true

func travel_to(mid:String,way:Vector2i)->bool:
	for w in world.map_data.warps:
		if w.to.map==mid:
			if not walk(vec(w.at)-way):return false
			return go_across(way,mid,vec(w.to.at))
	issue("no entry")
	return false

func arrive(farm:bool)->bool:
	var mid:=FARM if farm else BRIDGE
	enter("galar_5" if farm else "galar_bridge_field",{"g_version":"sword","g_started":true,"g_starter":813})
	if not travel_to(mid,Vector2i.UP):return false
	if world.street_landing(Vector2i(2,7),false)!=world.player_pos:issue("previous door");return false
	old+=1
	return true

func register(farm:bool)->void:
	if not arrive(farm):return
	var at:=Vector2i(18,10) if farm else Vector2i(8,11)
	if farm:
		var gift:=Vector2i(6,5)
		if world._npc_at(gift):issue("early trainer")
		world.taken.g_badge_1=true
		world.refresh_story_actors(world.taken)
		travel=flood(PackedByteArray(),{})
		if not speak(gift,"role","g_toxel"):return
		await photo("breeder")
		world.taken.g_toxel=true
		world.refresh_story_actors(world.taken)
		travel=flood(PackedByteArray(),{})
		if world._npc_at(gift):issue("trainer remained")
		checks+=2
		world.taken.erase("g_starter")
		if not walk(Vector2i(6,12)):return
		game._on_action()
		if not str(game._last_dialog_lines()).contains("领取当地"):issue("foreign team")
		else:denied+=1
		await clear()
		world.taken.g_starter=813
	await bell(at,0)
	var members:Array=game.save_data.party
	var price:int=game.save_data.money
	for tag in (["铜铃","柳叶"] if farm else ["雪蹄","果冻"]):
		var match_name=members.filter(func(m):return m.get("name","")==tag)
		if match_name.size()!=1:issue("parent absent "+tag);return
		await offer(match_name[0])
		if problems:return
	if game.save_data.money!=price-1000 or ledger().parents.size()!=2:issue("price");return
	await bell(at,2)
	reopen()
	if world.ranch_layer.occupants.size()!=2:issue("empty pen")
	if not await desk():return
	if not choose("查看记录"):return
	var notes:=str(game._last_dialog_lines())
	if not notes.contains("铜铃") or not notes.contains("柳叶") or (not farm and not notes.contains("雪蹄")):issue("records "+notes)
	await clear()
	rooms+=1
	travel_to("galar_5" if farm else "galar_bridge_field",Vector2i.DOWN)

func loops()->void:
	if not walk(Vector2i(14,13)):return
	var route:Array=[]
	for d in [Vector2i.LEFT,Vector2i.RIGHT]:
		for i in 9:route.append(d)
	for i in 1200:
		if not game.save_data.get("nursery_eggs",[]).is_empty():
			lap(route)
			if i==30:reopen()
		elif game._bag_count(nursery.EGG)==0 and game.save_data.get("regional_nurseries",{}).values().all(func(state):return state.parents.is_empty() or state.has("egg")):return
		else:lap(route)
		if problems:return
	issue("incubation exceeded ordinary walk")

func collect(farm:bool)->void:
	if not arrive(farm):return
	var expected:="铜铃" if farm else "雪蹄"
	if ledger().parents[0].name!=expected or not ledger().has("egg"):issue("wrong address");return
	var child:Dictionary=ledger().egg.mon
	if int(child.species_id)!=(52 if farm else 77) or str(child.form)!=("" if farm else "PONYTA_GALAR"):
		issue("form "+str([child.species_id,child.form]));return
	await request_egg()
	for i in 2:
		var mon:Dictionary=ledger().parents[0]
		if not await desk() or not choose("领回%s　Lv.%d"%[mon.name,mon.level]):return
		await clear()
		delivered+=1
	if ledger().parents or ledger().has("egg") or world.ranch_layer.occupants:issue("not returned");return
	reopen()
	await bell(Vector2i(18,10) if farm else Vector2i(8,11),0)
	travel_to("galar_5" if farm else "galar_bridge_field",Vector2i.DOWN)

func check_both()->void:
	game.save_data.money=3700
	game.rng.seed=491222
	game.save_data.party=[Party.make(813,20,[33])]
	for row in [[52,"铜铃",140,"EVERSTONE"],[132,"柳叶",213,""],[77,"雪蹄",390,""],[132,"果冻",311,""]]:
		var m:Dictionary=Party.make(row[0],18,[144 if row[0]==132 else 33])
		m.merge({"name":row[1],"ot_id":row[2],"held":row[3],"sex":"female"},true)
		game.save_data.party.append(m)
	for farm in [true,false]:
		await register(farm)
		if problems:return
	if not arrive(false):return
	loops()
	if problems:return
	var count:int=game._flags().get("fr_egg_count",0)
	for farm in [false,true]:
		await collect(farm)
		if problems:return
	if game.save_data.party.size()!=5 or game._bag_count(nursery.EGG)!=2 or int(game.save_data.money)!=1700:issue("contents");return
	if not arrive(true):return
	loops()
	if problems:return
	reopen()
	var offspring:Array=game.save_data.party.filter(func(m):return int(m.level)==1)
	if game._bag_count(nursery.EGG)!=0 or count+2!=game._flags().get("fr_egg_count",0) or offspring.size()!=2:issue("hatch count");return
	if not offspring.any(func(m):return m.form=="PONYTA_GALAR" and m.origin=="桥间空地寄放屋"):issue("origin")
	if not offspring.any(func(m):return int(m.species_id)==52 and m.form=="" and m.origin=="５号道路寄放屋"):issue("everstone")
	delivered+=2

func run()->void:
	await begin("galar")
	Party=load("res://core/party.gd")
	nursery=load("res://core/regional_nursery.gd")
	await check_both()
	if delivered!=6 or calls!=6 or old!=6 or checks!=2 or denied!=1 or rooms!=2 or transitions!=10:issue("coverage")
	print("GALAR NURSERIES ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," trips=",transitions,
		" frames=",waits," rejects=",denied," returned=",delivered," bells=",calls," old=",old," loads=",reloads," cast=",checks)
	await done()
