extends "res://tools/test_sinnoh_towns.gd"
## Start on Hearthome's pavement. Enter each park through its own gate,
## try every direction at each junction, collect from both islands and
## take the other lane home. The route table is independent of event data.
var Garden
const MOUTHS:=[Vector2i(52,28),Vector2i(47,11),Vector2i(33,10),Vector2i(15,13),
	Vector2i(26,12),Vector2i(41,19),Vector2i(47,37),Vector2i(17,19),Vector2i(35,18)]
const LEADS:=[[1,2,3],[0,3,2],[0,5,4],[0,4,5],[1,6,3],[1,2,6],[0,3,2],[8,8,8],[7,7,7]]
const ARROW:=[Vector2i.UP,Vector2i.LEFT,Vector2i.RIGHT]
const CIRCUIT:="0L 2L 5L 2U 0U 1L 3L 4L 6L 3U 0R 3R 5U 1U 0L 2R 4U 1R 2R 4R 3R 5R 6U 0R 3R 5R 6R 2U"
const WEST_RING:="7U 8U 7R 8R 7L 8L"
var choices:={}
var restores:=0
var buddies:=0
var checkpoints_seen:={}
var doors_used:={}
var shore:=0
var readings:=0
var collected:=0

func waystone(x:int,y:int,face:String,ready:=false)->void:
	if not seek(x,y):return
	var walk:Dictionary=game._flags()[Garden.WALKER]
	var snapshot:=walk.duplicate(true)
	if not use_at(x,y,face):return
	if game._dialogs.is_empty() or game._dialogs[-1].speaker!="脚印石":
		report("missing paw marker "+str(world.player_pos));return
	var lines:Array=game._dialogs[-1].lines
	var count:=int(walk.steps)
	if lines.size()!=2 or not str(lines[1]).contains(str(walk.name)) or walk!=snapshot:report("altered companion record");return
	if ready:
		if count!=200 or not str(lines[1]).contains("２００步"):report("late reading "+str(count));return
	else:
		if count>=200 or not str(lines[1]).contains(str(200-count)):report("early reading");return
	expect_message()
	readings+=1
	if not ready:return
	var toward:=vec(walk.buddy)-Vector2i(x,y)
	if not DIR.has(toward):report("companion distance");return
	world.facing=DIR[toward]
	game._on_action()
	if walk.steps!=0 or game._dialogs.is_empty() or not str(game._dialogs[-1].lines).contains("交给了你"):report("lost companion pickup");return
	expect_message()
	collected+=1

func press_step(direction:Vector2i)->bool:
	if current!="sinnoh_amity_square":return super.press_step(direction)
	var previous:Vector2i=world.player_pos
	var walk:Dictionary=game._flags().get(Garden.WALKER,{})
	var near:=Vector2i.ZERO if walk.is_empty() else vec(walk.buddy)
	world.running=steps%2==0
	game._move(DIR[direction])
	if walk.is_empty() or not game._flags().has(Garden.WALKER) or not world.walking:
		return world.player_pos!=previous or not world.pending_warp.is_empty()
	if vec(walk.buddy)!=previous:report("partner left the trail");return false
	var sprite=world.get_node("AmityCompanion")
	for k in 4:
		sprite._process(0)
		var start:=Vector2(near*16)+Vector2(8,16)
		var end:=Vector2(previous*16)+Vector2(8,16)
		if k==0 and world.walk_timer==0 and sprite.position!=start:
			report("snapped partner "+str([previous,near,sprite.position,start]));return false
		if sprite.texture==null or not sprite.visible or (sprite.position-Vector2(8,16)).distance_to(world.render_pos*16)<4:
			report("lost partner "+str([previous,near,sprite.position,world.render_pos]));return false
		var phase:float=Vector2(previous).distance_to(world.render_pos)
		if near!=world.player_pos and sprite.position.distance_to(start.lerp(end,phase))>1:
			report("pace changed "+str([near,previous,world.player_pos,world.render_pos,sprite.position]));return false
		frames+=1
		world.tick_walk(world._step_duration*0.25)
	return true

func seek(x:int,y:int,surf:=false)->bool:
	if not issues.is_empty():return false
	if current!="sinnoh_amity_square":return super.seek(x,y,surf)
	var grid:=road()
	grid.fill(255)
	for cell in MOUTHS:
		for off in ARROW:
			var pos:Vector2i=cell+U+off
			var bit:int=pos.y*world.tile_size.x+pos.x
			grid[bit>>3]&=255-(1<<(bit&7))
	return go(Vector2i(x,y),grid)

func pick(x:int,mon:Dictionary)->void:
	if not seek(x,47):return
	game._move("up")
	world.tick_walk(1.)
	if not push(mon.name):return
	var f:Dictionary=game._flags()
	if not f.has(Garden.WALKER) or not world.has_node("AmityCompanion"):
		report("no companion");return
	if f.s_square_walker.species!=mon.species_id or f.s_square_walker.steps!=0:
		report("wrong partner");return
	buddies+=1

func leave_walk(x:int)->void:
	if not seek(x,46):return
	game._move("down")
	world.tick_walk(1.)
	if world.player_pos!=Vector2i(x,47) or game._flags().has(Garden.WALKER) or world.has_node("AmityCompanion"):
		report("should be alone");return
	expect_message()

func check_restore()->void:
	if not issues.is_empty():return
	var pos:Vector2i=world.player_pos
	var before:Dictionary=game._flags().s_square_walker.duplicate(true)
	game._persist()
	Garden.remove_sprite(game)
	game._restore_from_save()
	world.finish_walk()
	game._close_all_dialogs()
	var walk:Dictionary=game._flags().get(Garden.WALKER,{})
	if walk.is_empty() or world.player_pos!=pos or int(walk.steps)!=int(before.steps) or vec(walk.buddy)!=vec(before.buddy) or vec(walk.player)!=pos:
		report("separated on load "+str(pos));return
	var sp=world.get_node_or_null("AmityCompanion")
	if not sp or sp.position!=Vector2(vec(before.buddy)*16)+Vector2(8,16):
		report("missing companion on load");return
	restores+=1

func pass_junction(tag:String)->void:
	var i:=int(tag[0])
	var focus:Vector2i=MOUTHS[i]+U
	var j:="ULR".find(tag[1])
	var end:Vector2i=MOUTHS[LEADS[i][j]]
	if not seek(focus.x,focus.y):return
	game._field_fingers={4:DIR[ARROW[j]],6:"run"}
	game.held_dir=DIR[ARROW[j]]
	game.run_held=true
	var before:int=game._flags().s_square_walker.steps
	game._move(game.held_dir)
	if not world.walking or world.player_pos!=focus+ARROW[j] or not world.pending_warp.has("amity_hut"):
		report("early or missing transfer "+tag);return
	world.tick_walk(1.)
	var walk:Dictionary=game._flags().s_square_walker
	if world.player_pos!=end or vec(walk.player)!=end or vec(walk.buddy)!=end+U or world.facing!="down":
		report("wrong exit "+tag);return
	if walk.steps!=mini(200,before+1) or game.run_held or game.held_dir!="" or game._field_fingers.get(4)!="transition":
		report("stale input "+tag);return
	game._process(0.4)
	game._field_fingers.clear()
	if world.walking or world.player_pos!=end or not world.pending_warp.is_empty():
		report("doubled transfer "+tag);return
	choices[tag]=true
	if not checkpoints_seen.has(end):
		checkpoints_seen[end]=true
		check_restore()
	steps+=1

func pond()->void:
	if not seek(15,40):return
	world.facing="right"
	if world.can_step(R) or world.toggle_surf()!="" or world.surfing:report("entered the garden pond");return
	var wet:Array=world.map_data.physics.garden_pool
	for y in wet.size():
		for x in wet[y].size():
			if not wet[y][x]:continue
			var q:=Vector2i(x,y)
			var f:Dictionary=game._flags().s_square_walker.duplicate(true)
			var land:Vector2i=Garden.return_to_bank(world,q,f)
			if world.is_water(q) or not world.is_blocked(q) or world.is_blocked(land) or world.is_blocked(vec(f.buddy)):
				report("pond obstruction "+str([q,land]));return
			shore+=1
	var old:int=game._flags().s_square_walker.steps
	world.warp_to(Vector2i(17,40))
	world.surfing=true
	game._persist()
	game._restore_from_save()
	world.finish_walk()
	var w:Dictionary=game._flags().get(Garden.WALKER,{})
	if w.is_empty() or world.is_blocked(world.player_pos) or world.surfing or world.player_pos!=vec(w.player) or int(w.steps)!=old:
		report("old pond save");return
	check_restore()

func circuit(east:bool)->void:
	var gate:="hearthome_city_"+("east" if east else "west")+"_gate_to_amity_square"
	var x:=51 if east else 12
	var town:=52 if east else 10
	var party:=load("res://core/party.gd")
	game.save_data.party=party.compact([party.make(393,75,[33])])
	load_start("hearthome",town,11)
	crossing(U,gate,5,12)
	leave(5,2,U,"amity_square",town,51)
	if not seek(x,47):return
	game._move("up")
	world.tick_walk(1.)
	if not push("返回"):return
	if world.player_pos!=Vector2i(x,47) or world.has_node("AmityCompanion"):
		report("cancelled entry");return
	if not east:
		game.save_data.party=party.compact([party.make(150,82,[33])])
		game._move("up")
		world.tick_walk(1.)
		expect_message()
		if world.player_pos!=Vector2i(x,47) or world.has_node("AmityCompanion"):report("wrong species");return
		for pool in Garden.POOLS:
			for num in pool:
				var test:Dictionary=party.make(num,80,[33])
				game.save_data.party=party.compact([test])
				pick(x,test)
				if not seek(x,44):return
				leave_walk(x)
	var has:=[]
	for q in range(11):has.append(party.make(150+q,60,[33]))
	has.append(party.make(387 if east else 393,70,[33]))
	game.save_data.party=party.compact(has)
	pick(x,has[-1])
	if not issues.is_empty():return
	check_person(x,46,"right" if east else "left","EastReceptionist" if east else "WestReceptionist")
	if not issues.is_empty():return
	if east:
		waystone(47,28,"left")
		check_person(47,31,"up","ClefairyGirl")
		check_person(49,30,"left","Clefairy")
		take(42,9,L,"AMULET_COIN")
		notice(42,11,"left")
	else:
		waystone(12,42,"right")
		pond()
		waystone(12,24,"left")
		take(27,37,U,"TM43")
		check_person(15,33,"right","Pikachu")
		check_person(17,34,"up","PikachuMan")
		notice(21,31,"left")
		notice(10,19,"left")
		check_person(39,26,"right","DrifloonMan")
		check_person(41,27,"up","Drifloon")
		notice(36,25,"up")
		take(36,20,R,"TM45")
	for tag in (CIRCUIT if east else WEST_RING).split(" "):
		pass_junction(tag)
		if not issues.is_empty():return
		var pos:Vector2i=world.player_pos
		if doors_used.has(pos):continue
		doors_used[pos]=true
		if pos==MOUTHS[3]:
			notice(21,14,"up")
			if not use_at(19,13,"right"):return
			if not push("收下"):return
			game._close_all_dialogs()
			if game._flags().get("s_square_gift_day","")!=Time.get_date_string_from_system():
				report("no gift");return
			check_person(19,13,"right","GiftMan")
		if pos==MOUTHS[6]:take(46,42,L,"SPOOKY_PLATE")
		if pos==MOUTHS[2]:
			check_person(36,11,"down","HappinyWoman")
			check_person(37,11,"down","Happiny")
			notice(38,11,"right")
	if east:
		waystone(47,28,"left")
		# The short return from the last hut is still four steps shy.
		for target in [Vector2i(47,29),Vector2i(48,29),Vector2i(48,28)]:
			if not seek(target.x,target.y):return
		waystone(47,28,"left",true)
	else:waystone(12,42,"right",true)
	leave_walk(x)
	leave(town+1,51,D,gate,5,2)
	leave(5,12,D,"hearthome",town,11)

func run()->void:
	db=root.get_node("Data")
	Garden=load("res://core/sinnoh_amity.gd")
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
	game.save_data.js_repel=1000
	game._flags().merge({"s_started":true,"s_coronet_cyrus":true,"s_keira":true,"s_badge_2":true,
		"s_forest_exit":true,"s_bike":true,"s_national_dex":true,"s_running":true},true)
	circuit(false)
	if issues.is_empty():circuit(true)
	if issues.is_empty() and (shore!=222 or choices.size()!=27 or buddies!=22 or finds!=4 or restores<10 or readings!=6 or collected!=2):report("incomplete park tour")
	print("SINNOH GARDEN ","PASS" if issues.is_empty() else "FAIL"," partners=",buddies," pond=",shore,
		" meters=",readings," pickups=",collected," pads=",choices.size()," restores=",restores," crossings=",transitions," signs=",posted," people=",spoken,
		" finds=",finds," steps=",steps," frames=",frames," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(0 if issues.is_empty() else 1)
