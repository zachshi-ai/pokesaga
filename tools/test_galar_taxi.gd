extends "res://tools/galar_visit.gd"
## A regional transfer is a separate user tool and remains usable indoors.
const OUTSIDE="1 2 3 4 5 6 7 8 9 10 axewell_west bridge_field dappled dusty giant_cap giant_mirror hammer_hills meetup miloch_north miloch_south outskirts riverbank stony watchtower axew_eye ballonlea circhester circhester_bay hammerlocke hulbury lake_out motostoke wyndon postwick wedgehurst slope spikemuth stow tangle weald turffield weald_altar wild_lake wild_north wild_south"
const EARLY={"g_started":true,"g_version":"sword","g_home":true,"g_train":true,"g_leon_arrives":true,"g_taxi":true,"g_leon_card":true}
var indoors:=0
var destinations:=0
var restrictions:=0
var denied:=0
var devices:=0

func refused(mid:String)->void:
	enter(mid,{})
	game._use_bag_item("飞翔出租车")
	if "户外" not in str(game._last_dialog_lines()):issue("indoor taxi "+mid);return
	game._close_all_dialogs()
	denied+=1
	game._use_bag_item(db.REGION_TRANSFER_ITEM)
	await process_frame
	if game.panel_open!=1 or not game.menu_layer.get_child_count():issue("travel menu");return
	var ui=game.menu_layer.get_child(-1)
	if not ui.has_signal("trip_requested") or not ui.travel:issue("travel denied");return
	ui._finish()
	await process_frame
	devices+=1
	if game.panel_open:issue("devices exit")

func run()->void:
	await begin("galar")
	var items=load("res://core/galar_items.gd")
	var outdoor:=OUTSIDE.split(" ")
	game.save_data.party=[load("res://core/party.gd").make(813,25,[33])]
	for tool in ["飞翔出租车","宝可梦盒"]:game._give_item(tool,1,"key")
	enter("galar_postwick",EARLY)
	game._flags().erase("g_starter")
	game._use_bag_item("宝可梦盒")
	if "第一位伙伴" not in str(game._last_dialog_lines()):issue("starter")
	game._close_all_dialogs()
	scene({"g_starter":813,"g_partner":true})
	for mid in db.load_region("galar").map_ids:
		var m:Dictionary=db.load_map("galar",mid)
		var open:bool=items.outdoors(m)
		if open!=(mid.trim_prefix("galar_") in outdoor):issue("taxi "+mid)
		if open:destinations+=1
		else:indoors+=1
		var locked:bool=mid.begins_with("galar_gym_") or mid in ["galar_turffield_mission","galar_turffield_pitch","galar_battle_tower_field"]
		if locked!=(preload("res://core/region_journey.gd").storage_lock(m,game.save_data)!=""):issue("box "+mid)
		if locked:restrictions+=1
	for place in ["galar_ionia_east_guest_2","galar_ionia_west","galar_seafood","galar_mine2","galar_wyndon_center_south","galar_rose","galar_stadium","galar_circhester_grill"]:
		if not problems:await refused(place)
	if not problems:
		enter("galar_motostoke",{})
		game._use_bag_item("飞翔出租车")
		await process_frame
		for b in game.menu_layer.find_children("*","Button",true,false):
			if b.visible and b.text=="木杆镇":issue("missing permission")
		game._on_back()
		await process_frame
		scene({"g_hop_house":true,"g_wild_area":true})
		game._use_bag_item("飞翔出租车")
		await process_frame
		for b in game.menu_layer.find_children("*","Button",true,false):
			if b.visible and b.text=="草路镇":issue("premature flight")
		await photo("taxi")
		if choose("木杆镇") and world.map_data.id!="galar_wedgehurst":issue("wrong landing")
	if indoors!=118 or destinations!=45 or restrictions!=17 or denied!=8 or devices!=8:issue("coverage")
	print("GALAR TAXI ","PASS" if not problems else "FAIL"," outside=",destinations," enclosed=",indoors," PC locks=",restrictions," refusals=",denied," transfer menus=",devices)
	await done()
