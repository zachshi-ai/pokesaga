extends "res://tools/galar_visit.gd"
## Walk every trip between the farm and the town. No story flag should
## come from the craftspeople. Dyed clothing uses the common fitting room.
const Loom=preload("res://core/galar_weaving.gd")
var colours:={}
var backs:=0
var gates:=0
var wardrobes:=0
var badge

func action(at:Vector2i,person:String)->bool:
	if not face(at,"galar_wool",person):return false
	game._on_action()
	return true

func line(key:String)->void:
	if not str(game._last_dialog_lines()).contains(key):issue("expected "+key+str(game._last_dialog_lines()))
	game._close_all_dialogs()

func dye(label:String,count:int)->void:
	var wool:=Loom.DYES[label] as String
	if not door("4_barn_room",Vector2i.UP):return
	if not action(Vector2i(7,7),"herd"):return
	line("毛辫羊")
	if not action(Vector2i(16,7),"flock") or not choose("留在原处"):return
	if world.taken.has("g_fleece"):issue("cancel picking");return
	backs+=1
	if not count:await photo("shear")
	game._on_action()
	if not choose("捡起羊毛"):return
	line("牧羊人")
	if not store_here() or not world.taken.get("g_fleece",false):issue("fleece");return
	if not action(Vector2i(7,7),"herd"):return
	line("白线")
	if world.taken.has("g_fleece") or world.taken.get("g_yarn","")!="原白":issue("spinning")
	if not door("4",Vector2i.DOWN):return
	if count==0:
		var target:={"region":"galar","map":"galar_turffield"}
		if not badge.gate(target,world.taken):issue("skip to town");return
		gates+=1
		scene({"g_milo":true})
	if not door("turffield",Vector2i.RIGHT):return
	if not door("turffield_barn_room",Vector2i.UP):return
	if not action(Vector2i(10,7),"dye") or not choose("先不染"):return
	if world.taken.g_yarn!="原白":issue("cancel dye")
	backs+=1
	if not count:await photo("dye")
	game._on_action()
	if not choose(label):return
	line("织布人家")
	if not store_here() or world.taken.get("g_yarn","")!=label:issue("yarn");return
	if not door("turffield",Vector2i.DOWN) or not door("turffield_cottage_room",Vector2i.UP):return
	if not action(Vector2i(6,6),"tailor") or not choose("再等等"):return
	if world.taken.g_yarn!=label:issue("cancel weave")
	backs+=1
	game._on_action()
	if not choose("织好收进衣柜" if count==1 else "织好就穿上"):return
	line("草路毛衣")
	if world.taken.has("g_yarn") or game.save_data.galar_wardrobe.get(wool,"")!="草路毛衣·"+label:issue("garment")
	if (world.taken.get("g_fashion_worn","")==wool)==(count==1):issue("fitting")
	if not store_here():return
	if count==0:await photo("tailor")
	if not door("turffield",Vector2i.DOWN):return
	if count!=2 and not door("4",Vector2i.LEFT):return

func routine()->void:
	badge=load("res://core/galar_campaign.gd")
	enter("galar_4",{"g_started":true,"g_version":"shield","g_starter":816})
	var money:int=game.save_data.money
	var n:=0
	for label in Loom.DYES:
		await dye(label,n)
		if problems:return
		n+=1
	enter("galar_player_home",{"g_home":true})
	if not walk(Vector2i(19,5)):return
	for label in Loom.DYES:
		game._on_action()
		if not choose("草路毛衣·"+label):return
		if not store_here() or world.taken.g_fashion_worn!=Loom.DYES[label]:issue("wardrobe");return
		colours[world._player_sprite.texture.get_image().get_data().hex_encode()]=true
		wardrobes+=1
	game._on_action()
	if not choose("小悠的绿宝石原装"):return
	colours[world._player_sprite.texture.get_image().get_data().hex_encode()]=true
	if game.save_data.money!=money or world.taken.get("g_fashion_worn","")!="":issue("reset")
	enter("galar_4_barn_room",{})
	if not action(Vector2i(16,7),"flock"):return
	line("干草")
	if world.taken.has("g_fleece") or world.taken.get("g_badge_1",false):issue("repeat")

func run()->void:
	await begin("galar","shield")
	await routine()
	if transitions!=23 or colours.size()!=4 or backs!=9 or gates!=1 or saved!=12:issue("coverage")
	print("WOOL TRAIL ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," doors=",transitions," cast=",casts,
		" gates=",gates," cancelled=",backs," garments=",wardrobes," sheets=",colours.size()," saved=",saved)
	await done()
