extends "res://tools/galar_visit.gd"
const MARKETS=["motostoke_shutter","spikemuth_shutter","spikemuth_shutter2","spikemuth_shutter3","stow_bazaar","hulbury_fishmarket"]
const FLAGS={"g_version":"sword","g_started":true,"g_starter":813,"g_badge_1":true}
var menus:=0
var tags:=0
var groceries:=0
var boards:=0
var gates:=0
var shops:={}

func drawer(seller:Dictionary,tile:Vector2i,tagged:bool,snapshot:bool)->bool:
	if not walk(tile):return false
	if snapshot:await photo(current+("_rack" if tagged else ""))
	game._on_action()
	await process_frame
	if game.panel_open!=1:issue("shop");return false
	var ui=game.menu_layer.get_child(-1)
	if not ui.get_script() or not ui.get_script().resource_path.ends_with("galar_supply.gd"):
		issue("wrong dialogue");return false
	if ui.title!=seller.counter_title or ui.section!=0 or ui.rows.get_child_count()!=6:
		issue("shelf "+seller.counter_title);return false
	var list:=[]
	for card in ui.rows.get_children():list.append(card.get_child(1).text)
	if list!=seller.shelf:issue("offers "+str(list));return false
	if tagged:tags+=1
	else:
		if shops.has(ui.title):issue("name "+ui.title);return false
		shops[ui.title]=true
		await photo(current+"_specials")
		var first=ui.rows.get_child(0).get_child(3)
		var before:int=game._bag_count(list[0])
		first.pressed.emit()
		ui.purchase.pressed.emit()
		if game._bag_count(list[0])!=before+1:issue("payment");return false
		groceries+=1
	menus+=1
	game._on_back()
	await process_frame
	if game.panel_open:issue("exit");return false
	return true

func visit(place:String)->void:
	var town:="galar_"+place.get_slice("_",0)
	enter(town,FLAGS)
	if not door(place+"_room",Vector2i.UP):return
	var merchant:Dictionary=world.npcs[0]
	if not await drawer(merchant,vec(merchant.at)+Vector2i(0,2),false,true):return
	var found:=0
	for o in world.map_data.objects:
		if not o.get("galar_shelf",false):continue
		if not await drawer(merchant,vec(o.at)+Vector2i.DOWN,true,found==1):return
		found+=1
	if not found:issue("shelf");return
	if store_here():door(town,Vector2i.DOWN)

func dine(sea:bool)->void:
	var town:="galar_hulbury" if sea else "galar_circhester"
	var house:="galar_hulbury_fishmarket_room" if sea else "galar_circhester_hotel_room"
	var mid:="galar_seafood" if sea else "galar_circhester_grill"
	var flag:="g_dinner" if sea else "g_bob"
	var required:="g_badge_2" if sea else "g_badge_6"
	var field=load("res://core/galar_campaign.gd")
	game._flags().erase(required)
	enter(town,FLAGS)
	if not door(house,Vector2i.UP):return
	var destination:={"map":mid,"region":"galar"}
	if field.gate(destination,game._flags(),world.map_data)=="":issue("early meal");return
	gates+=1
	scene({required:true})
	if field.gate(destination,game._flags(),world.map_data)!="":issue("late meal");return
	if not door(mid,Vector2i.UP):return
	if not face(Vector2i(10,6),"role",flag) or not face(Vector2i(8,7),"name","索妮亚" if sea else "赫普"):return
	if sea and not face(Vector2i(12,7),"name","奥利薇"):return
	if not walk(Vector2i(10,8)):return
	world.step_interact()
	if world.last_npc.get("role","")!=flag:issue("across the dining table");return
	await photo(mid)
	if not store_here():return
	if not sea and not read_at(10,4,"金线"):return
	if not walk(Vector2i(10,4)):return
	await photo(mid+"_window")
	scene({flag:true})
	clear_at(10,6)
	clear_at(8,7)
	if sea:clear_at(12,7)
	if door(house,Vector2i.DOWN):door(town,Vector2i.DOWN)

func bistro(city:String)->void:
	var town:="galar_"+city
	var mid:=town+"_cafe_room"
	enter(town,FLAGS)
	if not door(mid,Vector2i.UP):return
	for ob in world.map_data.objects:
		if ob.get("galar_barista","")!=city:continue
		var loc:=vec(ob.at)+Vector2i.DOWN
		if not read_at(loc.x,loc.y,"今日可挑战"):return
		boards+=1
		if not walk(Vector2i(8,5)):return
		await photo(mid)
		game._on_action()
		if not choose("下次再来"):return
		await process_frame
		if not walk(loc):return
		scene({"g_cafe_"+city:Time.get_date_string_from_system()})
		game._on_action()
		var lines:=str(game._last_dialog_lines())
		if "今天已对战" not in lines or "双打" not in lines:issue(lines);return
		if city=="wyndon" and "三间店" not in lines:issue("all cafés");return
		if city=="motostoke" and "拳关、宫门" not in lines:issue("remaining cafés");return
		await photo(mid+"_slate")
		game._close_all_dialogs()
		if not read_at(8,5,"明天"):return
		boards+=1
		if not store_here():return
		break
	door(town,Vector2i.DOWN)

func run()->void:
	await begin("galar")
	game.save_data.party=[load("res://core/party.gd").make(813,18,[33])]
	game.save_data.money=150000
	for place in MARKETS:
		await visit(place)
		if problems:break
	if not problems:
		await dine(true)
		await dine(false)
	for k in ["motostoke","hammerlocke","wyndon"]:
		if not problems:await bistro(k)
	if saved!=11 or shops.size()!=6 or groceries!=6 or tags!=24 or boards!=6 or gates!=2 or transitions!=26 or retired!=5:issue("coverage")
	print("GALAR MARKET ","PASS" if not problems else "FAIL"," steps=",steps," trips=",transitions," shops=",shops.size()," counters=",menus," labels=",tags," bills=",groceries," boards=",boards," gates=",gates," cast=",casts," retired=",retired," saves=",saved)
	await done()
