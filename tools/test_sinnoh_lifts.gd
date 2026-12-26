extends "res://tools/test_sinnoh_mines.gd"
## Enter every cabin on all three lanes, both directions. Test the same
## queued turns as a held touch key, and a mid-trip save in each direction.
const FAMILY:="pokemon_league_"
const MEMBERS:=["aaron","bertha","flint","lucian","champion"]
var tracks:=0
var saves:=0
var holds:=0
var guards:=0
var Campaign

func ride_cabin(x:int,top:int,bot:int,d:Vector2i)->void:
	if not seek(x,top if d==D else bot):return
	var start:Vector2i=world.player_pos
	if world.auto_step_dir()!=Vector2i.ZERO:report("lift extends across the concourse");return
	for i in range(1,bot-top+1):
		if not world.step(d):report("lift refuses step "+str(i));return
		world.tick_walk(0.047)
		var active:Array=world.find_children("LeagueLift","Node2D",true,false).filter(func(n):return not n.get_parent().is_queued_for_deletion())
		if active.size()!=1:report("missing or double car");return
		var car=active[0]
		car._process(0.047)
		if i>1 and i<bot-top and (world.frame_col!=0 or car.position.x!=48 or absf(car.position.y-world.render_pos.y*16)>1):
			report("detached platform")
			return
		world.tick_walk(1.)
		if world.player_pos!=start+d*i:report("overshot "+str(world.player_pos));return
		if i==bot-top:break
		if i==floori((bot-top)*0.5) and x==4:
			if not game._persist():report("save refused");return
			game._restore_from_save()
			game._close_all_dialogs()
			world.finish_walk()
			if world.map_data.id!=current or world.player_pos!=start+d*i:report("displaced after load");return
			saves+=1
		if world.auto_step_dir()!=d or world.step(L) or world.step(R) or world.step(-d):
			report("escaped cabin "+str(world.player_pos)+" "+str(world.auto_step_dir()))
			return
		holds+=1
	if world.auto_step_dir()!=Vector2i.ZERO or world.on_lift():report("car did not stop");return
	tracks+=1

func rooms()->void:
	for member in MEMBERS:
		var key:String=FAMILY+"elevator_to_"+member+"_room"
		var bot:=21 if member=="champion" else 13
		load_start(key,4,4)
		for x in [3,4,5]:
			world.running=x!=3
			ride_cabin(x,4,bot,D)
			ride_cabin(x,4,bot,U)
			if not issues.is_empty():return
		await process_frame

func verify_locks(rematch:bool)->void:
	if not issues.is_empty():return
	var flags:Dictionary=game._flags()
	flags.s_champion=rematch
	var phase:String="s_again_" if rematch else "s_"
	for member in MEMBERS:
		flags.erase(phase+("cynthia" if member=="champion" else member))
	for i in MEMBERS.size():
		var member:String=MEMBERS[i]
		if i>0:
			for suffix in ["","elevator_to_"]:
				var target:={"map":"sinnoh_"+FAMILY+suffix+member+"_room","region":"sinnoh"}
				if Campaign.gate(target,flags)=="":report("skipped "+member);return
				guards+=1
			flags[phase+MEMBERS[i-1]]=true
		var room:String=FAMILY+member+"_room"
		var entry:={"map":"sinnoh_"+room,"region":"sinnoh"}
		if Campaign.gate(entry,flags)!="":report("locked room "+room);return
		load_start(room,8,17 if member=="champion" else 10)
		var back:={"map":"sinnoh_"+FAMILY+"elevator_to_"+member+"_room","region":"sinnoh"}
		if Campaign.gate(back,flags,world.map_data)=="":report("escaped via entrance "+room);return
		guards+=1
		if member!="champion":
			var point:=Vector2i(8,2)
			if world._npc_at(point).is_empty():report("exit open at "+room);return
			flags[phase+member]=true
			world.refresh_story_actors(flags)
			if not world._npc_at(point).is_empty():report("exit guard did not leave "+room);return
			flags.erase(phase+member)
			guards+=1
		else:
			var goal:={"map":"sinnoh_"+FAMILY+"hallway_to_hall_of_fame","region":"sinnoh"}
			if Campaign.gate(goal,flags)=="":report("champion skip");return
			flags[phase+"cynthia"]=true
			if Campaign.gate(goal,flags)!="":report("champion not recognised");return
			guards+=1
	Campaign.leave_league(world.map_data,{},flags)
	for name in ["aaron","bertha","flint","lucian","cynthia"]:
		if flags.get(phase+name,false):report("lingering victory "+phase+name)
		if rematch and not flags.get("s_"+name,false):report("cleared first win on rematch "+name)

func run()->void:
	db=root.get_node("Data")
	Side=load("res://core/sinnoh_side.gd")
	Campaign=load("res://core/sinnoh_campaign.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"sinnoh")
	game._close_all_dialogs()
	world=game.world
	era="sinnoh"
	world.taken=game._flags()
	game._flags().merge({"s_started":true,"s_league_admitted":true,"s_waterfall":true},true)
	var team:=load("res://core/party.gd")
	game.save_data.party=team.compact([team.make(392,78,[53,89,370,14])])
	await rooms()
	verify_locks(false)
	for key in Campaign.LEAGUE:game._flags()[key]=true
	verify_locks(true)
	if [tracks,saves,holds,guards]!=[30,10,288,36] and issues.is_empty():report("missed cabin")
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	print("LEAGUE LIFTS ","PASS" if issues.is_empty() else "FAIL"," lifts=",tracks," holds=",holds," saves=",saves," guards=",guards," ",issues)
	quit(int(not issues.is_empty()))
