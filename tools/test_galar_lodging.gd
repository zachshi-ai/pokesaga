extends "res://tools/galar_visit.gd"
const Field=preload("res://core/emerald_field.gd")
const INTRO={"g_started":true,"g_version":"sword","g_starter":813}
var greetings:=0
var witnesses:=0
var guest_rooms:=0
var previous:=0
var front_desk:=0
var views_seen:=0
var tickets:=0
var readouts:=0

func past(x:int,y:int)->void:
	if world.street_landing(Vector2i(x,y),false)!=world.player_pos:issue("old guest landing")
	previous+=1

func panorama(key:String)->void:
	for i in 3:await process_frame
	for layer in world.get_children():
		if not layer is Field or layer.is_queued_for_deletion():continue
		for prop in layer.animated:
			if not prop.texture.resource_path.contains(key):continue
			var seen:={}
			for n in 132:
				await process_frame
				seen[prop.texture.resource_path]=true
			if seen.size()!=16:issue("window "+key+str(seen.size()))
			else:views_seen+=seen.size()
			return
	issue("missing view "+key)

func heal(x:int,y:int)->bool:
	if not walk(Vector2i(x,y)):return false
	var lead:Dictionary=game.save_data.party[0]
	lead.hp=1
	for accept in [false,true]:
		game._on_action()
		if not str(game._last_dialog_lines()).contains("免费休息") or game._in_pokemon_center():issue("reception");return false
		game._dialogs[-1].answered.emit(accept)
		game._close_all_dialogs()
		if lead.hp!=(lead.max_hp if accept else 1):issue("healing");return false
	front_desk+=1
	return true

func talk(role:String,what:String)->bool:
	for n in world.npcs:
		if n.get("role","")!=role:continue
		if not face(vec(n.at),"role",role):return false
		game._on_action()
		var out:=str(game._last_dialog_lines())
		if not out.contains(what):issue("line "+str([role,out]));return false
		game._close_all_dialogs()
		greetings+=1
		return true
	issue("missing "+role)
	return false

func detective()->void:
	var start:int=game._bag_count("广角镜")
	if not read_at(9,8,"侦探") or not talk("venue_skwovet","腮帮"):return
	if not talk("venue_suspect_0","还在") or game._flags().get("g_ionia_guest_0",false):issue("entry order");return
	if not talk("venue_detective","不见了"):return
	if not read_at(10,4,"0 / 3") or not talk("venue_suspect_2","窗户"):return
	if not read_at(3,6,"1 / 3"):return
	if not talk("venue_suspect_2","窗户") or not talk("venue_suspect_0","还在"):return
	if not walk(Vector2i(9,8)) or not store_here():return
	await photo("case")
	if not read_at(9,8,"2 / 3") or not talk("venue_skwovet","腮帮"):return
	if game._bag_count("广角镜")!=start:issue("early lens");return
	if not talk("venue_suspect_1","床边") or not read_at(9,8,"三份证词"):return
	witnesses=3
	if not talk("venue_skwovet","广角镜") or not store_here():return
	if not talk("venue_skwovet","爪子") or not talk("venue_detective","结案"):return
	if not read_at(10,4,"查清") or not read_at(3,6,"床单") or not read_at(9,8,"还给"):return
	if game._bag_count("广角镜")!=start+1 or not game._flags().get("g_ionia_solved",false):issue("payout");return
	for o in game.bag_items:
		if o.name=="广角镜" and o.held=="WIDE_LENS":tickets+=1

func guest(mid:String)->void:
	past(5,8)
	var guest:Dictionary=world.map_data.npcs[0]
	if not face(vec(guest.at),"name",guest.name):return
	guest_rooms+=1
	if mid.ends_with("east_guest_2"):
		await detective()
		return
	if mid.ends_with("east_guest_1") or mid.ends_with("west_guest_4"):
		if not read_at(8,4,"英雄之浴"):return
		await panorama("spa_view")
	elif mid.ends_with("east_guest_3") or mid.ends_with("east_guest_4"):
		var main=load("res://core/galar_hotel_cafes.gd")
		var gift:String=main.SCREECH if mid.ends_with("3") else main.TEARS
		for _j in 2:
			if not talk(guest.role,gift):return
		if game._bag_count(gift)!=1:issue("duplicate TM");return
		tickets+=1
	elif mid.ends_with("west_guest_1"):
		if not talk(guest.role,"不晃") or not talk(guest.role,"还差"):return
		tickets+=1
	if not store_here():return
	await photo(mid)

func wing(east:bool)->void:
	var lobby:="galar_circhester_hotel1_room" if east else "galar_circhester_hotel_room"
	var level:="galar_ionia_"+("east" if east else "west")
	var title:="东馆" if east else "西馆"
	enter("galar_circhester",INTRO)
	if not door(lobby,Vector2i.UP):return
	past(6,9)
	if not heal(11,7) or not read_at(7,10,title):return
	if not store_here():return
	await photo(lobby)
	if not door(level,Vector2i.UP):return
	past(12,7)
	if not read_at(12,4,title) or not store_here():return
	if not walk(Vector2i(12,6)):return
	await photo(level)
	readouts+=2
	for i in range(1,5):
		var mid:=level+"_guest_"+str(i)
		if not door(mid,Vector2i.UP):return
		await guest(mid)
		if problems:return
		if not door(level,Vector2i.DOWN):return
		past([3,8,16,21][i-1],4)
	if not door(lobby,Vector2i.DOWN):return
	past(5,4)
	if not east:
		if not read_at(15,11,"牛排之家"):return
		scene({"g_badge_6":true})
		if not door("circhester_grill",Vector2i.UP) or not door(lobby,Vector2i.DOWN):return
		past(7,3)
	door("circhester",Vector2i.DOWN)

func reception()->void:
	enter("galar_motostoke",INTRO)
	if not door("motostoke_inn",Vector2i.UP):return
	past(11,15)
	clear_at(6,6)
	clear_at(15,7)
	scene({"g_registration":true})
	if not face(Vector2i(6,6),"role","g_hero") or not face(Vector2i(4,7),"name","赫普"):return
	if not read_at(5,5,"爪印") or not walk(Vector2i(5,7)):return
	await photo("memorial")
	scene({"g_hero":true})
	clear_at(6,6)
	clear_at(4,7)
	for record in [["g_yell_one",15,7],["g_yell_two",15,7],["g_yell_pair",13,8],["g_marnie",15,7],
			["g_inn_marnie",13,8],["g_gym_3_ready",16,6]]:
		var key:String=record[0]
		if key=="g_inn_marnie":scene({"g_mine_kabu":true})
		if not face(Vector2i(record[1],record[2]),"role",key):return
		if not walk(Vector2i(14,9)):return
		await photo(key)
		scene({key:true})
	for at in [Vector2i(13,8),Vector2i(15,7),Vector2i(16,6),Vector2i(14,7),Vector2i(11,9),Vector2i(17,8)]:
		clear_at(at.x,at.y)
	if not heal(15,6) or not store_here() or not door("motostoke",Vector2i.DOWN):return
	enter("galar_wyndon",INTRO)
	if not door("wyndon_hotel_room",Vector2i.UP):return
	past(6,9)
	clear_at(6,5)
	scene({"g_semi_hop":true})
	if not face(Vector2i(6,5),"role","g_missing_leon") or not face(Vector2i(4,6),"name","赫普") or not face(Vector2i(9,6),"name","玛俐"):return
	if not walk(Vector2i(6,6)):return
	await panorama("skyline_view")
	await photo("missing")
	scene({"g_missing_leon":true})
	clear_at(6,5)
	clear_at(4,6)
	clear_at(9,6)
	if not heal(16,7) or not store_here():return
	door("wyndon",Vector2i.DOWN)

func run()->void:
	await begin("galar")
	game.save_data.party=[load("res://core/party.gd").make(813,22,[33])]
	await wing(true)
	if not problems:await wing(false)
	if not problems:await reception()
	if previous!=25 or views_seen!=48 or guest_rooms!=8 or tickets!=4 or readouts!=4 or saved!=15 or front_desk!=4 or transitions!=30:
		issue("coverage")
	print("GALAR LODGING ","PASS" if not problems else "FAIL"," steps=",steps," trips=",transitions," rooms=",guest_rooms," cast=",casts," retired=",retired,
		" dialogues=",greetings," witnesses=",witnesses," gifts=",tickets," views=",views_seen," old=",previous," saves=",saved," rest=",front_desk)
	await done()
