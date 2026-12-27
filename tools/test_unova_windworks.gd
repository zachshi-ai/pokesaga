extends "res://tools/test_unova_facings.gd"
## Walk off the paved route to inspect the garden aisles and works.
## Only the planner is unrestricted. Every actual step goes through World.
var machinery:=0
var panels_seen:=0
var harvests:=0

func roam(x:int,y:int)->bool:
	if not issues.is_empty():return false
	var grid:=road()
	grid.fill(255)
	return go(Vector2i(x,y),grid)

func panel(x:int,y:int,face:String,phrase:String)->void:
	if not roam(x,y):return
	world.facing=face
	world.step_interact()
	if not world.last_event.begins_with("obj:") or not str(world.last_obj.get("text","")).contains(phrase):
		report("no "+phrase+" from "+str(world.player_pos)+" "+str(world.last_event));return
	panels_seen+=1

func check_gear(key:String)->void:
	if not issues.is_empty():return
	var field=world._tile_nodes[0]
	field._process(0.)
	for prop in field.animated:
		if not prop.texture.resource_path.contains(key):continue
		var sequence:={}
		for i in 16:
			sequence[prop.texture.resource_path]=true
			field._process(.125)
		if sequence.size()!=16:
			report("motion stalled "+key);return
		machinery+=sequence.size()
		return
	report("not animated "+key)

func item(x:int,y:int,face:String,script:int,thing:String)->void:
	if not roam(x,y):return
	var label:String=load("res://core/unova_side.gd").item_name(thing)
	var before:int=game._bag_count(label)
	act(face)
	var flag:="u_%s_pick_%d"%[era,script]
	if not game._flags().get(flag,false) or game._bag_count(label)!=before+1:
		report("missing "+label+" "+str(world.player_pos)+" "+face);return
	resume()
	act(face)
	if game._bag_count(label)!=before+1:report("duplicate "+flag);return
	harvests+=1

func glasshouses(late:bool)->void:
	load_walk("mistralton",Vector2i(14,64))
	if not roam(14,75):return
	await photo("glass")
	if late:
		item(8,85,"up",7100,"MAX_REPEL")
	else:
		item(8,80,"down",8064,"PARLYZ_HEAL")
		item(23,83,"left",8065,"REPEL")
		item(18,90,"up",8066,"MAX_ETHER")
	var lines:=["红果","黄花","淡紫色","瓜藤","白花","花苞"]
	for j in 3:
		for i in 2:
			var l:=6+9*i
			var t:=76+5*j
			var phrase:String=lines[j*2+i]
			panel(l+3,t-1,"down",phrase)
			panel(l+4,t-1,"down",phrase)
			panel(l+8,t+(1 if i==1 and j==1 else 2),"left",phrase)
			var point:=l+(4 if j==2 else 3)
			panel(point+1,t+4,"up",phrase)
			panel(point,t+4,"up",phrase)
			panel(l-1,t+2,"right",phrase)
			if not issues.is_empty():return
	if not roam(14,85):return
	await photo("second")
	roam(14,75)

func coast_machines(late:bool)->void:
	if not issues.is_empty():return
	load_walk("icirrus",Vector2i(28,37))
	for x in range(29,42):
		if not roam(x,37):return
		if x==34:await photo("bridge")
	for x in [35,34,33]:panel(x,42,"up","叶片")
	check_gear("windmill_")
	await photo("mill")
	resume()
	panel(57,45,"up","苇塘风车")
	check_gear("reed_mill_")
	await photo("reeds")
	panel(25,59,"right","山脊风车")
	check_gear("ridge_mill_")
	await photo("ridge")
	if late or not issues.is_empty():return
	load_walk("driftveil",Vector2i(27,29))
	if not roam(43,30):return
	await photo("quay")
	var grid:=road()
	grid.fill(255)
	if not go(Vector2i(53,32),grid,true):return
	if not world.surfing:report("missed crossing");return
	if not go(Vector2i(54,32),grid,true):return
	if world.surfing:report("wet at landing");return
	item(57,30,"up",7083,"WATER_STONE")
	panel(59,30,"up","灯窗")
	check_gear("lantern_tower")
	await photo("lamp")
	resume()
	if not roam(62,34):return
	if not go(Vector2i(64,40),grid,true):return
	if not world.surfing:report("missed southern channel");return
	if not go(Vector2i(43,30),grid,true):return
	if world.surfing:report("didn't reach city")
	if not roam(27,29):return

func worksite(late:bool)->void:
	if not issues.is_empty():return
	load_walk("4",Vector2i(10,57))
	panel(13,60,"right","工区西口")
	if not roam(20,63):return
	resume()
	if not roam(20,60):return
	await photo("north")
	panel(19 if late else 16,73 if late else 71,"left" if late else "up","工程通告")
	await photo("crane")
	panel(13,80,"left","西区")
	await photo("frames")
	if not roam(10,57):return
	door_visit("4",Vector2i(10,56),zone(328),D,D,true)

func north_end(late:bool)->void:
	if not issues.is_empty():return
	load_walk("nimbasa",Vector2i(46,56))
	panel(46,62,"down","加盟大道" if late else "雷文市南口")
	await photo("stars")
	door_visit("nimbasa",Vector2i(45,63),zone(490 if late else 90),U,U,true)
	await process_frame
	if game.name_label.text!=world.display_name():report("wrong place after transfer")

func run()->void:
	Save.use_test_slot()
	var args:=OS.get_cmdline_user_args()
	if not args.is_empty() and args[0].is_absolute_path():snapshots=args[0]
	await start_walk()
	for late in [false,true]:
		if not issues.is_empty():break
		walking_party(late)
		await glasshouses(late)
		await coast_machines(late)
		await worksite(late)
		await north_end(late)
		for i in 3:await process_frame
	Save.clear_test_slot()
	if harvests!=5 or machinery!=112 or panels_seen!=91 or frontage_count!=4 or restores!=14:
		report("incomplete coast")
	print("UNOVA WINDWORKS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," panels=",panels_seen,
		" frames=",machinery," items=",harvests," doors=",frontage_count," exits=",exits_used," reloads=",restores)
	quit(0 if issues.is_empty() else 1)
