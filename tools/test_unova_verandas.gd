extends "res://tools/test_unova_facings.gd"
## Both sides of every new doorway. Walk from the street to the bench
## and heal on each of its usable sections, with passing trainers active.
const NEIGHBOURS={
	"nuvema":[[9,4,"juniper_lab"],[14,12,"bw_home_1f"],[8,21,"bw_bianca_home"],[19,21,394]],
	"accumula":[[9,6,403],[17,6,401],[26,8,405],[3,20,399],[28,17,398]],
	"striaton":[[38,10,"striaton_school"],[45,11,8],[53,18,9,L],[53,23,11,L],[38,22,13,L]],
	"nacrene":[[36,5,"museum"],[29,21,20]],
	"castelia":[[63,63,41,R]]}
const NEWER={
	"aspertia":[[20,6,438],[16,35,435]],
	"floccesy":[[11,21,440],[21,53,441],[26,53,442],[9,53,443]],
	"virbank":[[1,10,447,R,R],[18,8,454],[32,8,449],[9,28,450],[33,28,451],[36,27,455],[50,28,452]]}
var bridge_passes:=0
var fountain_frames:=0
var promenades:=0
var seats:=0
var old_spot:=0
var relocations:=0

func heal_all(town:String,origin:Vector2i,expected:int)->void:
	if not issues.is_empty():return
	load_walk(town,origin)
	if world.is_blocked(origin) or not world.warp_at(origin).is_empty():
		report("bench origin "+str(origin));return
	var start:=seats
	for o in world.objects.duplicate():
		if not o.get("bridge_seat",false):continue
		var at:=vec(o.at)
		if not world.is_blocked(at):
			report("walked through seat "+str(at));return
		var pos:=at+(U if town in ["nuvema","lacunosa"] else D)
		if world.is_blocked(pos) or world.is_water(pos) or not world.warp_at(pos).is_empty():
			report("no front approach "+str([pos,world._npc_at(pos),world.warp_at(pos),world.blocked_by_terrain(pos)]));return
		if not seek(pos.x,pos.y):return
		world.facing=DIR[at-pos]
		game.save_data.party[0].hp=1
		game._on_action()
		var title:=str(o.get("seat_prompt","在观景台的长椅上坐一会儿吗？"))
		press("继续赶路",title)
		if not issues.is_empty():return
		game._close_all_dialogs()
		if game.save_data.party[0].hp!=1:report("cancelled seat");return
		game._on_action()
		press("和伙伴休息",title)
		if not issues.is_empty():return
		game._close_all_dialogs()
		if game.save_data.party[0].hp<=1 or world.player_pos!=pos:
			report("seat "+str(at));return
		seats+=1
	if seats!=start+expected:report("seat count "+str(seats-start));return
	resume()

func cross_deck(from:Vector2i,gap:Vector2i,n:int)->void:
	if not seek(from.x,from.y):return
	for step in [gap,-gap]:
		for j in n:
			var stand:Vector2i=world.player_pos
			world.running=step==gap
			if not world.step(step):report("deck at "+str(stand));return
			world.tick_walk(1.)
			if world.surfing or world.player_pos!=stand+step:
				report("bridge water at "+str(stand));return
		bridge_passes+=1

func spring_garden()->void:
	if not issues.is_empty():return
	load_walk("striaton",Vector2i(30,14))
	for y in range(13,17):cross_deck(Vector2i(28,y),L,6)
	for y in [15,16]:cross_deck(Vector2i(10,y),L,4)
	for x in [18,19]:cross_deck(Vector2i(x,18),D,4)
	if not seek(9,22):return
	for move in world.map_data.street_refuges:
		var pos:=Vector2i(move[0],move[1])
		var near:=Vector2i(move[2],move[3])
		if not seek(near.x,near.y):return
		world.facing=DIR[pos-near]
		world.step_interact()
		if world.nearby_refuge(pos,false)!=near or not world.last_event.begins_with("talk:"):
			report("park visitor "+str(pos));return
		old_spot+=1
	if not seek(11,12):return
	for direction in [R,D,L,U]:
		for j in 6:
			if not world.step(direction):
				report("lap broken "+str(world.player_pos));return
			world.tick_walk(1.)
			promenades+=1
	for x in range(12,17):
		for y in range(13,18):
			if not world.blocked_by_terrain(Vector2i(x,y)):report("open fountain");return
	if not seek(14,18):return
	var field=world._tile_nodes[0]
	field._process(0.)
	var phases:={}
	for sprite in field.animated:
		if sprite.position!=Vector2(192,206) or sprite.texture.get_size()!=Vector2(80,82):continue
		for j in 8:
			phases[sprite.texture.resource_path]=true
			field._process(.125)
	if phases.size()!=8:report("frozen jet");return
	fountain_frames+=phases.size()
	resume()

func inspect_era(late:bool)->void:
	walking_party(late)
	game._flags().merge({"u1_cheren_home":true,"u1_dex":true,"u1_school":true,"u2_maps":late},true)
	inline_walk("3",Vector2i(56,9),R,7)
	inline_walk("3",Vector2i(63,9),L,7)
	var local:={"striaton":[[52,10,7 if late else "bw_gym_striaton"]],
		"white_forest":[[52 if late else 50,9,375]]}
	for group in [NEIGHBOURS,local,NEWER if late else {}]:
		for town in group:
			for row in group[town]:
				if not issues.is_empty():return
				var target:String=zone(row[2]) if row[2] is int else row[2]
				door_visit(town,Vector2i(row[0],row[1]),target,row[3] if row.size()>3 else D,row[4] if row.size()>4 else D)
	spring_garden()
	if not issues.is_empty():return
	heal_all("undella",Vector2i(31,21),10)
	heal_all("lacunosa",Vector2i(18,26),4)
	heal_all("nuvema",Vector2i(19,22),3)
	heal_all("accumula",Vector2i(28,18),3)
	heal_all("nacrene",Vector2i(36,6),10)
	heal_all("14",Vector2i(54,46),3)
	heal_all("striaton",Vector2i(45,12),6)
	for key in [31,34]:heal_all(zone(key),Vector2i(16,48),9)
	if not issues.is_empty():return
	if world.nearby_refuge(Vector2i(22,31),false)!=Vector2i(21,31):
		report("guide at bench");return
	old_spot+=1
	if late:
		heal_all("aspertia",Vector2i(16,36),12)
		load_walk("mistralton",Vector2i(49,49))
		if world.nearby_refuge(Vector2i(51,49),false)!=Vector2i(50,49):
			report("former schoolyard");return
		old_spot+=1

func old_locations(late:bool)->void:
	for mid in ["striaton","14",zone(31),zone(34),zone(405),"mistralton"]+([] if late else ["undella"]):
		current="unova_"+mid
		for row in db.load_map("unova",current).street_refuges:
			var prev:=vec(row)
			var at:=Vector2i(row[2],row[3])
			var frame:Dictionary=game.save_data.duplicate(true)
			frame.map=current
			frame.region="unova"
			frame.pos=[prev.x,prev.y]
			frame.surfing=false
			frame.street_plan_revision=1
			if not Save.save(frame):report("old save");return
			game._restore_from_save()
			game._close_all_dialogs()
			if world.map_data.id!=current or world.player_pos!=at or world.is_blocked(at):
				report("reappeared "+str([current,prev,world.player_pos,at]));return
			relocations+=1
			resume()

func run()->void:
	Save.use_test_slot()
	await start_walk()
	for late in [false,true]:
		if not issues.is_empty():break
		inspect_era(late)
		if issues.is_empty():old_locations(late)
		for i in 4:await process_frame
	Save.clear_test_slot()
	if frontage_count!=51 or exits_used!=147 or seats!=126 or side_lane_steps!=28 or old_spot!=6 or relocations!=90 or restores!=162 \
			or promenades!=48 or bridge_passes!=32 or fountain_frames!=16:
		report("incomplete frontage survey")
	print("UNOVA VERANDAS ","PASS" if issues.is_empty() else "FAIL"," doors=",frontage_count,
		" exits=",exits_used," transfers=",transitions," saves=",restores," lane_steps=",side_lane_steps,
		" seats=",seats," recoveries=",relocations," bridge_passes=",bridge_passes," lap=",promenades," jet_frames=",fountain_frames)
	quit(0 if issues.is_empty() else 1)
