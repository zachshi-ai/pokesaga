extends "res://tools/galar_visit.gd"
## Exercise the 20 directed station pairs via the ticket-window buttons.
const Rail=preload("res://core/galar_rail.gd")
const EARLY={"g_started":true,"g_version":"sword","g_starter":813,"g_band":true}
const FULL={"g_train":true,"g_leon_card":true,"g_badge_1":true,"g_wild_area":true,
	"g_north_bede":true,"g_hammer_rose":true,"g_train_wyndon":true,"g_wyndon_arrival":true,"dlc_pass":true}
var rides:=0
var cancelled:=0
var gates:=0
var former:=0
var signs_read:=0
var express:=0

func counter()->bool:
	var tile:=vec(world.map_data.ticket_window)
	if not walk(tile+Vector2i.DOWN):return false
	world.step_interact()
	if not world.last_npc.get("rail_tickets",false):issue("window");return false
	game._on_action()
	return true

func check_stops(here:String,f:Dictionary,n:int)->void:
	var actual:=Rail.stops(here,f)
	if actual.size()!=n or here in actual:issue("early train "+str(actual))
	else:gates+=1

func green()->void:
	var here:="galar_wedgehurst_station_room"
	game._flags().clear()
	enter(here,EARLY)
	if not face(Vector2i(4,6),"role","g_train") or not face(Vector2i(2,6),"name","妈妈"):return
	check_stops(here,world.taken,0)
	if not counter():return
	if not str(game._last_dialog_lines()).contains("赫普"):issue("boarding");return
	game._close_all_dialogs()
	scene({"g_train":true})
	clear_at(2,6)
	clear_at(4,6)
	if not face(Vector2i(3,8),"role","dlc_pass"):return
	check_stops(here,world.taken,1)
	scene({"dlc_pass":true})
	if not face(Vector2i(3,8),"role","dlc_station"):return
	if not walk(Vector2i(4,9)):return
	await photo("pass")
	scene({"g_wild_area":true,"g_badge_1":true,"g_north_bede":true,"g_train_wyndon":true})
	check_stops(here,world.taken,1)
	for k in ["g_leon_card","g_hammer_rose","g_wyndon_arrival"]:
		scene({k:true})
		check_stops(here,world.taken,["g_leon_card","g_hammer_rose","g_wyndon_arrival"].find(k)+2)
	for k in ["g_wild_area","g_north_bede","g_train_wyndon"]:
		check_stops(here,world.taken.merged({k:false},true),3)
	enter("galar_hammerlocke_station_room",{"g_version":"shield","g_train_wyndon":false,"g_professor_sonia":true})
	if not face(Vector2i(5,7),"role","g_train_wyndon") or not face(Vector2i(3,8),"name","奇巴纳"):return
	scene({"g_train_wyndon":true})
	clear_at(5,7)
	clear_at(3,8)

func ride(mid:String)->void:
	var m:Dictionary=db.load_map("galar",mid)
	var prefix:String=m.warps[0].to.map
	enter(prefix,EARLY.merged(FULL))
	var short:=mid.trim_prefix("galar_")
	if not door(short,Vector2i.UP):return
	if world.street_landing(Vector2i(4,12),false)!=vec(m.spawn):issue("old door");return
	former+=1
	if not walk(vec(m.platform)):return
	await photo(short)
	if not store_here():return
	for o in m.objects:
		if o.get("station_board",false):
			var a:=vec(o.at)
			if not read_at(a.x,a.y+1,"开往"):return
			signs_read+=1
	if not counter() or not choose("留在本站"):return
	if world.map_data.id!=mid or game.panel_open:issue("cancel");return
	cancelled+=1
	if not door(prefix.trim_prefix("galar_"),Vector2i.DOWN):return
	for id in Rail.STOPS:
		if id==mid:continue
		enter(mid,{})
		if not counter():return
		if rides==0:await photo("tickets")
		if not choose("开往"+Rail.STOPS[id][0]):return
		current=id
		if world.map_data.id!=id or world.player_pos!=vec(world.map_data.platform) or world.is_blocked(world.player_pos):
			issue("boarding "+str([mid,id,world.map_data.id,world.player_pos,game._last_dialog_lines()]))
			return
		if not walk(vec(world.map_data.spawn)):return
		rides+=1

func key()->void:
	var mid:="galar_wyndon_station_room"
	enter(mid,{})
	if not read_at(20,8,"钥匙"):return
	game._give_item("单轨列车钥匙",1,"key")
	if not read_at(20,8,"钥匙"):return
	for champion in [false,true]:
		scene({"g_staff_3":true,"g_champion":champion})
		var target:="galar_battle_tower" if champion else "galar_rose"
		if not walk(Vector2i(20,8)):return
		game._on_action()
		if not choose("前往"+("对战塔" if champion else "洛兹大厦")):return
		if world.map_data.id!=target:issue("monorail "+target);return
		load("res://core/galar_later.gd").use(game,"单轨列车钥匙")
		if not choose("前往宫门市车站") or world.map_data.id!=mid:issue("return monorail");return
		express+=2

func run()->void:
	await begin("galar")
	await green()
	for id in Rail.STOPS:
		if problems:break
		await ride(id)
	if not problems:key()
	if rides!=20 or former!=5 or saved!=5 or transitions!=10 or signs_read!=10 or gates!=9 or express!=4:issue("coverage")
	print("STATION LOBBIES ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," doors=",transitions,
		" tickets=",rides," cancelled=",cancelled," gates=",gates," saves=",saved," former=",former,
		" signs=",signs_read," actors=",casts," retired=",retired," express=",express)
	await done()
