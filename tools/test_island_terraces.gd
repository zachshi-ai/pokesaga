extends "res://tools/field_visit.gd"
## From the canyon approach, read both reliefs, approach all four portals,
## then return to the court through the inner arcade.
var reads:=0
var portals:=0
var routes:=0

func check_panel(pos:Vector2i,word:String,tag:String)->void:
	if not walk(pos):return
	var at:=pos+Vector2i.UP
	var o:Dictionary=world.object_at(at)
	if not world.is_blocked(at) or not str(o.get("text","")).contains(word):issue("bad panel");return
	if not tag.is_empty():await photo(tag)
	game._on_action()
	for i in 3:await process_frame
	if not str(game._last_dialog_lines()).contains(word):issue("unreadable "+str(at))
	else:reads+=1
	game._close_all_dialogs()

func gate(front:Vector2i,dir:Vector2i,target:String)->void:
	if not walk(front):return
	var exit:Dictionary=world.warp_at(front+dir)
	if exit.get("to",{}).get("map","")!="alola_"+target:issue("wrong gate "+target)
	else:portals+=1

func court(mid:String,v:String,photos:bool)->void:
	enter(mid,{"a_version":v,"a_started":true,"a_starter":722})
	if not walk(Vector2i(65,160)):return
	for y in [155,145,132,107,94,81,77,74]:
		if not walk(Vector2i(65,y)):return
		if photos and y in [145,74]:await photo(mid+str(y))
	await check_panel(Vector2i(37,57),"西廊",mid+"west" if photos else "")
	gate(Vector2i(29,14),Vector2i.UP,"ultra_deep_sea")
	gate(Vector2i(65,13),Vector2i.UP,"megalopolis")
	gate(Vector2i(101,14),Vector2i.UP,"poni_wormhole")
	await check_panel(Vector2i(93,57),"东廊",mid+"east" if photos else "")
	gate(Vector2i(120,69),Vector2i.RIGHT,"pass_ultra_megalopolis")
	for x in [80,50]:
		if not walk(Vector2i(x,60)):return
		if photos:await photo(mid+"arch"+str(x))
	if walk(Vector2i(65,81)):routes+=1

func run()->void:
	await begin("alola","moon")
	for version in ["sun","moon","ultra_sun","ultra_moon"]:
		for mid in ["alola_altar","alola_moone"]:await court(mid,version,version=="ultra_moon")
	enter("alola_hauoli_marina",{"a_version":"ultra_sun"})
	await check_panel(Vector2i(19,14),"黄线","wharf")
	gate(Vector2i(36,15),Vector2i.RIGHT,"heahea")
	gate(Vector2i(14,34),Vector2i.DOWN,"malie")
	enter("alola_aether_docks",{})
	await walk_reference()
	if reads!=17 or portals!=38 or routes!=8:issue("coverage")
	print("ISLAND TERRACES ","PASS" if problems.is_empty() else "FAIL"," steps=",steps,
		" signs=",reads," portals=",portals," routes=",routes," issues=",problems.size())
	await done()

func walk_reference()->void:
	if walk(Vector2i(98,80)):await photo("docks")
	gate(Vector2i(48,78),Vector2i.LEFT,"hano")
	gate(Vector2i(71,103),Vector2i.DOWN,"malie_marina")
	gate(Vector2i(148,78),Vector2i.RIGHT,"malie")
	gate(Vector2i(125,103),Vector2i.DOWN,"seafolk")
