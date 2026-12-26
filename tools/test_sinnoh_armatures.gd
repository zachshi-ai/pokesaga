extends "res://tools/test_sinnoh_theatre.gd"

const SUN:="sunyshore_city_gym_room_"
var phases:={}
var touched:={}
var blades:=0
var handwheels:=0
var recoveries:=0

func phase(k:int)->void:
	if not issues.is_empty():return
	if k!=Gym.floor_phase(world) or (k!=0 and not marks().has("phase_%d"%k)):report("stale frame "+str(k))
	phases[current+str(k)]=true
	var m:Dictionary=world.map_data.platinum_gym
	if m.kind=="clock":
		for j in 169:
			var blocked:=int(m.states[k][j])!=0
			var p:=Vector2i(5+j%13,7+floori(j/13.))
			if world.blocked_by_terrain(p)!=blocked:report("clock "+str(p))
			blades+=1
		for x in [1,2,3,4,18,19,20,21]:
			if world.blocked_by_terrain(Vector2i(x,19))!=bool(m.fountain[k][x-1]):report("fountain")
	else:
		for i in m.regions.size():
			var b:Array=m.regions[i]
			for y in range(int(b[1]),int(b[1])+int(b[3])):
				for x in range(int(b[0]),int(b[0])+int(b[2])):
					if world.blocked_by_terrain(Vector2i(x,y))!=(float(i) in m.states[k]):report("gear "+str(k)+" at "+str(Vector2i(x,y)))
					blades+=1

func reload_at(k:int)->void:
	if not issues.is_empty():return
	var here:Vector2i=world.player_pos
	game._persist()
	game._restore_from_save()
	world.finish_walk()
	game._close_all_dialogs()
	if world.map_data.id!=current or world.player_pos!=here:report("reload "+str(here)+" -> "+str(world.player_pos))
	phase(k)
	restored+=1

func garden()->void:
	game._flags().merge({"s_garden_door":true,"s_forest_exit":true},true)
	load_start("eterna",24,51)
	crossing(U,"eterna_city_gym",11,27)
	phase(0)
	if not use_at(14,23):return
	check_scene("s_lass_caroline",true)
	reload_at(1)
	if not use_at(20,16,"down"):return
	check_scene("s_aroma_lady_jenna",true)
	reload_at(2)
	if not use_at(2,8):return
	check_scene("s_aroma_lady_angela",true)
	reload_at(3)
	if not use_at(11,4):return
	check_scene("s_badge_2",true)
	reload_at(4)
	leave(11,27,D,"eterna",24,51)

func route(target:Vector2i,needed:=-1)->bool:
	if not issues.is_empty():return false
	var m:Dictionary=world.map_data.platinum_gym
	var turn:={}
	var arms:={}
	for button in m.buttons:turn[vec(button)]=int(button[2])
	for j in m.regions.size():
		var r:Array=m.regions[j]
		for y in range(int(r[1]),int(r[1])+int(r[3])):
			for x in range(int(r[0]),int(r[0])+int(r[2])):
				arms[Vector2i(x,y)]=j
	var begin:=Vector3i(world.player_pos.x,world.player_pos.y,Gym.floor_phase(world))
	var queue:Array[Vector3i]=[begin]
	var prev:={begin:null}
	var index:=0
	var node:=begin
	while index<queue.size():
		node=queue[index]
		index+=1
		var p:=Vector2i(node.x,node.y)
		if p==target and (needed<0 or needed==node.z):break
		for d in DIR:
			var v:Vector2i=p+d
			if arms.has(v):
				if float(arms[v]) in m.states[node.z]:continue
			elif world.is_blocked(v):continue
			var t:=Vector3i(v.x,v.y,posmod(node.z+int(turn.get(v,0)),4))
			if not prev.has(t):
				prev[t]=node
				queue.append(t)
	if Vector2i(node.x,node.y)!=target or not (needed<0 or needed==node.z):return false
	var path:Array[Vector3i]=[]
	while node!=begin:
		path.push_front(node)
		node=prev[node]
	for t in path:
		var v:=Vector2i(t.x,t.y)
		var d:Vector2i=v-world.player_pos
		if not world.step(d):
			report("unwalkable gear "+str(world.player_pos)+" -> "+str(v))
			return false
		world.tick_walk(1.)
		steps+=1
		if world.player_pos!=v or Gym.floor_phase(world)!=t.z or world.is_blocked(v):
			report("turn on "+str(t));return false
		if turn.has(v):
			touched[current+str(v)]=true
			phase(t.z)
	return true

func rewind(n:int)->void:
	if not issues.is_empty():return
	var chosen:int=[0,3,2][n]
	var start:=Vector2i(8,14) if n==1 else Vector2i(9,21)
	load_start(SUN+str(n),start.x,start.y)
	Gym.state(world).rotation=chosen
	world._rebuild()
	var here:=Vector2i(6,13) if n==1 else Vector2i(13,20)
	if not seek(here.x,here.y):return
	reload_at(chosen)
	if route(Vector2i(start.x,2)):report("crossed jam "+str(world.player_pos))
	for decide in [false,true]:
		if not use_at(here.x,here.y,"left" if n==1 else "right"):return
		if game._dialogs.is_empty() or not game._dialogs[-1].ask_mode:report("no handwheel "+feature);return
		game._dialogs[-1]._pick(decide)
		game._close_all_dialogs()
		phase(0 if decide else chosen)
		handwheels+=1
	if not route(Vector2i(start.x,2)):report("bridge not reset")
	recoveries+=1

func gears()->void:
	if not issues.is_empty():return
	game._flags().merge({"s_reported":true,"s_lighthouse":true},true)
	rewind(1)
	rewind(2)
	for i in [1,2,3]:game._flags().erase("pl_gym_sinnoh_"+SUN+str(i))
	load_start("sunyshore",13,12)
	crossing(U,SUN+"1",8,14)
	for i in [1,2,3]:
		if not issues.is_empty():return
		phase(0)
		for button in world.map_data.platinum_gym.buttons:
			if not route(vec(button)):report("cannot reach control "+str(button));return
			reload_at(Gym.floor_phase(world))
		for n in 4:
			if phases.has(current+str(n)):continue
			var pressed:=false
			for row in world.map_data.platinum_gym.buttons:
				if route(vec(row),n):pressed=true;break
			if not pressed:report("unseen phase "+str(n))
		await process_frame
		if i==1:
			if not route(Vector2i(8,2)):report("no first transfer")
			crossing(U,SUN+"2",9,21)
		elif i==2:
			if not route(Vector2i(9,2)):report("no second transfer")
			crossing(U,SUN+"3",11,25)
	if not route(Vector2i(11,4)):report("no leader access");return
	if not use_at(11,4):return
	check_scene("s_badge_8",true)
	if not route(Vector2i(11,25)):report("no return 3");return
	crossing(D,SUN+"2",9,2)
	if not route(Vector2i(9,21)):report("no return 2");return
	crossing(D,SUN+"1",8,2)
	if not route(Vector2i(8,14)):report("no return 1");return
	crossing(D,"sunyshore",13,12)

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
	game.save_data.party=members.compact([members.make(392,99,[53,89,70,431]),members.make(395,79,[57,127,432])])
	game._flags().merge({"s_mine":true,"s_poketch":true,"s_coronet_cyrus":true,"s_fantina_ready":true},true)
	garden()
	game._heal_party()
	await gears()
	if issues.is_empty() and [phases.size(),touched.size(),bosses,handwheels,recoveries]!=[17,9,5,4,2]:report("not all mechanisms reached")
	print("CLOCK AND GEARS ","PASS" if issues.is_empty() else "FAIL"," crossings=",transitions,
		" phases=",phases.size()," buttons=",touched.size()," handwheels=",handwheels," recoveries=",recoveries,
		" surfaces=",blades," restores=",restored," battles=",bosses," steps=",steps," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
