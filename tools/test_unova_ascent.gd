extends "res://tools/test_unova_passport.gd"
## One climb with live field input. East and west paths, all six
## elevations, all stairwells and the two sides of each rock shortcut.
var glides:=0
var drops:=0
var rock_moves:=0
var mouths:={}
var rooms:={}
var frames:=0
const VICTORY:="victory"
const U:=Vector2i.UP
const D:=Vector2i.DOWN
const L:=Vector2i.LEFT
const R:=Vector2i.RIGHT

func pass_at(x:int,y:int,d:Vector2i,target,tx:int,ty:int)->void:
	if not seek(x,y):return
	var dest:String=zone(target) if typeof(target)==TYPE_INT else target
	if current=="unova_victory":mouths[world.player_pos+d]=true
	leave(d,dest,tx,ty)
	if typeof(target)==TYPE_INT and target>=215 and target<=229:rooms[target]=true

func stone_bridge(x:int,y:int,d:Vector2i)->void:
	if not seek(x,y):return
	var cell:=Vector2i(x,y)+d
	if world.object_at(cell).get("kind")!="boulder" or world.can_step(d):
		report("no boulder at "+str(cell));return
	act(DIR[d])
	if not world.step(d):report("rock failed");return
	world.tick_walk(1.)
	if not world.hole_filled(cell+d):report("open socket");return
	rock_moves+=1
	steps+=1
	resume()

func slide(x:int,y:int,foot:int)->void:
	if not seek(x,y):return
	world.running=true
	if not world.step(D) or world.jumping or not world.scree_slide:
		report("not sliding "+str(Vector2i(x,y)));return
	if world.step(L):report("steered during slide");return
	var now:=float(y)
	var dx:=0.
	var count:=0
	while world.walking and count<60:
		world.tick_walk(.025)
		var p:Vector2=world.render_pos
		if p.x!=x or p.y<now or p.y>foot or world.jump_lift!=0. or world.frame_col!=0:
			report("jump or drift "+str(p));return
		var inc:=p.y-now
		if world.walking and inc+.0626<dx:report("unexpected braking");return
		dx=inc
		now=p.y
		frames+=1
		count+=1
	if count<14 or current!=world.map_data.id or world.walking or world.walk_carry>0.0 or world.scree_slide or world.player_pos!=Vector2i(x,foot):
		report("bad landing "+str(world.player_pos));return
	if world.step(U):report("climbed scree");return
	glides+=1
	resume()

func hop(x:int,y:int,d:Vector2i)->void:
	if not seek(x,y):return
	if not world.step(d) or not world.jumping or world.scree_slide:report("lost ordinary lip");return
	world.tick_walk(1.)
	if world.player_pos!=Vector2i(x,y)+d*2:report("short jump");return
	drops+=1

func approach()->void:
	load_walk(zone(364),Vector2i(15,4))
	leave(U,VICTORY,48,65)
	await preload("walk_photo.gd").save(self,"arrival")
	read_at(51,63,"up")
	pass_at(48,62,U,215,12,39)
	leave(D,VICTORY,48,62)
	pass_at(48,62,U,215,12,39)
	seek(14,25)
	seek(9,20,true)
	resume()
	take_loot(4,5)
	seek(15,24,true)
	pass_at(15,24,R,216,13,10)
	# A pit blocks this shortcut on first arrival.
	if not seek(14,9):return
	if world.step(U):report("walked over lower pit");return
	pass_at(5,17,D,VICTORY,48,52)
	pass_at(59,51,U,219,5,15)
	take_loot(3,9)
	pass_at(10,14,R,220,4,16)
	seek(8,14,true)
	seek(15,14,true)
	seek(10,11)
	take_loot(11,4)
	seek(9,10,true)
	pass_at(5,24,D,VICTORY,73,57)
	seek(48,63)
	pass_at(73,57,U,220,5,24)
	pass_at(4,16,L,219,10,14)
	pass_at(8,4,L,221,6,4)
	pass_at(8,9,D,VICTORY,57,41)
	pass_at(57,41,U,221,8,9)
	pass_at(6,4,R,219,8,4)
	pass_at(5,15,D,VICTORY,59,51)
	pass_at(59,51,U,219,5,15)
	pass_at(8,4,L,221,6,4)
	pass_at(8,9,D,VICTORY,57,41)
	read_at(55,42,"up")
	read_at(52,44,"down")
	pass_at(48,42,U,217,6,15)
	pass_at(12,9,R,216,14,4)
	stone_bridge(17,8,L)
	pass_at(13,10,L,215,15,24)
	pass_at(15,24,R,216,13,10)
	pass_at(14,4,L,217,12,9)
	pass_at(5,4,R,218,6,4)
	pass_at(9,11,D,VICTORY,56,36)

func ridge_walk()->void:
	pass_at(56,36,U,218,9,11)
	pass_at(6,4,L,217,5,4)
	pass_at(6,15,D,VICTORY,48,42)
	pass_at(32,38,U,222,18,20)
	seek(25,17)
	seek(17,10)
	pass_at(10,3,R,223,6,4)
	pass_at(6,4,L,222,10,3)
	pass_at(18,20,D,VICTORY,32,38)
	pass_at(32,38,U,222,18,20)
	pass_at(10,3,R,223,6,4)
	hop(6,8,D)
	pass_at(10,13,R,224,9,18)
	stone_bridge(11,9,D)
	pass_at(12,6,R,225,6,12)
	pass_at(6,12,L,224,12,6)
	pass_at(12,6,R,225,6,12)
	pass_at(8,4,L,226,17,16)
	pass_at(13,21,D,VICTORY,44,16)
	await preload("walk_photo.gd").save(self,"ridge")
	take_loot(45,18)
	slide(36,17,23)
	take_loot(41,27)
	read_at(45,28,"up")
	pass_at(48,27,U,225,4,17)
	pass_at(8,4,L,226,17,16)
	pass_at(23,21,D,VICTORY,53,17)
	slide(54,20,26)
	slide(45,30,37)
	pass_at(48,37,U,224,15,19)
	hop(14,18,L)
	pass_at(9,18,L,223,10,13)
	pass_at(14,20,D,VICTORY,39,41)
	pass_at(39,41,U,223,14,20)
	leave(D,VICTORY,39,41)
	take_loot(28,42)
	pass_at(68,26,U,227,11,40)
	pass_at(13,12,L,228,12,4)
	pass_at(12,4,R,227,13,12)
	pass_at(11,40,D,VICTORY,68,26)
	await preload("walk_photo.gd").save(self,"east")
	pass_at(68,26,U,227,11,40)
	pass_at(13,12,L,228,12,4)
	pass_at(6,4,L,226,20,5)
	stone_bridge(15,11,D)
	pass_at(5,12,U,229,5,8)
	resume()
	pass_at(5,8,D,226,5,12)
	pass_at(20,5,R,228,6,4)
	pass_at(9,9,D,VICTORY,53,6)
	pass_at(47,6,U,"league",28,57)
	leave(D,VICTORY,47,7)
	await preload("walk_photo.gd").save(self,"outlook")

func return_trip()->void:
	if not issues.is_empty():return
	read_at(42,7,"down")
	pass_at(53,6,U,228,9,9)
	leave(D,VICTORY,53,6)
	slide(49,9,17)
	for x in [44,45,52,53]:
		var west:bool=x<52
		pass_at(x,16 if west else 17,U,226,13 if west else 23,21)
		leave(D,VICTORY,44 if west else 53,16 if west else 17)
	pass_at(44,16,U,226,13,21)
	pass_at(17,16,R,225,8,4)
	pass_at(4,17,D,VICTORY,48,27)
	slide(45,30,37)
	slide(19,47,52)
	take_loot(8,49)
	pass_at(48,62,U,215,12,39)
	pass_at(15,24,R,216,13,10)
	pass_at(14,4,L,217,12,9)
	pass_at(6,15,D,VICTORY,48,42)
	slide(50,45,52)
	pass_at(48,52,U,216,5,17)
	leave(D,VICTORY,48,52)
	take_loot(81,43)
	slide(64,53,60)
	pass_at(48,65,D,364,15,4)

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57,70])]
	world=game.world
	era="bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_surf":true,"u1_hm_3":true,"u1_hm_4":true,
		"u1_master_ball":true,"u1_last_rival":true},true)
	for i in range(1,9):game._flags()["u1_badge_"+str(i)]=true
	await approach()
	await ridge_walk()
	return_trip()
	Save.clear_test_slot()
	if mouths.size()!=19 or rooms.size()!=15 or glides!=8 or rock_moves!=3 or drops!=2:report("incomplete climb")
	print("UNOVA ASCENT ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," transfers=",transitions,
		" caves=",rooms.size()," openings=",mouths.size()," glides=",glides," frames=",frames," jumps=",drops,
		" stones=",rock_moves," readings=",signs," supplies=",gathered," saves=",restores)
	quit(0 if issues.is_empty() else 1)
