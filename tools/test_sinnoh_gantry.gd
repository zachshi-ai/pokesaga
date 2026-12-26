extends "res://tools/test_sinnoh_theatre.gd"
## Enter from Canalave and ride every platform in both directions.
## Each leg ends with the platform, its initial end and the actual landing.
const BRIDGE:="canalave_city_gym"
const COMPASS:={"U":U,"L":L,"D":D,"R":R}
const ROUTE:=[
	["B0", "UUUUUUUULLLLLLLLUUUUUURRR", 11, 13, 1],
	["B1", "UD", 11, 13, 0],
	["C0", "RRRR", 15, 13, 1],
	["C1", "UD", 15, 13, 0],
	["D0", "DDDRRRUUUR", 19, 13, 1],
	["D1", "UD", 19, 13, 0],
	["E0", "RRRRR", 24, 13, 1],
	["E1", "UD", 24, 13, 0],
	["E0", "UD", 24, 13, 1],
	["I1", "DDRRRRRDDDDDDD", 29, 22, 0],
	["I0", "UD", 29, 22, 1],
	["I1", "UD", 29, 22, 0],
	["F0", "LDDDDLLULLLLUUUL", 21, 22, 1],
	["F1", "UD", 21, 22, 0],
	["F0", "UD", 21, 22, 1],
	["K1", "LLL", 11, 22, 1],
	["K0", "LR", 18, 22, 1],
	["K1", "RL", 11, 22, 1],
	["J0", "LLULLLLLLLDDDDDRRR", 5, 26, 2],
	["J1", "UD", 5, 26, 1],
	["J0", "UD", 5, 26, 2],
	["P0", "RRRR", 21, 26, 2],
	["P1", "RL", 9, 26, 2],
	["Q1", "LLUULLLLLUU", 2, 19, 2],
	["Q0", "UD", 2, 22, 2],
	["Q1", "DU", 2, 19, 2],
	["O0", "UUUUUUURRRRR", 22, 12, 2],
	["O1", "RL", 7, 12, 2],
	["M0", "LLUUUUUUUURRRRR", 14, 4, 2],
	["M1", "RL", 10, 4, 2],
	["M0", "LR", 14, 4, 2],
	["N0", "RRRRR", 22, 4, 2],
	["N1", "RL", 19, 4, 2],
	["N0", "LR", 22, 4, 2],
	["R0", "RRDDRRDDDDDDDDDD", 26, 22, 2],
	["R1", "DU", 26, 16, 2],
	["R0", "UD", 26, 22, 2],
	["S1", "DDRRRUU", 29, 16, 2],
	["S0", "UD", 29, 22, 2],
	["S1", "DU", 29, 16, 2],
	["L1", "UUUUUUU", 29, 9, 1],
	["L0", "UD", 29, 9, 2],
	["L1", "UD", 29, 9, 1],
	["G1", "UUUUULLLLLLDDDDDRR", 25, 9, 0],
	["G0", "UD", 25, 9, 1],
	["G1", "UD", 25, 9, 0],
	["A0", "LLLLLLLLL", 16, 9, 3],
	["A1", "UD", 16, 9, 0],
	["A0", "UD", 16, 9, 3],
	["U0", "UUUUURRR", 26, 4, 3],
	["U1", "RL", 19, 4, 3],
	["U0", "LR", 26, 4, 3],
	["W0", "RRDRDD", 29, 23, 3],
	["W1", "DU", 29, 7, 3],
	["W0", "UD", 29, 23, 3],
	["V1", "DDLDLL", 5, 26, 3],
	["V0", "LR", 26, 26, 3],
	["V1", "RL", 5, 26, 3],
	["X1", "LLULUU", 2, 12, 3],
	["X0", "UD", 2, 23, 3],
	["X1", "DU", 2, 12, 3],
	["T1", "UUURRRRR", 7, 9, 0],
	["T0", "UD", 7, 9, 3],
	["T1", "UD", 7, 9, 0],
	["D0", "DDDDDDDRRRRRRRRRRRUUUR", 19, 13, 1],
	["H1", "DRDDDDDRRRRDDDR", 25, 22, 0],
	["H0", "UD", 25, 22, 1],
	["H1", "UD", 25, 22, 0],
	["T0", "UUUUULLLLULLLLLUUUULLLLLLLLUUUL", 7, 9, 3],
	["X0", "LLLLLDDD", 2, 23, 3],
	["V0", "DDDRRR", 26, 26, 3],
	["W1", "RRURUU", 29, 7, 3],
	["U1", "UUULLL", 19, 4, 3],
	["boss", "LLL", 16, 4, 3],
	["U0", "RRR", 26, 4, 3],
	["W0", "RRDRDD", 29, 23, 3],
	["V1", "DDLDLL", 5, 26, 3],
	["X1", "LLULUU", 2, 12, 3],
	["T1", "UUURRRRR", 7, 9, 0],
	["exit", "DDDDDDDDDDDDDDDDDDRRRRRRRRR", 16, 27, 0],
]
var visited:={}
var decks:={}
var rolling:=0
var checks:=0
var boardings:=0

func verify(z:int)->void:
	if not issues.is_empty():return
	var icons:=marks()
	if Gym.floor_phase(world)!=z or (z>0 and not icons.has("phase_%d"%z)):report("stale floor "+str(z))
	var m:Dictionary=world.map_data.platinum_gym
	var state:=Gym.state(world)
	for i in m.platforms.size():
		var ends:Array=m.platforms[i]
		var off:=int(state.get(str(i),ends[6]))*3
		var key:="lift_"+str(i)
		if int(ends[off+2])!=z:
			if icons.has(key):report("phantom "+key)
		elif icons.get(key)!=Vector2i(int(ends[off]),int(ends[off+1]))*16:report("missing "+key)
	if decks.has(z):return
	decks[z]=true
	if world.objects.size()!=(2 if z==0 else 0):report("wrong statues")
	for n in world.map_data.npcs:
		var p:=Gym.point(n.at)
		if world._npc_at(p).get("local_id","")==n.local_id:
			if int(n.elevation)!=z*10:report("actor from wrong floor")
		elif int(n.elevation)==z*10:report("missing "+n.local_id)
	for i in 1024:
		var at:=Vector2i(i%32,floori(i/32.0))
		if world.blocked_by_terrain(at)!=(int(m.states[z][i])!=0):report("wrong tile "+str(at))
		checks+=1

func leg(row:Array)->void:
	for letter in row[1]:
		if not issues.is_empty():return
		var d:Vector2i=COMPASS[letter]
		var here:Vector2i=world.player_pos
		if not world.step(d):report("blocked at "+str([here,letter,row]));return
		world.tick_walk(world._step_duration+0.001)
		if world.walking:
			# Press again during the crossing and inspect the platform.
			var end:Vector2i=world.player_pos
			var half:Vector2=(Vector2(here+d)+Vector2(end))/2.0
			if not is_instance_valid(world.lift_pad):report("no carriage");return
			if world.step(d):report("sprint escaped the carriage");return
			world.tick_walk(world._step_duration/2.0-world.walk_timer)
			if world.render_pos!=half or world.lift_pad.position!=half*16:report("shuttle desync "+str([world.render_pos,world.lift_pad.position,half,world.walk_timer,world._step_duration]))
			world.tick_walk(1.)
			if world.walking or world.walk_carry!=0. or world.render_pos!=Vector2(end):report("overran the stop")
			rolling+=1
		steps+=1
	if world.player_pos!=Vector2i(row[2],row[3]):report("landed "+str(world.player_pos)+" expected "+str(row));return
	verify(row[4])
	if row[0]=="boss":
		if use_at(16,4):check_scene("s_badge_6",true)
	elif row[0]!="exit":
		var index:int=row[0].unicode_at(0)-65
		if int(Gym.state(world)[str(index)])!=1-int(row[0][1]):report("wrong side "+str(row))
		boardings+=1
		if visited.has(row[0]):return
		visited[row[0]]=true
		if row[0] in ["B0","K1","Q1","V1","T1"]:
			var p:Vector2i=world.player_pos
			var icons:=marks()
			game._persist()
			game._restore_from_save()
			world.finish_walk()
			game._close_all_dialogs()
			if world.player_pos!=p or marks()!=icons:report("lost the platform on reload "+str(row))
			verify(row[4])
			restored+=1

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
	game._flags().merge({"s_canalave_rival":true,"s_surf":true,"s_badge_5":true},true)
	load_start("canalave",7,28)
	crossing(U,BRIDGE,16,27)
	verify(0)
	leg(ROUTE[0])
	# Abandon the puzzle upstairs, then arrive from the street.
	load_start("canalave",7,28)
	crossing(U,BRIDGE,16,27)
	verify(0)
	if not Gym.state(world).is_empty():report("unattended lift")
	for i in ROUTE.size():
		if not issues.is_empty():break
		leg(ROUTE[i])
		if i%4==0:await process_frame
	crossing(D,"canalave",7,28)
	if issues.is_empty() and [checks,visited.size(),bosses,restored]!=[4096,48,1,5]:report("incomplete circuit")
	print("CANALAVE GANTRY ","PASS" if issues.is_empty() else "FAIL"," rides=",boardings," tram=",rolling," ends=",visited.size(),
		" floors=",decks.size()," cells=",checks," reloads=",restored," battles=",bosses," steps=",steps," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
