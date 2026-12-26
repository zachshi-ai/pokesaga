extends "res://tools/galar_visit.gd"
const Field=preload("res://core/emerald_field.gd")
var cases:=0
var frames:=0

func tv()->void:
	for layer in world.get_children():
		if not layer is Field or layer.is_queued_for_deletion():continue
		for child in layer.animated:
			if not child.texture.resource_path.contains("postwick_tv"):continue
			var seen:={}
			for j in 100:
				await process_frame
				seen[child.texture.resource_path]=true
			if seen.size()!=12:issue("broadcast "+str(seen.size()))
			frames+=seen.size()
			return
	issue("TV")

func home(v:String)->void:
	var snap:=v=="sword"
	game._flags().clear()
	enter("galar_player_home",{"g_started":true,"g_version":v})
	if world.player_pos!=Vector2i(3,6):issue("TV start");return
	clear_at(13,5)
	if snap:await photo("broadcast")
	await tv()
	if not face(Vector2i(2,5),"name","妈妈") or not face(Vector2i(5,5),"role","g_home"):return
	scene({"g_home":true})
	clear_at(2,5)
	clear_at(5,5)
	if not face(Vector2i(13,5),"name","妈妈"):return
	if not await panel(Vector2i(3,13),"world_atlas","atlas" if snap else ""):return
	if not read_at(12,10,"第一位伙伴"):return
	if not door("postwick",Vector2i.DOWN) or not door("hop_home",Vector2i.UP):return
	if not face(Vector2i(5,4),"role","g_hop_house") or not face(Vector2i(14,7),"name","赫普的妈妈"):return
	if snap:await photo("dinner")
	if not read_at(7,4,"奖杯"):return
	if snap:await photo("cups")
	scene({"g_hop_house":true,"g_starter":813})
	clear_at(5,4)
	if not door("hop_upstairs",Vector2i.UP):return
	if not read_at(6,4,"赫普"):return
	if snap:await photo("notes")
	if not walk(Vector2i(14,9)) or not store_here():return
	if snap:await photo("brothers")
	if not door("hop_home",Vector2i.UP) or not door("postwick",Vector2i.DOWN):return
	scene({"g_mist":true})
	if not door("player_home",Vector2i.UP):return
	if world.player_pos!=Vector2i(6,13):issue("arrival "+str(world.player_pos))
	clear_at(13,5)
	if not face(Vector2i(6,4),"role","g_farewell"):return
	scene({"g_farewell":true})
	clear_at(6,4)
	if not await panel(Vector2i(12,10),"pc_ui"):return
	if not walk(Vector2i(19,5)):return
	game._on_action()
	if not choose("小悠的绿宝石原装"):return
	if not store_here():return
	scene({"g_champion":true})
	clear_at(13,5)
	if not face(Vector2i(5,5),"role","g_master_ball") or not face(Vector2i(3,5),"name","妈妈"):return
	if not walk(Vector2i(4,6)):return
	if snap:await photo("magnolia")
	scene({"g_master_ball":true})
	clear_at(3,5)
	clear_at(5,5)
	if not face(Vector2i(13,5),"name","妈妈"):return
	if not door("postwick",Vector2i.DOWN):return
	enter("galar_wedgehurst",{})
	if not door("wedgehurst_lab_room",Vector2i.UP):return
	if not face(Vector2i(6,5),"role","g_dex") or not face(Vector2i(8,4),"name","丹帝") or not face(Vector2i(7,6),"name","来电汪"):return
	if snap:await photo("sonia")
	scene({"g_dex":true,"g_royal_thieves":true})
	clear_at(8,4)
	if not face(Vector2i(6,6),"role","g_lab_alarm") or not face(Vector2i(4,7),"name","女助手"):return
	if not read_at(17,12,"防震棉"):return
	cases+=1
	scene({"g_lab_alarm":true,"g_raid_water":true,"g_raid_fire":true})
	if not read_at(17,12,"许愿星"):return
	cases+=1
	for p in [[5,7,1],[9,7,2],[5,5,3],[9,5,4]]:
		if not face(Vector2i(p[0],p[1]),"role","g_lab_theft_guest_"+str(p[2])):return
	if not face(Vector2i(7,6),"role","g_lab_theft"):return
	if snap:await photo("twins")
	scene({"g_lab_theft":true})
	clear_at(7,6)
	clear_at(9,5)
	if not read_at(17,12,"碎屑") or not store_here():return
	cases+=1
	if snap:await photo("specimens")
	if not door("wedgehurst",Vector2i.DOWN):return

func run()->void:
	await begin("galar")
	for v in ["sword","shield"]:
		await home(v)
		if problems:break
	if transitions!=18 or saved!=6 or screens!=4 or cases!=6 or frames!=24:issue("coverage")
	print("POSTWICK ","PASS" if problems.is_empty() else "FAIL"," steps=",steps,
		" doors=",transitions," roles=",casts," retired=",retired," frames=",frames," screens=",screens," cases=",cases," saves=",saved)
	await done()
