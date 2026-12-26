extends "res://tools/test_sinnoh_theatre.gd"
## Only the first direction of each glide is supplied. All remaining
## steps and impacts come from the live world controller.
const ARENA:="snowpoint_city_gym"
const KEYS:={"L":L,"R":R,"U":U,"D":D}
const SHORT:="LLLURRULDDLLDRRRULDLLUUUUUUUUU"
const ALL:="LLLURLURDRDRDRLDRRUDRUULRDLLDRRLLLURRULUULURDRDLLLUUUUUUUUUUUU"
const STOPS:=[
	["DDDDDDDLLU",2,14,2,13],
	["RDLDRUL",3,5,3,6],
	["URDDD",5,15,5,16],
	["URRDLL",12,28,12,27],
	["RRULUU",17,4,17,3],
	["RD",18,14,18,15],
	["RU",21,10,21,9],
	["DLLL",11,28,-1,-1]
]
var glides:=0
var guards:=0
var shattered:=0
var staff:=0
var backups:={}

func remember()->void:
	if not issues.is_empty():return
	var p:Vector2i=world.player_pos
	var d:Vector2i=world.last_dir
	var moving:bool=world.is_ice(p)
	game._persist()
	game._restore_from_save()
	game._close_all_dialogs()
	world.finish_walk()
	if world.player_pos!=p or (moving and d!=world.last_dir):
		report("lost skating momentum "+str([p,d,world.player_pos,world.last_dir]))
	restored+=1

func skim(keys:String)->void:
	for key in keys:
		if not issues.is_empty():return
		var d:Vector2i=KEYS[key]
		if not world.step(d):report("blocked "+str([world.player_pos,key,glides]));return
		for n in 32:
			world.tick_walk(1.)
			steps+=1
			if world.is_ice(world.player_pos) and not backups.has(d) and n==2:
				backups[d]=true
				remember()
			var steer:Vector2i=world.auto_step_dir()
			if steer==Vector2i.ZERO:break
			if steer!=d or world.step(Vector2i(d.y,-d.x)):report("steered off glide");return
			guards+=1
			if not world.step(steer):report("stopped early");return
		glides+=1

func tour(full:bool)->void:
	if not issues.is_empty():return
	game._flags().erase("pl_gym_sinnoh_"+ARENA)
	load_start("snowpoint",15,31)
	crossing(U,ARENA,11,28)
	if not issues.is_empty():return
	skim(ALL if full else SHORT)
	if not issues.is_empty():return
	if world.player_pos!=Vector2i(11,4):report("wrong summit "+str(world.player_pos));return
	var hits:int=Gym.state(world).get("broken",[]).size()
	shattered+=hits
	if hits!=(19 if full else 12):report("wrong snow total "+str(hits));return
	remember()
	if world.npcs.filter(func(n):return n.platinum_gfx=="OBJ_EVENT_GFX_SNOWBALL").size()!=19-hits:report("snow respawned")
	if full:
		if not use_at(11,4):return
		check_scene("s_badge_7",true)
		for row in STOPS:
			skim(row[0])
			if not issues.is_empty():return
			if world.player_pos!=Vector2i(row[1],row[2]):report("missed rest "+str(row));return
			if row[3]<0:break
			var pos:=Vector2i(row[3],row[4])
			world.facing=DIR[pos-world.player_pos]
			world.last_npc={}
			world.step_interact()
			if world.last_npc.is_empty() or Gym.point(world.last_npc.at)!=pos:report("missed coach "+str(row));return
			staff+=1
	else:skim("DDDDDDDDDDDD")
	crossing(D,"snowpoint",15,31)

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
	game._flags().merge({"s_mine":true,"s_poketch":true,"s_coronet_cyrus":true,"s_fantina_ready":true},true)
	game._flags().merge({"s_acuity_ledge":true,"s_verity_mars":true,"s_badge_6":true},true)
	tour(false)
	await process_frame
	tour(true)
	if issues.is_empty() and [backups.size(),shattered,staff,bosses]!=[4,31,7,1]:report("incomplete rink")
	print("ICE SCHOOL ","PASS" if issues.is_empty() else "FAIL"," entries=",transitions," glides=",glides," locked=",guards,
		" snow=",shattered," staff=",staff," reloads=",restored," battles=",bosses," steps=",steps," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
