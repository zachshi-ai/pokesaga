extends "res://tools/test_sinnoh_ruins.gd"

## Record both actors on every tick of each departure, including talking
## from the side on which they leave. Test the flag and post-cutscene save.
var segments_seen:=0
var departures:=0
var yields:=0
var all_ticks:=0

func departure(name:String,pre:String,flag:String,who:String,x:int,y:int,face:Vector2i,end:Vector2i,entry:="talk",aside:=false)->void:
	if not issues.is_empty():return
	var f:Dictionary=game._flags()
	f[pre]=true
	f.erase(flag)
	load_start(name,x,y)
	var role:="LOCALID_"+who
	if not issues.is_empty():return
	var find:=func(n):return n.get("role","")==role
	var i:int=world.npcs.find_custom(find)
	if i<0:
		report("missing "+who)
		return
	var point:=Vector2i(x,y)
	var old:=vec(world.npcs[i].at)
	if entry=="talk":
		world.facing=DIR[face]
		game._on_action()
	else:game._story_fire(entry,{"map":current,"at":point})
	if game.cur_story.get("id","")!=flag:
		report("no scene "+flag+" got "+str(game.cur_story.get("id","")))
		return
	game._close_all_dialogs()
	for n in 420:
		if not game._escort_active:break
		i=world.npcs.find_custom(find)
		if i<0:
			report("lost actor "+role)
			return
		var a:=vec(world.npcs[i].at)
		var b:Vector2i=world.player_pos
		if old!=a:
			if absi(old.x-a.x)+absi(old.y-a.y)!=1:report("discontinuous actor "+str(a))
			segments_seen+=1
			old=a
		if a==b or (world.blocked_by_terrain(a) and not (a==end and not world.warp_at(a).is_empty())) or world.blocked_by_terrain(b) or world.object_at(a).get("kind","") in ["rock","boulder","cut"]:
			report("blocked actor "+str(a)+" or player "+str(b))
			return
		for npc in world.npcs:
			if npc.get("role","")!=role and vec(npc.at) in [a,b]:
				report("overlap "+str(a)+" "+str(npc.at))
				return
		all_ticks+=1
		await process_frame
	if game._escort_active or not f.get(flag,false) or not Save.load_game().flags.get(flag,false):report("departure not saved "+flag)
	if old!=end or world.npcs.find_custom(find)>=0:report("wrong end "+str(old)+" expected "+str(end))
	if aside!=(point!=world.player_pos):report("give way at "+str(point))
	if aside:yields+=1
	departures+=1

func run()->void:
	db=root.get_node("Data")
	Side=load("res://core/sinnoh_side.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"sinnoh")
	game._close_all_dialogs()
	world=game.world
	era="sinnoh"
	world.taken=game._flags()
	game._flags().s_started=true
	var members:=load("res://core/party.gd")
	game.save_data.js_repel=1000
	game.save_data.party=members.compact([members.make(392,82,[53,249,70,431]),members.make(395,79,[57,127,432])])
	game._flags().merge({"s_waterfall":true,"s_bike":true,"s_surf":true},true)
	for i in range(1,9):
		game._flags()["s_badge_"+str(i)]=true
		game._flags()["s_hm_"+str(i)]=true
	game._give_item("自行车",1,"key")
	await departure("twinleaf_town_rival_house_2f","s_thud","s_invited","RIVAL",3,4,Vector2i.ZERO,Vector2i(3,4),"map_enter",true)
	await departure("oreburgh_mine_b2f","s_rival_203","s_mine","ROARK",18,29,Vector2i.UP,Vector2i(28,19))
	if issues.is_empty() and (world.object_at(Vector2i(17,28)).get("kind","")!="rock" or not world.object_at(Vector2i(19,28)).is_empty()):report("demonstration removed wrong stone")
	await departure("eterna","s_cut","s_garden_door","GARDENIA",24,52,Vector2i.UP,Vector2i(24,50))
	for y in [8,9,10]:
		await departure("207","s_bike","s_seeker","COUNTERPART",52,y,Vector2i.ZERO,Vector2i(45,10),"step",y==10)
	await departure("canalave","s_badge_6","s_library_entry","RIVAL_LIBRARY",5,16,Vector2i.UP,Vector2i(5,14))
	await departure("lighthouse","s_flint_visit","s_lighthouse","VOLKNER",7,4,Vector2i.LEFT,Vector2i(6,9),"talk",true)
	await departure("lighthouse","s_flint_visit","s_lighthouse","VOLKNER",6,5,Vector2i.UP,Vector2i(6,9))
	if issues.is_empty() and (departures!=9 or yields!=3 or all_ticks<200):report("incomplete departures")
	print("SINNOH ESCORTS ","PASS" if issues.is_empty() else "FAIL"," departures=",departures," yielded=",yields," actor_steps=",segments_seen," ticks=",all_ticks)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
