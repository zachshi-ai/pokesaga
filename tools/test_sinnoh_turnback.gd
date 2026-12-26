extends "res://tools/test_sinnoh_ruins.gd"
## Drive the real exits. Only the random draws are prescribed in boundary
## cases, using the same destination function as normal arrival.
const Maze=preload("res://core/platinum_maze.gd")
var runs:=0
var awards:=0
var rooms:={}

func dispatch(roll:int,variant:int=1)->void:
	if not issues.is_empty():return
	var state:Dictionary=world.taken.pl_turnback
	state.next=Maze.next_room(state,roll,variant)

func through(d:=Vector2i.UP)->void:
	if not issues.is_empty():return
	var state:Dictionary=world.taken.pl_turnback
	var p:=Vector2i(11,1) if d==Vector2i.UP else Vector2i(11,20)
	var q:=Vector2i(11,20) if d==Vector2i.UP else Vector2i(11,1)
	var expected:String=state.next
	if current==Maze.LAST or (vec(state.entry)==p and int(state.pillars)<3):expected=Maze.ENTRY
	leave(p.x,p.y,d,expected.trim_prefix("sinnoh_"),q.x,q.y)
	if current.begins_with("sinnoh_turnback_cave_pillar_") and current!=Maze.COLUMN:rooms[current]=true
	if expected==Maze.ENTRY and (state.rooms!=0 or state.pillars!=0):report("vestibule counted")

func note()->void:
	if not seek(11,15):return
	world.facing="up"
	game._on_action()
	if game._dialogs.is_empty():report("invisible inscription")
	game._close_all_dialogs()

func tour(length:int,reward:String,shuffle:=false)->void:
	if not issues.is_empty():return
	if current!=Maze.ENTRY or world.taken.pl_turnback.rooms!=0:report("not a fresh trial")
	var passed:=0
	for i in range(1,31):
		if not issues.is_empty():return
		if not shuffle:
			# Cover all six obstacle layouts on each of the three legs.
			var n:=int(length/3.0)
			dispatch(24 if i==n or i==n*2 or i==length else 25,1+(i-1)%6)
		through()
		if current==Maze.ENTRY:break
		if int(world.taken.pl_turnback.rooms)!=i:report("miscount "+str(i))
		if current==Maze.COLUMN:
			passed+=1
			note()
			if int(world.taken.pl_turnback.pillars)!=passed:report("wrong column")
			if passed==3:
				length=i
				if shuffle:reward="REAPER_CLOTH" if i==3 else "RARE_BONE" if i<=15 else "STARDUST"
				break
	if passed<3:
		if current!=Maze.ENTRY:through()
		if current!=Maze.ENTRY or (not shuffle and reward!=""):report("trial stopped early")
		runs+=1
		return
	if not issues.is_empty():return
	# Even the original entry now opens into the terminal chamber.
	through(Vector2i.DOWN)
	if not issues.is_empty():return
	if current!=Maze.LAST or int(world.taken.pl_turnback.rooms)!=length:
		report("did not reach sanctuary")
		return
	var before:int=game._bag_count(Side.item_name(reward))
	if not seek(9,15):return
	if world._npc_at(Vector2i(9,14)).is_empty():report("no offering for "+str(length))
	world.facing="up"
	game._on_action()
	game._close_all_dialogs()
	if game._bag_count(Side.item_name(reward))!=before+1:report("missing "+reward+" after "+str(length))
	if Save.load_game().flags.pl_turnback.offer!="":report("second offering on reload")
	game._on_action()
	game._close_all_dialogs()
	if not world._npc_at(Vector2i(9,14)).is_empty() or game._bag_count(Side.item_name(reward))!=before+1:report("repeated offering")
	awards+=1
	through()
	runs+=1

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
	game._flags().merge({"s_started":true,"s_champion":true,"s_national_dex":true,"s_giratina":true,"s_caught_487":true},true)
	world.taken=game._flags()
	load_start("spring",31,16)
	crossing(Vector2i.UP,"turnback_cave_entrance",11,16)
	note()
	dispatch(25)
	through()
	through(Vector2i.DOWN)
	tour(3,"REAPER_CLOTH")
	tour(4,"RARE_BONE")
	tour(15,"RARE_BONE")
	tour(16,"STARDUST")
	tour(30,"STARDUST")
	tour(31,"")
	tour(0,"",true)
	leave(11,16,Vector2i.DOWN,"spring",31,16)
	if runs!=7 or rooms.size()!=18:report("rooms missing")
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	print("TURNBACK ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," trials=",runs,
		" layouts=",rooms.size()," awards=",awards," transfers=",transitions," ",issues)
	quit(int(not issues.is_empty()))
