extends "res://tools/test_unova_skyway.gd"
## Field and cutscene checks before/after the battle. The full journey
## test plays the double battle, trains here and returns for the Gym.
var School
const FIELD:="castelia_sewers"
var low_walk:=0
var high_swim:=0
var retreats:=0
var samples:=0
var callers:=0

func seek(x:int,y:int,_surf:=false)->bool:
	if not issues.is_empty():return false
	return go(Vector2i(x,y),road(),false)

func confrontation()->void:
	person(51,8,"u2_sewers")
	for x in [50,52]:person(x,6,"u2_iris_port_"+str(x)+"_6")
	seek(51,1)
	postpone(U)
	if not seek(51,9):return
	world.facing="up"
	var ev:Dictionary=School.event(game,"talk",{"local_id":"u2_sewers"})
	if ev.get("id","")!="u2_sewers":report("not activated");return
	game.cur_story=ev
	for a in ev.steps:
		if not a.get("sewer_clear",false):continue
		School.prompt(game,a)
		for x in [50,52]:
			var expected:String="亚堤" if x==50 else "阿克罗玛"
			var row:Dictionary=world._npc_at(Vector2i(x,6))
			if a.who==expected:
				if row.get("name","")!=expected:report("late "+expected+" "+str(row));return
			elif not row.is_empty():report("early "+str(row));return
		callers+=1
	if game._flags().has("sewer_speaker") or game._flags().has("sewer_clear"):
		report("temporary state persisted");return
	game.cur_story={}
	# A cancelled interaction re-stages the opposition.
	world.refresh_story_actors(game._flags())
	person(52,6,"u2_iris_port_52_6")
	progress("u2_sewers")
	resume()
	for pt in [Vector2i(51,8),Vector2i(50,6),Vector2i(52,6)]:
		if not world._npc_at(pt).is_empty():report("crowd left at "+str(pt));return
	pass_at(51,1,U,503,51,60)
	leave(D,FIELD,51,1)

func pump(id:int,x:int)->void:
	pass_at(x,32,U,id,4,10)
	read_at(5,4,"up")
	game.save_data.party[0].hp=1
	if not seek(2,8):return
	world.facing="down"
	game._on_action()
	press("和伙伴休息","在泵房")
	game._close_all_dialogs()
	if game.save_data.party[0].hp<=1:report("no rest");return
	samples+=1
	resume()
	pass_at(5,10,D,FIELD,x,32)

func lab(id:int,x:int,y:int)->void:
	if not issues.is_empty():return
	pass_at(x,y,U,id,11,14)
	read_at(12,9,"up")
	read_at(11,6,"down")
	read_at(17,10,"up")
	read_at(8,11,"up")
	samples+=1
	resume()
	pass_at(13,14,D,FIELD,x,y)

func circuit()->void:
	load_walk(zone(40),Vector2i(19,17))
	postpone(L)
	progress("u2_iris_port")
	leave(L,FIELD,88,20)
	read_at(86,19,"up")
	read_at(62,10,"up")
	confrontation()
	take_loot(33,4)
	take_loot(47,11)
	read_at(57,19,"up")
	pass_at(46,19,L,500,9,14)
	read_at(3,5,"up")
	take_loot(9,7)
	resume()
	pass_at(9,14,R,FIELD,46,19)
	read_at(46,32,"up")
	pump(497,49)
	take_loot(44,45)
	take_loot(50,44)
	take_loot(49,58)
	take_loot(52,69)
	read_at(38,62,"up")
	take_loot(44,73)
	take_loot(34,71)
	take_loot(28,73)
	take_loot(19,84)
	resume()
	take_loot(12,58)
	take_loot(10,45)
	take_loot(36,32)
	lab(499,30,32)
	read_at(13,32,"up")
	pump(496,11)
	read_at(27,19,"up")
	pass_at(25,2,U,501,16,27)
	read_at(13,14,"up")
	take_loot(8,25)
	take_loot(13,6)
	read_at(15,6,"up")
	read_at(19,6,"up")
	resume()
	pass_at(16,27,D,FIELD,25,2)
	lab(498,18,19)
	take_loot(1,48)
	hop(2,57,R)
	seek(61,11)
	pass_at(88,20,R,40,19,17)


func calendar()->void:
	current="unova_"+FIELD
	var m:Dictionary=db.load_map("unova",current)
	for month in range(1,13):
		var season:=Seasons.apply(m,month)
		var up:=month in [1,2,5,6,9,10]
		world.load_map(season)
		world.refresh_story_actors(game._flags())
		if up==(world.map_data.hoenn_art.street_layer[0]==m.unova_runoff.drained):
			report("wrong artwork");return
		for i in m.unova_runoff.cells.size():
			var r:Array=m.unova_runoff.cells[i]
			var foot:=vec(m.unova_runoff.landings[i])
			var way:=R if i==0 else D
			world.warp_to(foot)
			world.finish_walk()
			world.surfing=false
			for n in range(int(r[2]-r[0]+1 if i==0 else r[3]-r[1]+1)):
				var point:Vector2i=world.player_pos+way
				if world.is_water(point)!=up:report("water "+str(point));return
				if up and n==0:
					if world.step(way):report("walked on water");return
					world.facing=DIR[way]
					world.toggle_surf()
				elif not world.step(way):report("no passage "+str(point));return
				world.tick_walk(1.)
				if world.player_pos!=point or world.surfing!=up:report("wrong mode");return
				steps+=1
				if up:high_swim+=1
				else:low_walk+=1
				if Seasons.dry_footing(season,point,false)!=(foot if up else point) or Seasons.dry_footing(season,point,true)!=point:
					report("bad change "+str(point));return
				retreats+=1
			if not world.step(way):report("shore "+str(world.player_pos+way));return
			world.tick_walk(1.)
			if world.surfing:report("still afloat");return
			steps+=1
	if m.has("runoff_season"):report("cached state")

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	School=load("res://core/unova_campaign.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,65,[33,57,70,15])]
	world=game.world
	era="b2"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u2_started":true,
		"u2_badge_1":true,"u2_badge_2":true,"u2_plasma_park":true,"u2_ferry":true},true)
	circuit()
	if issues.is_empty():
		game._flags().merge({"u2_surf":true,"u2_hm_3":true,"u2_badge_6":true},true)
		calendar()
	Save.clear_test_slot()
	if denied!=2 or samples!=4 or gathered!=17 or callers!=3 or high_swim!=low_walk or retreats==0:report("incomplete")
	print("UNOVA SLUICE ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" rooms=",samples," drops=",drops," signs=",signs," guests=",callers," dry=",low_walk,
		" swim=",high_swim," changes=",retreats," supplies=",gathered," saves=",restores)
	quit(0 if issues.is_empty() else 1)
