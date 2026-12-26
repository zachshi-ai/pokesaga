extends "res://tools/galar_visit.gd"
const Salon=preload("res://core/galar_fashion.gd")
var bought:=0
var mirrors:=0
var previews:=0
var chairs:=0
var clips:=0
var labels:=0
var no_fee:=0

func looks(n:int,tag:String)->bool:
	for _i in 2:await process_frame
	var choices=game.menu_layer.get_child(-1)
	var count:=0
	for row in choices.find_children("*","Button",true,false):
		if not row.has_node("Look0"):continue
		count+=1
		var sheet
		for i in 3:
			var face=row.get_node("Look"+str(i))
			if face.mouse_filter!=Control.MOUSE_FILTER_IGNORE or not face.texture or face.texture.region.position.x!=[0.,32.,16.][i]:
				issue("rotation");return false
			if not Rect2(Vector2.ZERO,row.size).encloses(face.get_rect()):issue("clipped model");return false
			if i and sheet!=face.texture.atlas:issue("inconsistent outfit");return false
			sheet=face.texture.atlas
			previews+=1
		var text_width:float=row.get_theme_font("font").get_string_size(row.text,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x
		if text_width+134.>row.size.x:issue("price clipped "+row.text);return false
		if row.size.y<54:issue("small button");return false
		labels+=1
	if count!=n:issue("expected %d preview rows, got %d"%[n,count]);return false
	if tag!="":await photo(tag)
	return true

func fitting(city:String,n:int)->void:
	var shop:="galar_"+city+"_boutique_room"
	var m:Dictionary=db.load_map("galar",shop)
	var tile:=vec(m.npcs[0].at)+2*Vector2i.DOWN
	var model:=vec(m.npcs[1].at)
	var row:Array=Salon.STOCK[city][0]
	var label:=str(row[0])+"　%d元"%int(row[1])
	enter("galar_"+city,{"g_started":true,"g_starter":813,"g_version":"sword"})
	if not door(shop,Vector2i.UP) or not walk(tile):return
	await photo(city+"-desk")
	var money:int=game.save_data.money
	game._on_action()
	if not await looks(3,"catalogue" if n==0 else ""):return
	if not choose(label) or not choose("再看看"):return
	if game.save_data.money!=money or game.save_data.galar_wardrobe.has(row[2]):issue("charge on cancel");return
	no_fee+=1
	game._on_action()
	if not choose(label) or not choose("买下　%d元"%int(row[1])):return
	if game.save_data.money!=money-int(row[1]) or world.taken.get("g_fashion_worn","")!=row[2]:issue("purchase");return
	bought+=1
	game._on_action()
	if not choose(str(row[0])+"　已购") or game.save_data.money!=money-int(row[1]):issue("double charge");return
	no_fee+=1
	if not walk(model+Vector2i.DOWN):return
	game._on_action()
	if not await looks(n+2,"closet" if n==3 else ""):return
	if not choose("小悠的绿宝石原装") or world.taken.g_fashion_worn!="":issue("original");return
	for o in m.objects:
		if not o.get("galar_closet",false):continue
		if not walk(vec(o.at)+Vector2i.DOWN):return
		game._on_action()
		if not choose(row[0]) or world.taken.g_fashion_worn!=row[2]:issue("change");return
		mirrors+=1
	if not store_here() or not door(city,Vector2i.DOWN):return

func style(city:String,n:int)->void:
	var shop:="galar_"+city+"_salon_room"
	var m:Dictionary=db.load_map("galar",shop)
	if not door(shop,Vector2i.UP):return
	if not face(vec(m.npcs[0].at),"role","venue_salon_"+city):return
	await photo(city+"-cut")
	game._on_action()
	if not await looks(3,"hair" if n==1 else ""):return
	if not choose("离开"):return
	var money:int=game.save_data.money
	for o in m.objects:
		if not o.get("styling",false):continue
		if not walk(vec(o.at)+Vector2i.DOWN):return
		game._on_action()
		if not choose("侧分") or not choose("取消"):return
		if game.save_data.money!=money:issue("cut on cancel");return
		chairs+=1
	game._on_action()
	if not choose("短碎发"):return
	if not await looks(5,"dyes" if n==2 else ""):return
	if not choose("灰金") or game.save_data.money!=money-3000:issue("dye");return
	if world.taken.get("g_fashion_hair","")!=Salon.HAIR["灰金"]:issue("colour");return
	clips+=1
	if not store_here() or not door(city,Vector2i.DOWN):return

func check_dye(afloat:bool)->void:
	var base:Texture2D=world.PLAYER_SURF if afloat else world.PLAYER_WALK
	var raw:=base.get_image()
	var w:=32 if afloat else 16
	var poses:=3 if afloat else 9
	for tone in Salon.HAIR.values():
		for cut in 3:
			var swatch:=Salon.sheet(base,{"g_fashion_hair":tone,"g_fashion_cut":cut},afloat).get_image()
			for col in poses:
				var changed:=0
				for y in range(15,23):
					for px in w:
						var x:=col*w+px
						if raw.get_pixel(x,y)==swatch.get_pixel(x,y):continue
						changed+=1
						if col in [0,3,4] or col in [2,7,8] and px<(16 if afloat else 7):
							issue("colour on face "+str([afloat,col,x,y]));return
				if col not in [0,3,4] and not changed:issue("unchanged dye");return

func run()->void:
	await begin("galar")
	check_dye(false)
	check_dye(true)
	game.save_data.money=500000
	var n:=0
	for city in Salon.STOCK:
		await fitting(city,n)
		if problems:break
		if n:await style(city,n)
		if problems:break
		n+=1
	if bought!=5 or clips!=4 or mirrors!=9 or chairs!=12 or transitions!=18 or saved!=9 or labels!=67:issue("coverage")
	print("GALAR WARDROBE ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," doors=",transitions," purchases=",bought,
		" mirrors=",mirrors," chairs=",chairs," cuts=",clips," free=",no_fee," rows=",labels," poses=",previews," saves=",saved)
	await done()
