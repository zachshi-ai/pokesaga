extends "res://tools/test_unova_stations.gd"
## Every matching pair, both ladders and both mess doors. Enter the
## breaker islands only by walking from deck to cabin to transmission pad.
const LINKS={
	559:[[2,3,U,553,5,7,L,0],[10,7,D,576,29,3,U]],
	560:[[2,3,U,575,2,7,D],[10,7,D,578,29,3,U],[2,7,D,577,29,3,U],[10,3,U,577,21,7,D]],
	575:[[2,3,U,553,5,12,L,1],[10,3,U,578,21,7,D]],
	576:[[21,7,D,577,29,7,D]],
	577:[[21,3,U,553,17,7,R,2]],
	578:[[29,7,D,553,17,12,R,3]]}
var pair_count:=0
var panel_count:=0
var cabin_count:=0
var sealed_count:=0
var state_bits:=0
var out_of_view:=[]
var framed:=0

func verify_landing(label:String)->void:
	if not issues.is_empty():return
	await process_frame
	await process_frame
	game.toast.hide()
	await photo(label)
	var foot:Vector2=world.get_canvas_transform()*(Vector2(world.player_pos)*16.+Vector2(8,8))
	if not Rect2(16,44,448,252).has_point(foot):
		out_of_view.append([label,world.player_pos,foot])
	if label.begins_with("hall"):
		if absf(foot.y-160.)>23.:out_of_view.append([label,foot,"over controls"])
		var label_ok:String="南舱通道" if world.player_pos.y>30 else "北舱通道"
		if not world.display_name().ends_with(label_ok):report("wrong gangway caption")
	framed+=1

func lit()->void:
	if not issues.is_empty():return
	await process_frame
	await process_frame
	var art=world.find_child("UnovaMarks",true,false)
	if not art or art.phase!=state_bits:report("wrong indicators "+str(state_bits));return
	if bool(game._flags().get("u2_ship_switches",false))!=(state_bits==31):report("wrong lock state")

func lock(x:int,y:int,d:Vector2i)->void:
	if not seek(x,y):return
	if not world.step(d):report("no threshold");return
	world.tick_walk(1.)
	if world.map_data.id!=current or game._dialogs.is_empty():report("gate was open "+str(world.player_pos));return
	game._close_all_dialogs()
	sealed_count+=1

func transmission(room:int,row:Array)->void:
	pass_at(row[0],row[1],row[2],row[3],row[4],row[5])
	if not issues.is_empty():return
	if row.size()>7:
		await lit()
		var i:int=row[7]
		if not seek(6 if i<2 else 16,row[5]):return
		game._after_step()
		game._close_all_dialogs()
		if not game._flags().get("u2_panel_%d"%(i+1),false):report("switch inactive");return
		if i==3 and not game._flags().get("u2_ship_switches",false):
			game._after_step()
			game._close_all_dialogs()
		state_bits|=1<<i
		if i==3:state_bits|=16
		resume()
		await lit()
		panel_count+=1
		if i==1:await photo("trip")
	pass_at(row[4],row[5],row[6],room,row[0],row[1])
	pair_count+=1

func cabin(room:int,port:bool,y:int,entry:int=5)->void:
	var x:=11 if port else 20
	pass_at(12 if port else 20,y,L if port else R,room,x,entry)
	if not issues.is_empty():return
	await verify_landing("inside-%d-%d"%[room,entry])
	if room==576 or room==581:
		if not seek(25,2):return
		if load("res://core/unova_campaign.gd").bed(game,Vector2i(24,2)):report("worktop is not a bunk");return
		if not seek(22,3):return
		game.save_data.party[0].hp=1
		game.toast.hide()
		if room==576:await photo("bunks")
		world.facing="right"
		game._on_action()
		press("休息","船舱的床铺")
		game._close_all_dialogs()
		if game.save_data.party[0].hp<=1:report("bed inactive");return
		healed+=1
	if room==576:take_loot(29,8)
	if room==583 and entry==6:
		take_loot(10,11)
		read_at(2,6,"up")
		seek(11,16)
	if room==559:read_at(4,4,"up")
	for row in LINKS.get(room,[]):await transmission(room,row)
	resume()
	pass_at(x,entry,R if port else L,558,12 if port else 20,y)
	await verify_landing("hall-%d-%d"%[room,entry])
	cabin_count+=1

func forward_deck()->void:
	pass_at(17,17,D,558,16,23)
	read_at(16,17,"up")
	await photo("hall")
	await cabin(559,true,15)
	await cabin(560,true,21)
	await cabin(575,true,27)
	await cabin(576,false,15)
	await cabin(577,false,21)
	pass_at(16,23,U,"frigate_seaside",17,17)
	pass_at(18,15,U,553,11,15)
	lock(11,3,U)
	await lit()
	game.toast.hide()
	await photo("last")
	pass_at(11,15,D,"frigate_seaside",18,15)
	pass_at(17,17,D,558,16,23)
	await cabin(578,false,27)
	pass_at(16,23,U,"frigate_seaside",17,17)
	pass_at(18,15,U,553,11,15)
	if not seek(11,3):return
	await lit()
	game.toast.hide()
	await photo("open")
	leave(U,zone(556),12,19)
	person(12,16,"u2_ship_ice")
	person(10,17,"u2_ship_ice_guest1")
	if not seek(12,17):return
	await photo("ice")
	resume()
	pass_at(12,19,D,553,11,3)
	pass_at(11,15,D,"frigate_seaside",18,15)

func frigate(late:bool)->void:
	era="b2"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u2_started":true,"u2_starter":501,
		"u2_badge_5":true,"u2_shadow":true,"u2_pwt":true,"u2_frigate_port":true,"u2_mchn":true,"u2_crustle":true,
		"u2_board_ship":true,"u2_ship_ice":late,"u2_chasm":late},true)
	if not late:
		load_walk("21",Vector2i(31,49))
		leave(R,"frigate_seaside",9,29)
		pass_at(18,15,U,553,11,15)
		read_at(13,15,"up")
		lock(11,3,U)
		await lit()
		pass_at(11,15,D,"frigate_seaside",18,15)
		await forward_deck()
		pass_at(17,44,U,558,16,44)
		read_at(16,39,"up")
		await cabin(579,true,39)
		await cabin(580,false,39)
		await cabin(581,false,45)
		await cabin(582,false,51)
		await cabin(583,true,45,6)
		await cabin(583,true,51,16)
		pass_at(16,44,D,"frigate_seaside",17,44)
		pass_at(18,48,D,554,11,1)
		lock(11,4,D)
		pass_at(11,1,U,"frigate_seaside",18,48)
		pass_at(9,29,L,"21",31,49)
		return
	load_walk(zone(233),Vector2i(41,49))
	leave(R,"frigate_giant",23,29)
	pass_at(32,48,D,554,11,1)
	pass_at(11,4,D,561,15,22)
	await photo("lift")
	read_at(13,57,"down")
	read_at(19,57,"down")
	seek(15,47)
	await photo("engine")
	lock(25,10,R)
	lock(5,10,L)
	for key in ["u2_card","u2_password","u2_zinzolin_last"]:progress(key)
	pass_at(25,10,R,"colress_lab",7,13)
	person(7,4,"u2_lab")
	seek(7,5)
	await photo("lab")
	progress("u2_lab")
	pass_at(7,13,D,561,25,10)
	pass_at(5,10,L,557,9,9)
	person(11,6,"u2_purrloin")
	person(10,8,"u2_purrloin_guest1")
	person(10,6,"u2_purrloin_guest2")
	seek(11,7)
	await photo("bridge")
	resume()
	progress("u2_purrloin")
	pass_at(9,9,L,561,5,10)
	pass_at(15,22,U,554,11,4)
	pass_at(11,1,U,"frigate_giant",32,48)
	pass_at(23,29,L,233,41,49)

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
	await frigate(false)
	if issues.is_empty():await frigate(true)
	Save.clear_test_slot()
	if framed!=24 or out_of_view:report("unsafe camera "+str(out_of_view))
	if cabin_count!=12 or pair_count!=11 or panel_count!=4 or sealed_count!=5 or gathered!=2 or healed!=2:report("incomplete")
	print("UNOVA FRIGATE ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" landings=",framed," cabins=",cabin_count," pairs=",pair_count," switches=",panel_count," locks=",sealed_count," loot=",gathered," beds=",healed," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
