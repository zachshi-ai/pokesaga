extends "res://tools/island_route.gd"

var questions:=0
var retries:=0
var backs:=0
var rail_trips:=0
var puffs:=0
const Field=preload("res://core/emerald_field.gd")

func play(q:Dictionary,v:String)->void:
	var n:=int(q.dance)
	plot._quiz(game,q)
	if not choose("返回"):return
	if game.panel_open!=0 or world.taken.get("a_dance",false):issue("cancel");return
	backs+=1
	plot._quiz(game,q)
	if not choose(q.choices[(int(q.correct)+1)%3]):return
	if not str(game._last_dialog_lines()).contains("再仔细"):issue("no retry");return
	for i in 4:
		if not game._dialogs.is_empty():game._dialogs[-1].advance()
	await process_frame
	if not game._dialogs.is_empty() or game.panel_open!=1:issue("retry");return
	retries+=1
	var stages:=[]
	for page in game.menu_layer.get_children():
		if page.is_queued_for_deletion() or not page.visible or not page.has_node("Wela0"):continue
		for k in 2:
			var panel=page.get_node("Wela"+str(k))
			stages.append(panel)
			for phase in 16:
				panel._process(.1)
				for f in panel.figures:
					if not f.texture:issue("missing sprite");return
		for b in page.find_children("*","Button",true,false):
			if not b.is_visible_in_tree() or b.text=="返回":continue
			if b.size.y<44 or not root.get_visible_rect().encloses(b.get_global_rect()):issue("target too small")
	if stages.size()!=2:issue("no stage");return
	var a=stages[0].poses
	var b=stages[1].poses
	if n==0 and (a[1][2]==b[1][2] or a[0]!=b[0] or a[2]!=b[2]):issue("central turn")
	if n==0 and not views.is_empty():
		await RenderingServer.frame_post_draw
		var image:=root.get_texture().get_image()
		var portions:=[]
		for stage in stages:
			var area:=Rect2i(stage.get_global_rect())
			var cut:=Rect2i(area.position+Vector2i(area.size.x/2-21,46),Vector2i(42,90))
			portions.append(image.get_region(cut).get_data())
		if portions[0]==portions[1]:issue("same pose on screen")
	if n==1 and (b[2][0]!="登山男大卫" or a[2][0]!="嘎啦嘎啦"):issue("hiker")
	if n==2 and (not b[0][3] or a[0][3] or b[0][0]!=("嘎啦嘎啦" if v.begins_with("ultra") else "焰后蜥")):issue("totem")
	if v in ["sun","ultra_moon"]:await photo(v+"-"+str(n))
	if not choose(q.choices[int(q.correct)]):return
	if game.panel_open!=0:issue("panel trapped");return
	questions+=1

func fire(v:String)->void:
	enter("alola_7",{"a_started":true,"a_version":v,"a_starter":722,"a_rotom":true,
		"a_hala":true,"a_sail":true,"a_royal":true,"a_water":false})
	check_gate("wela",true)
	check_gate("wela_den",true)
	world.taken.a_water=true
	check_gate("wela",false)
	if not through("wela",Vector2i.LEFT):return
	if v=="sun":
		for q in [Vector2i(77,34),Vector2i(62,41),Vector2i(34,67),Vector2i(11,25),Vector2i(45,6)]:
			if walk(q):await photo("cone"+str(q.x))
	for child in world.get_children():
		if not child is Field or child.is_queued_for_deletion():continue
		var seen:={}
		for s in 12:
			child._process(.125)
			for sprite in child.animated:
				var name= sprite.texture.resource_path.get_file()
				if name.begins_with("fume_"):seen[name]=true
		puffs+=seen.size()
	if not through("wela_den",Vector2i.UP):return
	check_gate("8",true)
	for e in plot.events_for(current,world.taken):
		if e.id!="a_dance":continue
		for act in e.steps:
			if act.has("alola_quiz"):await play(act.alola_quiz,v)
	if not await encounter("a_dance"):return
	if v=="sun" and walk(Vector2i(45,41)):await photo("floor")
	if not await encounter("a_fire"):return
	check_gate("8",false)
	if not through("wela",Vector2i.DOWN):return
	if not through("7",Vector2i.RIGHT):return
	enter("alola_heahea",{})
	check_gate("diglett_tunnel",true)
	world.taken.a_grass=true
	check_gate("diglett_tunnel",false)
	if not through("diglett_tunnel",Vector2i.UP):return
	for q in [Vector2i(18,39),Vector2i(52,43),Vector2i(85,30)]:
		if walk(q):
			rail_trips+=1
			if v=="sun":await photo("track"+str(q.x))
	if not through("9",Vector2i.DOWN):return
	if not through("diglett_tunnel",Vector2i.UP):return
	if not through("heahea",Vector2i.DOWN):return

func run()->void:
	await begin("alola","sun")
	var f:Dictionary=game._flags().duplicate(true)
	for v in ["sun","moon","ultra_sun","ultra_moon"]:
		game.save_data.flags=f.duplicate(true)
		await fire(v)
	if transitions!=32 or questions!=12 or retries!=12 or backs!=12 or rail_trips!=12 or puffs!=48:issue("coverage")
	print("FIRE WALK ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," crossings=",transitions," actors=",retired,
		" checks=",locks," retries=",retries," cancels=",backs," rounds=",questions," rail=",rail_trips," steam=",puffs," issues=",problems.size())
	await done()
