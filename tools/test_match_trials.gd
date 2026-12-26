extends "res://tools/galar_visit.gd"
## Exercise the in-game switches, launch controls, checkpoint resets and
## down-only exits. The full journey covers battles with live parties.
const Gyms=preload("res://core/galar_league_gyms.gd")
var switches:=0
var slides:=0
var drops:=0
var crashes:=0
var landings:=0
var denied:=0

func action(pos:Vector2i,dir:String)->bool:
	if not walk(pos):return false
	world.facing=dir
	game._on_action()
	return true

func snapshot(tag:String)->void:
	game.toast.hide()
	game._refresh_hud()
	if game.hint_label.text.is_empty():issue("no meter")
	await photo(tag)

func water()->void:
	var m:Dictionary=world.map_data.galar_facility
	for i in m.valves.size():
		var at:=vec(m.valves[i])
		var gate:Dictionary=m.gates[i]
		var arch:=Vector2i(int(gate.x),int(gate.y))
		if world.can_enter(arch,Vector2i.UP):issue("no water at "+str(arch));return
		if not action(at+Vector2i.DOWN,"up"):return
		if not world.can_enter(arch,Vector2i.UP):issue("gate closed");return
		switches+=1
		if not store_here():return
		if i==0:await snapshot("open")
		if not walk(arch+Vector2i.UP):return
		if i==3:
			if world.can_enter(Vector2i(8,34),Vector2i.UP):issue("red valve failed to reverse")
			if not walk(arch+Vector2i.DOWN):return
			if not action(at+Vector2i.DOWN,"up"):return
			switches+=1
	if not walk(Vector2i(14,41)):issue("trapped in water course")

func trolley(ver:String)->void:
	var m:Dictionary=world.map_data.galar_facility
	for i in m.cups.size():
		var car:Dictionary=m.cups[i]
		var origin:=vec(car.at)
		var goal:=vec(car.landing)
		var back:=vec(m.returns[i])
		if flood(PackedByteArray(),{},world.player_pos).has(goal):issue("seat bypass");return
		if i==0:
			if not action(origin+Vector2i.DOWN,"up"):return
			while game.panel_open:await process_frame
			if world.player_pos!=origin+Vector2i.DOWN or Gyms.local(game._flags(),4).get("rides",0)!=0:issue("missed bounce")
			crashes+=1
		var turn:=Vector2i.RIGHT if int(car.goal)==3 else Vector2i.LEFT
		if not action(origin+turn,DIR[-turn]):return
		if not action(origin+Vector2i.DOWN,"up"):return
		while game.panel_open:await process_frame
		if world.player_pos!=goal:issue("landing "+str(world.player_pos));return
		landings+=1
		if not store_here():return
		if i==0:await snapshot("seat"+ver)
		if not walk(back+Vector2i.UP) or not walk(back+Vector2i.DOWN):return
		slides+=1
		if world.step(Vector2i.UP):issue("return travelled upstream");return
		denied+=1
		if not action(origin+Vector2i.DOWN,"up"):return
		while game.panel_open:await process_frame
		if world.player_pos!=goal:issue("no rematch");return
		landings+=1
		if world.can_enter(goal+Vector2i.UP*3,Vector2i.UP):issue("trainer gate already open")
		scene({Gyms.key(4,"trainer_%d"%i):true})
	if not walk(Vector2i(14,2)):return
	if not walk(Vector2i(14,41)):return
	if Gyms.local(game._flags(),4).get("rides",0)!=7:issue("lost previous rides")

func pits(ver:String)->void:
	var m:Dictionary=world.map_data.galar_facility
	var safe:=vec(m.checkpoints[0])
	var trap:=Vector2i(-1,-1)
	for pos in travel:
		if Gyms.detector(m,pos,game._flags())==0:
			trap=pos
			break
	var dir:Vector2i=Vector2i.UP
	for v in DIR:
		if not travel.has(trap-v) or Gyms.detector(m,trap-v,game._flags())==0:continue
		dir=v
		break
	if trap.x<0:issue("no trap");return
	for i in 2:
		if not walk(trap-dir):return
		if Gyms.detector(m,world.player_pos,game._flags())!=1:issue("sensor")
		if i:await snapshot("pit"+ver)
		world.running=true
		if not world.step(dir):issue("hole became a wall");return
		game._after_step()
		world.tick_walk(1.0)
		if world.player_pos!=safe or game.run_held or not game.held_dir.is_empty():issue("wrong reset");return
		if not store_here():return
		var seen:Array=Gyms.local(game._flags(),6).get("revealed",[])
		var count:=0
		for npc in world.npcs:
			if npc.get("role")=="g_fac_hole" and vec(npc.at)==trap:count+=1
		if seen.size()!=1 or vec(seen[0])!=trap or count!=1:issue("mismatched hole "+str([seen,count,trap]))
		drops+=1

func test(n:int,ver:String)->void:
	var id:="galar_turffield_mission" if n==1 else Gyms.id(n,"mission")
	var flags:={"g_started":true,"g_version":ver,"g_starter":813,"g_band":true,"g_gym_registered":true}
	for i in range(1,n):flags["g_badge_%d"%i]=true
	flags[Gyms.key(n,"ready")]=true
	game._flags().clear()
	enter(id,flags)
	await snapshot(str(n)+ver)
	match n:
		2:await water()
		4:await trolley(ver)
		6:await pits(ver)
		3,5,7,8:
			var row:Array=world.map_data.galar_facility.trainers[0]
			if not face(vec(row),"role","g_fac_trainer_0"):return
			await snapshot("rival"+str(n))
			if not store_here():return

func run()->void:
	await begin("galar")
	for n in range(1,9):
		for ver in (["sword","shield"] if n in [4,6] else ["sword"]):
			await test(n,ver)
			if problems:break
		if problems:break
	if switches!=5 or drops!=4 or crashes!=2 or slides!=6 or denied!=6 or landings!=12 or saved!=18:issue("coverage")
	print("TRIALS ","PASS" if not problems else "FAIL"," steps=",steps," valves=",switches," slides=",slides," reverse_denied=",denied,
		" pits=",drops," rides=",landings," rebounds=",crashes," saved=",saved," issues=",problems)
	await done()
