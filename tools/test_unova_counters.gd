extends "res://tools/test_unova_stations.gd"
## Check each street service in both chapters including the move and
## PP arrays after reloading, the second confirmation and exact cost.
var desks:=0
var refusal:=0
var confirmed:=0
var cost:=0
var teaching:=0
const PAYMENT:="心之鳞片"

func clerk(here:Vector2i,expected:int)->void:
	if not seek(here.x,here.y):return
	var face:=here+U
	if world.is_desk(face):face+=U
	if int(world._npc_at(face).get("move_desk",-1))!=expected:
		report("counter "+str(expected)+" not at "+str(face));return
	world.facing="up"
	game._on_action()

func transact(learning:Vector2i,forgetting:Vector2i)->void:
	var who:String=game.save_data.party[0].name
	var capacity:int=game.save_data.party[0].pp[1]
	for option in ["保留","确认遗忘"]:
		clerk(forgetting,2260)
		press(who,"让哪只")
		press(db.move_of(33).name,"选择要忘掉")
		press(option,"让"+who)
		game._close_all_dialogs()
		resume()
		if not issues.is_empty():return
		var mon:Dictionary=game.save_data.party[0]
		if mon.moves.size()!=(2 if option=="保留" else 1) or mon.moves.size()!=mon.pp.size() or int(mon.pp[-1])!=capacity:
			report("forgot wrong move");return
		confirmed+=1
	clerk(learning,2261)
	if game._dialogs.is_empty():report("free lesson");return
	refusal+=1
	game._close_all_dialogs()
	load("res://core/unova_side.gd").give(game,"HEART_SCALE")
	for label in ["离开",db.move_of(33).name]:
		clerk(learning,2261)
		press(who,"帮哪只")
		press(label,"用一枚心之鳞片")
		game._close_all_dialogs()
		resume()
		if not issues.is_empty():return
		var count:=1 if label=="离开" else 0
		if game._bag_count(PAYMENT)!=count:report("wrong cost");return
		var mon:Dictionary=game.save_data.party[0]
		if mon.moves.size()!=2-count or mon.moves.size()!=mon.pp.size() or int(mon.moves[0])!=43:
			report("lost restored move");return
		if not count and (int(mon.moves[1])!=33 or int(mon.pp[1])!=int(db.move_of(33).pp)):
			report("lost PP");return
		cost+=1
	desks+=2

func study_at(here:Vector2i,ultimate:bool)->void:
	var move:=338 if ultimate else 520
	var script:=2281 if ultimate else 2282
	var title:="究极招式老师" if ultimate else "誓约招式老师"
	var label:String=game.save_data.party[0].name+" · "+db.move_of(move).name
	for trust in [100,255]:
		game.save_data.party[0].friendship=trust
		clerk(here,script)
		press(label,title)
		game._close_all_dialogs()
		resume()
		if not issues.is_empty():return
		var mon:Dictionary=game.save_data.party[0]
		if mon.moves.any(func(id):return int(id)==move)!=(trust==255) or mon.moves.size()!=mon.pp.size():
			report("trust check");return
		if trust<255:refusal+=1
		else:teaching+=1
	clerk(here,script)
	if game._dialogs.is_empty():report("offered already learned move");return
	game._close_all_dialogs()
	desks+=1

func classes_at(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u1_starter":495,"u1_bridge":true,
		"u1_badge_5":true,"u2_started":late,"u2_badge_5":late,"u2_frigate_port":late,
		"u2_starter":501,"u2_charles":late,"u2_champion":late,"u2_undella":late},true)
	game.save_data.party=[load("res://core/party.gd").make(497,60,[33,43])]
	load_walk("mistralton",Vector2i(54,52))
	var mat:=4 if late else 5
	pass_at(54,52,U,112,mat,8)
	read_at(4,3,"up")
	seek(5,6)
	await photo("school")
	if not late:
		transact(Vector2i(3,5),Vector2i(7,5))
		pass_at(mat,8,D,"mistralton",54,52)
		load_walk("driftveil",Vector2i(27,46))
		leave(U,zone(102),4,8)
		study_at(Vector2i(5,6),false)
		pass_at(4,8,D,"driftveil",27,46)
		load_walk("13",Vector2i(37,75))
		leave(U,zone(373),5,8)
		study_at(Vector2i(3,4),true)
		pass_at(5,8,D,"13",37,75)
		return
	if world.npcs.any(func(n):return n.has("move_desk")):report("staff in both cities")
	pass_at(mat,8,D,"mistralton",54,52)
	game._flags().u2_champion=false
	game._flags().u2_frigate_port=false
	load_walk("pwt",Vector2i(37,18))
	person(35,20,"u2_pwt_guest1")
	person(38,20,"u2_pwt")
	person(40,20,"u2_pwt_guest2")
	pass_at(37,18,U,192,14,25)
	leave(D,"pwt",37,18)
	if not world._npc_at(world.player_pos).is_empty():report("guest on threshold")
	seek(37,21)
	await photo("arrivals")
	seek(25,22)
	await photo("booths")
	transact(Vector2i(21,27),Vector2i(28,27))
	study_at(Vector2i(46,27),true)
	study_at(Vector2i(53,27),false)
	seek(50,22)
	seek(37,18)
	progress("u2_pwt")
	pass_at(37,18,U,192,14,25)
	leave(D,"pwt",37,18)
	resume()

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
	await classes_at(false)
	if issues.is_empty():await classes_at(true)
	Save.clear_test_slot()
	if desks!=8 or confirmed!=4 or cost!=4 or refusal!=6 or teaching!=4:report("incomplete")
	print("UNOVA COUNTERS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" desks=",desks," confirms=",confirmed," payments=",cost," refusal=",refusal," specials=",teaching," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
