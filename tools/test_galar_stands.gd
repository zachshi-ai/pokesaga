extends "res://tools/galar_visit.gd"
const Field=preload("res://core/emerald_field.gd")
const BASE={"g_started":true,"g_starter":813,"g_band":true,"g_leon_card":true}
var notes:=0
var phases:=0
var lights:=0
var guests:=0
var checks:=0
var refused:=0

func page(pt:Vector2i,msg:String,bearing:="up")->bool:
	if not read_at(pt.x,pt.y,msg,bearing):return false
	notes+=1
	return true

func figures(role:String,total:int)->void:
	var unique:={}
	var count:=0
	for n in world.npcs:
		if not str(n.get("role","")).begins_with(role):continue
		var pos:=vec(n.at)
		if unique.has(pos) or world.map_data.tiles[pos.y][pos.x]!=0:issue("cast "+str(n))
		unique[pos]=true
		count+=1
	if count!=total:issue(role+" expected "+str(total)+" found "+str(count))
	if total>0:guests+=count
	else:retired+=1

func bulb(name:String,num:int)->void:
	for i in 4:await process_frame
	for f in world.get_children():
		if not f is Field or f.is_queued_for_deletion():continue
		for v in f.animated:
			if not v.texture.resource_path.contains(name):continue
			var frames:={}
			for j in 75:
				await process_frame
				frames[v.texture.resource_path]=true
			if frames.size()!=num:issue(name+" animation "+str(frames.size()))
			else:lights+=num
			return
	issue("missing "+name)

func check_gate(mid:String,locked:bool)->bool:
	var target:Dictionary={}
	for w in world.map_data.warps:
		if w.to.map==mid:
			target=w.to
			break
	if target.is_empty():issue("missing gate "+mid);return false
	if load("res://core/galar_campaign.gd").gate(target,game._flags()).is_empty()==locked:
		issue("gate "+mid);return false
	checks+=1
	if locked:refused+=1
	return true

func ceremony(ver:String)->void:
	game._flags().clear()
	enter("galar_motostoke",BASE.merged({"g_version":ver}))
	if not door("motostoke_stadium",Vector2i.UP):return
	if not page(Vector2i(7,17),"推荐信"):return
	figures("g_registration",3)
	if not walk(Vector2i(10,18)):return
	world.facing="up"
	world.step_interact()
	if world.last_npc.get("role")!="g_registration":issue("counter");return
	if ver=="sword":await photo("registration")
	scene({"g_registration":true})
	figures("g_registration",0)
	if not page(Vector2i(7,17),"含羞苞"):return
	scene({"g_marnie":true})
	if not page(Vector2i(7,17),"洛兹"):return
	if not walk(Vector2i(15,9)):return
	figures("g_ceremony",11)
	for pair in [[9,6,"彩豆","欧尼奥"],[19,6,"玛瓜","美蓉"]]:
		var label:String=pair[3 if ver=="shield" else 2]
		if world._npc_at(Vector2i(pair[0],pair[1])).get("name","")!=label:issue(label)
	if not store_here():return
	await photo("opening-"+ver)
	scene({"g_ceremony":true})
	figures("g_ceremony",0)
	if not page(Vector2i(7,17),"西北角"):return
	if not check_gate("galar_gym_3_mission",true):return
	scene({"g_badge_2":true,"g_gym_3_ready":true})
	if not page(Vector2i(21,18),"卡芜") or not check_gate("galar_gym_3_mission",false):return
	if not door("gym_3_mission",Vector2i.UP):return
	if not door("motostoke_stadium",Vector2i.DOWN):return
	if not door("motostoke",Vector2i.DOWN):return
	phases+=1

func vault()->void:
	game._flags().clear()
	enter("galar_hammerlocke",BASE.merged({"g_badge_3":true,"g_north_bede":true,"g_hammer_rose":true,"g_version":"sword"}))
	if not door("hammerlocke_castle_room",Vector2i.UP):return
	figures("g_vault",2)
	for x in [2,4,6,8]:
		if not page(Vector2i(x,4),"挂毯"):return
	if not walk(Vector2i(7,6)):return
	await photo("vault")
	if not check_gate("galar_energy_plant",true):return
	scene({"g_vault":true,"g_gym_8_ready":true,"g_badge_7":true})
	figures("g_vault",0)
	if not page(Vector2i(23,13),"奇巴纳"):return
	if not door("gym_8_mission",Vector2i.UP):return
	if not door("hammerlocke_castle_room",Vector2i.DOWN):return
	if not page(Vector2i(22,7),"尚未开放"):return
	scene({"g_plant_open":true})
	if not check_gate("galar_energy_plant",false) or not door("energy_plant",Vector2i.UP):return
	figures("g_rose",2)
	if not check_gate("galar_tower_summit",true):return
	if not page(Vector2i(20,20),"过载","down"):return
	if not walk(Vector2i(16,10)):return
	await photo("reactor")
	await bulb("plant0_",8)
	scene({"g_rose":true})
	figures("g_rose",0)
	await bulb("plant1_",8)
	if not check_gate("galar_tower_summit",false) or not door("tower_summit",Vector2i.UP):return
	if not door("energy_plant",Vector2i.DOWN):return
	if not page(Vector2i(12,4),"冷却") or not store_here():return
	if not door("hammerlocke_castle_room",Vector2i.DOWN):return
	scene({"g_lab_theft":true})
	if not check_gate("galar_energy_plant",true):return
	scene({"g_raid_stow":true,"g_raid_fairy":true,"g_raid_circhester":true,"g_raid_hammer":true})
	figures("g_plant_unlock",3)
	if not face(Vector2i(7,7),"role","g_plant_unlock"):return
	scene({"g_plant_unlock":true})
	figures("g_plant_unlock",0)
	if not check_gate("galar_energy_plant",false) or not door("energy_plant",Vector2i.UP):return
	figures("g_royal_plant",2)
	if not page(Vector2i(20,4),"未经授权"):return
	if not door("hammerlocke_castle_room",Vector2i.DOWN) or not door("hammerlocke",Vector2i.DOWN):return
	phases+=1

func cup(ver:String)->void:
	game._flags().clear()
	enter("galar_wyndon",BASE.merged({"g_version":ver,"g_wyndon_arrival":true}))
	if not door("stadium",Vector2i.UP):return
	if world.street_landing(Vector2i(1,8),false)!=world.player_pos:issue("old west gate")
	var board:=Vector2i(19,20)
	if not page(board,"玛俐"):return
	for pair in [["g_semi_marnie","赫普"],["g_semi_hop","酒店"],["g_missing_leon","职员"],
			["g_staff_3","洛兹大厦"],["g_oleana","彼特"],["g_final_bede","露璃娜"],
			["g_final_nessa","彩豆" if ver=="sword" else "欧尼奥"],["g_final_version","奇巴纳"],
			["g_final_raihan","丹帝"],["g_dark_day","微寐森林"],["g_woods_call","英雄的石台"],
			["g_rusted_relic","奥利薇"],["g_plant_open","洛兹"],["g_rose","塔顶"],["g_eternatus_caught","丹帝"]]:
		scene({pair[0]:true})
		figures(pair[0],0)
		if not page(board,pair[1]):return
	if not walk(Vector2i(15,8)):return
	if not store_here():return
	await photo("cup-"+ver)
	if ver=="sword":await bulb("scores9_",8)
	scene({"g_champion":true})
	figures("g_champion",0)
	if ver=="sword":await bulb("cup_",8)
	if not page(board,"小悠"):return
	scene({"dlc_star_invite":true})
	if not page(board,"搭档"):return
	if not face(Vector2i(13,9),"role","dlc_star"):return
	if not door("wyndon",Vector2i.DOWN):return
	phases+=1

func relief()->void:
	game._flags().clear()
	enter("galar_turffield_pitch",BASE.merged({"g_version":"sword","g_gym_mission":true}))
	figures("galar_milo",1)
	scene({"g_badge_1":true})
	figures("galar_milo",0)
	scene({"g_lab_alarm":true})
	figures("g_raid_grass",3)
	if world.npcs.filter(func(n):return n.name=="亚洛").size()!=1:issue("duplicate leader")
	if not face(Vector2i(12,12),"role","g_raid_grass"):return
	scene({"g_raid_grass":true})
	figures("g_raid_grass",0)
	phases+=1

func run()->void:
	await begin("galar")
	for v in ["sword","shield"]:
		await ceremony(v)
		if not problems:await cup(v)
		if problems:break
	if not problems:await vault()
	if not problems:relief()
	if phases!=6 or lights!=32 or saved!=5 or refused!=5 or checks!=10:issue("coverage")
	print("GALAR STANDS ","PASS" if not problems else "FAIL"," phases=",phases," steps=",steps," exits=",transitions,
		" notes=",notes," cast=",guests," retired=",retired," saves=",saved," lights=",lights," gates=",checks," denied=",refused," problems=",problems)
	await done()
