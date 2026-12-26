extends "res://tools/island_route.gd"

const Field=preload("res://core/emerald_field.gd")
var stoves:=0
var reversed_paths:=0

func harvest(v:String)->void:
	var f:={"a_started":true,"a_version":v,"a_starter":722,"a_rotom":true,
			"a_hala":true,"a_water":true,"a_fire":false,"a_recon_route8":false}
	var ultra:=v.begins_with("ultra")
	enter("alola_8",f)
	for map in ["lush","lush_60","lush_61","lush_62","lush_63"]:check_gate(map,true)
	world.taken.a_fire=true
	if ultra:world.taken.a_recon_route8=true
	for map in ["lush","lush_60","lush_61","lush_62","lush_63"]:check_gate(map,false)
	if not through("lush",Vector2i.DOWN):return
	if not await encounter("a_jungle"):return
	for node in world.get_children():
		if node.is_queued_for_deletion() or not node is Field:continue
		var sequence:={}
		for n in 12:
			node._process(.125)
			for sprite in node.animated:
				var file:String=sprite.texture.resource_path.get_file()
				if file.begins_with("stockpot_"):sequence[file]=true
		if sequence.size()==12:stoves+=1
	# Explore in reverse. Ingredient 2 must still be absent before 0 and 1.
	if not through("lush_62",Vector2i.RIGHT):return
	if world.npcs.any(func(n):return n.get("role","")=="a_ingredient2"):issue("out of order")
	else:reversed_paths+=1
	if not through("lush",Vector2i.LEFT):return
	if not through("lush_60",Vector2i.LEFT):return
	if not await encounter("a_ingredient0"):return
	if not through("lush_61",Vector2i.UP):return
	if not await encounter("a_ingredient1"):return
	if not through("lush_62",Vector2i.DOWN):return
	if not through("lush_63",Vector2i.UP):return
	if walk(Vector2i(28,18)) and v=="moon":await photo("hollow")
	if not through("lush_62",Vector2i.DOWN):return
	if not await encounter("a_ingredient2"):return
	if not through("lush",Vector2i.LEFT):return
	check_gate("diglett_tunnel",true)
	if not ultra and not await encounter("a_ingredient3","sun"):return
	if not await encounter("a_grass"):return
	check_gate("diglett_tunnel",false)
	if not through("8",Vector2i.UP):return

func run()->void:
	await begin("alola","sun")
	var saved:Dictionary=game._flags().duplicate(true)
	for v in ["sun","moon","ultra_sun","ultra_moon"]:
		game.save_data.flags=saved.duplicate(true)
		await harvest(v)
	if transitions!=40 or reversed_paths!=4 or locks!=48 or stoves!=4 or retired!=22:issue("coverage")
	print("ISLAND HARVEST ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," transitions=",transitions,
		" checks=",reversed_paths," gates=",locks," actors=",retired," stoves=",stoves," issues=",problems.size())
	await done()
