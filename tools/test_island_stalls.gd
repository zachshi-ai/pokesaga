extends "res://tools/field_visit.gd"
## Walk all seven shopping streets. Buy, reopen, consume and leave by touch and B.
const BLOCKS=["heahea","konikoni","royal","malie","heahea_beach","malie_garden","hauoli"]
const HP={"橙橙果":10,"元气粉":50,"元气根":200,"美味之水":50,"劲爽汽水":60,"柠檬汁":80}
var purchases:=0
var labels:=0
var uses:=0
var empty:=0
var reloads:=0

func try_stock(row:Dictionary)->void:
	var nm:String=row.name
	var old:int=game._bag_count(nm)
	var mon:Dictionary=game.save_data.party[0]
	mon.hp=1
	mon.friendship=90
	if not HP.has(nm):mon.status="paralysis" if nm=="樱子果" else "poison"
	else:mon.erase("status")
	game._use_bag_item(nm)
	await process_frame
	if nm in ["橙橙果","樱子果","桃桃果"]:
		if not choose("现在食用"):return
		await process_frame
	var suffix:="（麻痹）" if nm=="樱子果" else ("（中毒）" if not HP.has(nm) else "")
	if not choose(str(mon.name)+"  1/"+str(int(mon.max_hp))+suffix):return
	await process_frame
	if game._bag_count(nm)!=old-1:issue("not used "+nm);return
	if HP.has(nm):
		if int(mon.hp)!=mini(int(mon.max_hp),1+int(HP[nm])):issue("effect "+nm);return
	elif mon.has("status"):issue("no cure "+nm);return
	if mon.friendship!={"元气粉":85,"元气根":80,"万能粉":85}.get(nm,90):issue("bitter "+nm)
	uses+=1

func pay(n:Dictionary)->void:
	if not walk(vec(n.at)+Vector2i.DOWN):return
	world.step_interact()
	if world.last_npc.get("name","")!=n.name:issue("seller");return
	await photo(current+"-vendor")
	game.save_data.money=0
	game._on_action()
	await process_frame
	if game.panel_open!=1:issue("no panel "+str(game._last_dialog_lines()));return
	var ui=game.menu_layer.get_child(-1)
	if ui.get_script()!=load("res://scenes/market_ui.gd"):issue("wrong shop");return
	for b in ui.rows.find_children("*","Button",true,false):
		if not b.disabled or b.size.y<44:issue("price");return
		empty+=1
	game._on_back()
	await process_frame
	if game.panel_open!=0:issue("B");return
	game.save_data.money=4000
	game._on_action()
	await process_frame
	ui=game.menu_layer.get_child(-1)
	await photo(current+"-stock")
	var bag:Dictionary={}
	var budget:=4000
	for i in [0,0,1,2]:
		var row:Dictionary=n.counter_goods[i]
		var nm:String=row.name
		bag[nm]=game._bag_count(nm)+1
		budget-=int(row.price)
		var offers=ui.rows.find_children("*","Button",true,false)
		if offers.size()!=3 or offers[i].text!="%d 元"%int(row.price):issue("wrong offers");return
		offers[i].pressed.emit()
		if not ui.overlay or game.save_data.money!=budget+int(row.price):issue("early purchase");return
		ui.purchase.pressed.emit()
		await process_frame
		if game._bag_count(nm)!=bag[nm] or game.save_data.money!=budget:
			issue("payment "+nm)
			return
		purchases+=1
	await photo(current+"-paid")
	if not choose("‹ 返回"):return
	await process_frame
	if game.panel_open:issue("leave");return
	var tile:Vector2i=world.player_pos
	game._restore_from_save()
	await process_frame
	if current!=world.map_data.id or world.player_pos!=tile or game.save_data.money!=budget:issue("reload "+str([world.map_data.id,world.player_pos,tile,game.save_data.money,budget]));return
	reloads+=1
	for row in n.counter_goods:
		if game._bag_count(row.name)!=bag[row.name]:issue("stock "+str(row.name));return
		await try_stock(row)

func promenade()->void:
	for area in BLOCKS:
		enter("alola_"+area,{"a_starter":722,"a_rotom":true,"a_olivia":true,"a_malie":true})
		for row in world.objects:
			if not row.has("market"):continue
			if not walk(vec(row.at)+Vector2i.DOWN):return
			game._on_action()
			if not str(game._last_dialog_lines()).contains(str(row.text).left(6)):
				issue("label "+str([row.at,game._last_dialog_lines()]))
				return
			labels+=1
			game._close_all_dialogs()
		for n in world.npcs:
			if n.get("stallholder"):await pay(n)
		if not problems.is_empty():return
		if not walk(vec(world.map_data.spawn)):return

func run()->void:
	await begin("alola","ultra_sun")
	game.save_data.party=[load("res://core/party.gd").make(722,100,[33])]
	await promenade()
	if labels!=26 or uses!=12 or empty!=12 or purchases!=16 or reloads!=4:issue("missing stalls")
	print("STREET MARKET ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," menu cards=",labels,
		" sold=",purchases," spent=",uses," price checks=",empty," reloads=",reloads," errors=",problems.size())
	await done()
