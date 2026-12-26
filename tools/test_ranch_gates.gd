extends "res://tools/island_visit.gd"
## Exercise the service from the road via A. No edit of parent/egg
## registers or counters. All incubation steps pass through Boot._move.
var Party
var nursery
var waits:=0
var denied:=0
var relays:=0
var calls:=0
var reloads:=0
var delivered:=0
var crossed:=0
var originals:=[]
const DESK=Vector2i(30,38)
const MID="alola_nursery"

func ledger()->Dictionary:
	return game.save_data.get("regional_nurseries",{}).get(MID,{})

func reopen()->void:
	var pos:Vector2i=world.player_pos
	if not game._persist():issue("save");return
	game._restore_from_save()
	if world.map_data.id!=current or world.player_pos!=pos:issue("resume")
	else:reloads+=1
	travel=flood(PackedByteArray(),{})

func clear()->void:
	game._close_all_dialogs()
	await process_frame

func desk()->bool:
	if not walk(DESK):return false
	game._on_action()
	await process_frame
	if game.panel_open!=1:issue("desk unreachable "+str(game._last_dialog_lines()));return false
	return true

func offer(n:Dictionary)->void:
	if not await desk():return
	if not choose("寄放伙伴　500 元"):return
	await process_frame
	if not choose("%s  Lv.%d"%[n.name,n.level]):return
	await clear()

func deposit()->void:
	if not walk(DESK):return
	await photo("canopy")
	var a:Dictionary=Party.make(722,14,[33,45])
	var b:Dictionary=Party.make(132,22,[144])
	var c:Dictionary=Party.make(133,25,[33])
	a.merge({"name":"树叶","nature":"温和","sex":"female","ot_id":100,"held":"EVERSTONE","tag":938},true)
	b.merge({"name":"小软","ot_id":200,"held":"DESTINY_KNOT","tag":869},true)
	originals=[a.duplicate(true),b.duplicate(true)]
	game.save_data.party=[c]
	game.save_data.money=2400
	await offer(c)
	if ledger().parents.size()!=0 or game.save_data.party.size()!=1 or game.save_data.money!=2400:issue("last battler")
	else:denied+=1
	game.save_data.party=[a,b,c]
	game.save_data.money=499
	if not await desk():return
	if not choose("寄放伙伴　500 元"):return
	await clear()
	if ledger().parents.size()!=0 or game.save_data.party.size()!=3 or game.save_data.money!=499:issue("short price")
	else:denied+=1
	game.save_data.money=2400
	await offer(a)
	await offer(b)
	if ledger().parents.size()!=2 or game.save_data.party.size()!=1 or game.save_data.money!=1400:issue("deposit");return
	reopen()
	if ledger().parents.size()!=2 or world.ranch_layer.occupants.size()!=2:issue("missing parents");return
	if not await desk():return
	await photo("ledger")
	if not choose("查看记录"):return
	await process_frame
	if not str(game._last_dialog_lines()).contains("小软"):issue("record text")
	await clear()

func bell(at:Vector2i,number:int)->void:
	if not walk(at+Vector2i.DOWN):return
	if world.can_enter(at,Vector2i.UP):issue("open pen")
	world.step_interact()
	if not world.last_obj.get("pen_bell",false):issue("wrong sign "+str(world.last_obj));return
	game._on_action()
	if game._dialogs.is_empty():issue("silent bell")
	for i in 180:
		if i%60==0:await process_frame
		world.ranch_layer._process(1./60)
		for n in world.ranch_layer.occupants:
			var cell:=Vector2i(n.position/16.)
			if not world.is_blocked(cell):issue("escaped pen "+str(cell));return
			waits+=1
	var near:Array=world.ranch_layer.occupants.filter(func(n):return n.bell==at and n.arrived)
	if near.size()!=number:issue("occupants "+str([near.size(),number]))
	else:calls+=1
	await clear()
	await photo("pen"+str(at.x)+"-"+str(number))

func circuit()->Array:
	var here:Vector2i=world.player_pos
	var path:Array=[]
	for dest in [Vector2i(42,41),Vector2i(45,33),Vector2i(41,29),Vector2i(19,29),Vector2i(15,41),Vector2i(30,41)]:
		var queue:=[here]
		var prev:={here:null}
		for v in queue:
			if prev.has(dest):break
			for d in DIR:
				var q:Vector2i=v+d
				if prev.has(q) or not world.warp_at(q).is_empty() or not world.can_enter(q,d):continue
				queue.append(q)
				prev[q]=v
		if not prev.has(dest):issue("broken lap "+str(dest));return []
		var leg:=[]
		var node:Vector2i=dest
		while node!=here:
			var u:Vector2i=prev[node]
			leg.push_front(node-u)
			node=u
		path.append_array(leg)
		here=dest
	return path

func lap(path:Array)->void:
	for d in path:
		var target:Vector2i=world.player_pos+d
		game._move(DIR[d])
		world.tick_walk(1.)
		if world.player_pos!=target:issue("walk "+str([target,world.player_pos]));return
		steps+=1
		if not game._dialogs.is_empty():game._close_all_dialogs()
	relays+=1

func request_egg()->void:
	if not await desk():return
	if not choose("领取宝可梦蛋"):return
	await clear()

func incubate()->void:
	if not walk(Vector2i(30,41)):return
	var path:=circuit()
	if path.size()<60:issue("short lap");return
	game.rng.seed=514928
	for i in 100:
		lap(path)
		if ledger().has("egg") or not problems.is_empty():break
	if not ledger().has("egg"):issue("no egg");return
	if int(ledger().egg.mon.species_id)!=722 or ledger().egg.mon.nature!="温和":issue("inheritance");return
	reopen()
	var solo:Array=game.save_data.party.duplicate(true)
	for i in Party.MAX_SIZE-1:game.save_data.party.append(Party.make(133,10,[33]))
	await request_egg()
	if not ledger().has("egg") or game._bag_count(nursery.EGG)>0:issue("full party")
	else:denied+=1
	game.save_data.party=solo
	await request_egg()
	if game._bag_count(nursery.EGG)!=1 or ledger().has("egg"):issue("accept");return
	game._use_bag_item(nursery.EGG)
	if not str(game._last_dialog_lines()).contains("步"):issue("incubation status")
	await clear()
	if not await desk():return
	if not choose("领回树叶　Lv.14"):return
	await clear()
	reopen()
	if not await desk():return
	if not choose("领回小软　Lv.22"):return
	await clear()
	if ledger().parents.size()!=0 or game.save_data.party.size()!=3:issue("return");return
	for m in game.save_data.party:
		if not m.has("tag"):continue
		var old:Dictionary=originals[0] if int(m.tag)==938 else originals[1]
		if m.name!=old.name or int(m.level)!=old.level or m.held!=old.held or str(m.moves.map(func(k):return int(k)))!=str(old.moves):
			issue("changed parent "+str(m.name))
		else:delivered+=1
	if not walk(Vector2i(30,41)):return
	var count:int=game._flags().get("fr_egg_count",0)
	for i in 80:
		lap(path)
		if i==5:reopen()
		if game._bag_count(nursery.EGG)==0 or not problems.is_empty():break
	if game._bag_count(nursery.EGG)!=0 or game.save_data.party.size()!=4 or game._flags().get("fr_egg_count",0)!=count+1:issue("hatch count");return
	var child:Dictionary=game.save_data.party[3]
	if int(child.species_id)!=722 or int(child.level)!=1 or child.nature!="温和" or not child.alola_ivs:issue("offspring");return
	delivered+=1
	reopen()
	if game.save_data.nursery_eggs.size()!=0 or game.save_data.party.size()!=4:issue("duplicate offspring")

func ranch()->void:
	enter("alola_paniola",{"a_started":true,"a_version":"ultra_sun","a_starter":722,"a_paniola_rival":true,"a_water":true})
	if not through("paniola_ranch",Vector2i.RIGHT):return
	await bell(Vector2i(41,63),2)
	await bell(Vector2i(42,31),1)
	if not through("5",Vector2i.UP):return
	if not through("paniola_ranch",Vector2i.DOWN):return
	await bell(Vector2i(66,71),1)
	if not through("6",Vector2i.DOWN):return
	if not through("paniola_ranch",Vector2i.UP):return
	if not through("nursery",Vector2i.UP):return
	await bell(Vector2i(34,27),0)
	await deposit()
	if not problems.is_empty():return
	await bell(Vector2i(34,27),2)
	await incubate()
	if not problems.is_empty():return
	await bell(Vector2i(34,27),0)
	if not through("paniola_ranch",Vector2i.DOWN):return
	await photo("entrance")
	through("paniola",Vector2i.LEFT)

func run()->void:
	await begin("alola","ultra_sun")
	Party=load("res://core/party.gd")
	nursery=load("res://core/regional_nursery.gd")
	await ranch()
	if calls!=6 or denied!=3 or delivered!=3 or reloads<5 or transitions!=8:issue("coverage")
	print("NURSERY ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," laps=",relays," inside=",waits,
		" trips=",transitions," saved=",reloads," denied=",denied," bells=",calls," family=",delivered," failures=",problems.size())
	await done()
