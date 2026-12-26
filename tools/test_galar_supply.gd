extends "res://tools/galar_visit.gd"
## Real field counter. Buy the entire local catalogue through visible cards,
## check the source directory as well as the save written by the last sale.
var ui
var bought:={}
var appraised:={}
var remote_count:=0
var pages:=0
var total:=0
var initial:=500000

func inspect_card(card:Control,tab:int)->void:
	var label:Label=card.get_child(1)
	var key:=label.text
	var price=card.get_child(3)
	if not card.get_child(0).texture:issue("icon "+key);return
	if label.position.x+label.size.x>price.position.x or price.position.x+price.size.x>card.size.x:
		issue("width "+str([key,label.size,price.size]));return
	if not price is Button:
		var elsewhere:String=db.travel_regions()[ui.evolution_catalog[-1-ui.shelves[6][ui.page*6+card.get_index()]].region].name
		if tab!=6 or elsewhere in ["","伽勒尔"] or elsewhere!=price.text:issue("location "+key);return
		remote_count+=1
	if tab==6:
		if appraised.has(key):issue("duplicate "+key)
		appraised[key]=true
		return
	if bought.has(key):issue("duplicate sale "+key);return
	var item:Dictionary=ui.goods[price.get_meta("offer")]
	var n:int=game._bag_count(key)
	if item.name!=key or price.text!="%d 元"%item.price or price.disabled:issue("offer "+key);return
	price.pressed.emit()
	if not ui.overlay or ui.amount!=1:issue("quantity "+key);return
	ui.purchase.pressed.emit()
	total+=int(item.price)
	bought[key]=n+1
	if game._bag_count(key)!=n+1 or game.save_data.money!=initial-total or ui.money!=game.save_data.money:issue("transaction "+key);return
	for row in game.bag_items:
		if row.name!=key:continue
		if row.category!=item.category:issue("category "+str([item,row]));return
		for id in ["held","berry","tera"]:
			if item.has(id) and item[id]!=row.get(id,""):issue("metadata "+key)
		if item.category=="evo" and row.get("evo","")!=db.evo_item_key(key):issue("evolution "+key)

func catalogue()->void:
	await photo("recommend")
	for j in range(1,7):
		ui.tabs[j].pressed.emit()
		if ui.section!=j or ui.page or not ui.left.disabled:issue("tab");return
		var n:int=ui.page_count()
		for k in n:
			if k:
				if ui.right.disabled:issue("pager");return
				ui.right.pressed.emit()
			if ui.page!=k or ui.right.disabled!=(k+1==n):issue("page");return
			pages+=1
			await process_frame
			if k==0 or (j in [3,5,6] and k in [1,2,3,4,5]):await photo("tab%dpage%d"%[j,k])
			for i in ui.rows.get_child_count():
				inspect_card(ui.rows.get_child(i),j)
				if problems:return
		if n>1:
			ui.left.pressed.emit()
			if ui.page!=n-2:issue("previous page");return

func quantity()->void:
	ui.tabs[0].pressed.emit()
	var n:int=game._bag_count("精灵球")
	var balls:Button=ui.rows.get_child(0).get_child(3)
	var id:int=balls.get_meta("offer")
	for count in [-1,0,100]:
		ui.buy_many(id,count)
	balls.pressed.emit()
	for _i in 10:ui.changes[3].pressed.emit()
	if ui.amount!=99 or not ui.changes[2].disabled or not ui.changes[3].disabled:issue("limit")
	await photo("quantity")
	game._on_back()
	await process_frame
	if ui.overlay or game.panel_open!=1 or ui.money!=initial-total or n!=game._bag_count("精灵球"):issue("back");return
	for batch in [99,11,1]:
		ui.rows.get_child(0).get_child(3).pressed.emit()
		while ui.amount<batch:ui.changes[3].pressed.emit()
		ui.purchase.pressed.emit()
		n+=batch
		total+=200*batch
		if game._bag_count("精灵球")!=n or game.save_data.money!=initial-total:issue("bulk");return
	bought["精灵球"]=n
	game._on_back()
	await process_frame
	# No save between purchase and reload.
	game._restore_from_save()
	if game.save_data.money!=initial-total:issue("save money")
	for name in bought:
		if game._bag_count(name)!=bought[name]:issue("save "+name)
	game.save_data.money=400
	game._on_action()
	await process_frame
	if game.panel_open!=1:issue("reopen");return
	ui=game.menu_layer.get_child(-1)
	ui.buy_many(id,3)
	if game.save_data.money!=400:issue("overdraft")
	ui.rows.get_child(0).get_child(3).pressed.emit()
	ui.changes[3].pressed.emit()
	if ui.amount!=2 or ui.limit!=2:issue("balance")
	ui.purchase.pressed.emit()
	if game._bag_count("精灵球")!=n+2 or game.save_data.money or not ui.rows.get_child(0).get_child(3).disabled:issue("zero")
	ui.buy_many(id,1)
	if game._bag_count("精灵球")!=n+2 or game.save_data.money:issue("negative")
	await photo("sold")
	game._on_back()
	await process_frame

func run()->void:
	await begin("galar")
	game.save_data.party=[load("res://core/party.gd").make(813,10,[33])]
	enter("galar_wedgehurst",{"g_started":true,"g_starter":813,"g_version":"sword"})
	if door("wedgehurst_center_lab",Vector2i.UP) and walk(Vector2i(2,6)):
		game.bag_items.append({"name":"究极爆裂结晶","count":2,"held":"ULTRANECROZIUM_Z","category":"held"})
		game.bag_items.append({"name":"究极奈克洛Ｚ","count":1,"held":"ULTRANECROZIUM_Z","category":"held"})
		game._persist()
		game._restore_from_save()
		if game._bag_count("究极爆裂结晶") or game._bag_count("究极奈克洛Ｚ")!=3:issue("old crystal")
		game.save_data.money=initial
		game._on_action()
		await process_frame
		if game.panel_open==1:
			ui=game.menu_layer.get_child(-1)
			await catalogue()
			if not problems:await quantity()
			if not problems and store_here():door("wedgehurst",Vector2i.DOWN)
	if bought.size()!=148 or appraised.size()!=40 or remote_count!=22 or transitions!=2 or not saved:issue("coverage")
	print("GALAR SUPPLY ","PASS" if not problems else "FAIL"," pages=",pages," local=",bought.size()," reference=",appraised.size()," elsewhere=",remote_count," expenditure=",total," saved=",saved)
	await done()
