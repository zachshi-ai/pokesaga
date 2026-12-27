extends "res://tools/test_unova_stations.gd"
## Use a supplied weekday in the production timetable, without changing
## the system clock. Navigate each day from the street and back through
## the actual lift, including a mid-session save on every practice floor.
const Schedule=preload("res://core/unova_ship.gd")
const ROTATION=[[82,82,83,81,82,83,81],[86,86,87,86,87,86,87]]
const DOCKS={81:[9,28],82:[9,60],83:[10,28],86:[6,24],87:[6,24]}
const PLACES={81:"美式橄榄球",82:"棒球",83:"足球",86:"网球",87:"篮球"}
var days:=0
var exterior:=0
var challenges:=0
var observed:={}
var views:={}
var practice_cast:=0

func set_day(weekday:int)->void:
	if not issues.is_empty():return
	var cell:Vector2i=world.player_pos
	var original:Dictionary=db.load_map("unova",current)
	var before:Array=original.warps.duplicate(true)
	var active:=Schedule.active_map(original,game._flags(),weekday)
	active.erase("unova_dynamic_exits")
	world.load_map(active)
	world.refresh_story_actors(game._flags())
	world.warp_to(cell)
	world.finish_walk()
	if not original.unova_dynamic_exits or original.warps!=before:report("mutated day")

func lineup(league:bool)->void:
	if not issues.is_empty():return
	var teams:={}
	var occupied:={}
	for npc in world.npcs:
		var pos:=vec(npc.at)
		if occupied.has(pos) or pos==world.player_pos or not world.warp_at(pos).is_empty():
			report("overlap "+str(pos));return
		occupied[pos]=true
		if npc.has("unova_trainer"):
			if teams.has(npc.unova_trainer) or not league or int(npc.sight)>0:
				report("untimely challenge "+str(pos));return
			teams[npc.unova_trainer]=true
	if not league:
		if occupied.size()<7:report("missing players "+str(occupied.size()));return
		practice_cast+=occupied.size()
		return
	if teams.size()!=6:report("trainer count "+str(teams));return
	for npc in world.npcs:
		if not npc.has("unova_trainer"):continue
		var pos:=vec(npc.at)
		var found:=false
		for d in [D,U,L,R]:
			if occupied.has(pos+d) or not world.warp_at(pos+d).is_empty() or world.is_blocked(pos+d):continue
			if not seek(pos.x+d.x,pos.y+d.y):return
			world.facing=DIR[-d]
			world.step_interact()
			if world.last_npc.get("unova_trainer","")!=npc.unova_trainer:report("cannot talk "+str(pos));return
			world.last_event=""
			world.last_npc={}
			found=true
			break
		if not found:report("blocked "+str(pos));return
		challenges+=1

func fixture(index:int,weekday:int)->void:
	var landing_x:=27 if index==0 else 9
	var hall:=79+index*5
	var sport:int=ROTATION[index][weekday]
	var dest:=vec(DOCKS[sport])
	var flag:="u2_champion" if era=="b2" else "u1_ghetsis"
	game._flags()[flag]=false
	set_day(weekday)
	if not issues.is_empty():return
	var stand:=30 if index==0 else 6
	var outside:Dictionary=world.object_at(Vector2i(stand,17))
	var shown:String=outside.get("text","").split("\n")[0]
	var expected:String="walk_stadium" if sport==83 else ("walk_tennis" if sport==86 else "walk_pitch_"+str(sport))
	var found:=false
	for prop in world.map_data.hoenn_art.p:
		if prop[1]==landing_x and prop[2]==17 and str(prop[0]).ends_with(expected+".png"):found=true
	if PLACES[sport] not in shown or not found:report("wrong street venue "+expected+" "+shown);return
	read_at(stand,18,"up")
	exterior+=1
	if not observed.has(era+PLACES[sport]):await photo("outside-"+str(sport))
	pass_at(landing_x,18,U,hall,10,18)
	if not observed.has(era+PLACES[sport]):await photo("doors-"+str(sport))
	set_day(weekday)
	if not issues.is_empty():return
	var title:String=PLACES[sport]
	var attendant:Dictionary=world._npc_at(Vector2i(11,14))
	if title not in attendant.get("lines",[""])[0] or title not in world.object_at(Vector2i(6,6)).get("text","").split("\n")[0]:
		report("wrong fixture "+title+" "+str(attendant).left(120));return
	read_at(6,7,"up")
	pass_at(11,2,U,hall+1,15,28)
	set_day(weekday)
	if not issues.is_empty():return
	var view:String=world.map_data.hoenn_art.street_layer[0]
	if not ResourceLoader.exists(view) or (views.has(view) and views[view]!=title):
		report("wrong gallery "+view);return
	views[view]=title
	var first:=not observed.has(era+title)
	read_at(16,18,"up")
	if first:await photo("gallery-"+str(sport))
	pass_at(16,28,D,hall,11,2)
	set_day(weekday)
	if not seek(11,9):return
	if first:await photo("entrance-"+str(sport))
	leave(U,zone(sport),dest.x,dest.y)
	if not issues.is_empty():return
	if world.map_data.get("unova_sport","")!=title:report("wrong sport");return
	lineup(false)
	if first:await photo("bench-"+str(sport))
	if first and sport==82:
		for xy in [[31,14],[43,28],[47,36],[32,36],[30,50]]:read_at(xy[0],xy[1],"up")
	resume()
	if first:
		var centre:Vector2i={81:Vector2i(18,15),82:Vector2i(32,51),83:Vector2i(48,14),
			86:Vector2i(14,14),87:Vector2i(8,16)}[sport]
		if not seek(centre.x,centre.y):return
		await photo("practice-"+str(sport))
		if sport==86:
			if world.can_step(R):report("went through net")
			seek(18,16)
		if sport==82:
			seek(32,6)
			seek(57,20)
			seek(20,32)
		observed[era+title]=true
	progress(flag)
	lineup(true)
	pass_at(dest.x,dest.y,D,hall,11,9)
	pass_at(11,18,D,"nimbasa",landing_x,18)
	days+=1

func practice_week(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_badge_3":true,"u1_ferris":true,
		"u1_ghetsis":late,"u2_started":late,"u2_colress_4":late,"u2_subway":late,"u2_badge_3":late},true)
	load_walk("nimbasa",Vector2i(27,18))
	for weekday in 7:
		for i in 2:
			if not issues.is_empty():return
			await fixture(i,weekday)

func run()->void:
	var args:=OS.get_cmdline_user_args()
	if args.size()>0 and args[0].is_absolute_path():
		snapshots=args[0]
		DirAccess.make_dir_recursive_absolute(snapshots)
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.snd.music_on=false
	game.snd.sfx_on=false
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,65,[33,57,70,15])]
	world=game.world
	await practice_week(false)
	if issues.is_empty():await practice_week(true)
	Save.clear_test_slot()
	if exterior!=28 or days!=28 or observed.size()!=10 or views.size()!=10 or transitions!=168 or challenges!=168:
		report("incomplete rotation")
	print("UNOVA SPORTS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" outside=",exterior," fixtures=",days," surfaces=",observed.size()," views=",views.size()," practices=",practice_cast,
		" challengers=",challenges," signs=",signs," saves=",restores)
	game.snd.stop_music()
	for effect in game.snd.sfx_pool:effect.stop()
	for frame in 8:await process_frame
	game.queue_free()
	for n in 40:await process_frame
	quit(0 if issues.is_empty() else 1)
