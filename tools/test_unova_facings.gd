extends "res://tools/test_unova_stations.gd"
## Enter each restaged frontage through the controller. Return on each
## available floor tile, and make sure the outside camera is restored.
const BOTH={
	"6":[[20,9,336]],"4":[[10,56,328]],"nacrene":[[16,8,26]],"castelia":[[42,68,44]],
	"opelucid":[[21,16,"gym_opelucid"]],"driftveil":[[52,16,98]],
	"icirrus":[[24,35,115],[23,7,117],[50,57,118]],
	"mistralton":[[14,12,"gym_mistralton"],[28,39,111],[40,39,110],[54,51,112],[44,48,109]],
	"nimbasa":[[9,17,84],[27,17,79],[49,17,77],[38,42,66],[22,51,65]],
}
const EARLY={"4":[[38,97,327]],
	"driftveil":[[13,27,106],[27,28,99],[27,36,100],[34,36,101],[27,45,102],[35,45,103]]}
const LATE={"aspertia":[[11,46,429],[15,57,"home"]],"undella":[[48,7,372]],"lentimas":[[26,16,460]],
	"driftveil":[[28,28,99],[41,29,103],[11,53,102]]}
var frontage_count:=0
var exits_used:=0
var side_lane_steps:=0

func round_trip(town:String,row:Array)->void:
	if not issues.is_empty():return
	var at:=Vector2i(row[0],row[1])
	var destination:String=zone(int(row[2])) if row[2] is int else era+"_"+str(row[2])
	door_visit(town,at,destination,L if town=="castelia" else D)

func door_visit(town:String,at:Vector2i,destination:String,outside:=D,inside_step:=D,walk_from_street:=false)->void:
	if not issues.is_empty():return
	var approach:=at+outside
	if walk_from_street:
		if world.map_data.id!="unova_"+town:report("start on wrong street");return
		if not seek(approach.x,approach.y):return
	else:
		load_walk(town,approach)
	var zoom:Vector2=world.cam.zoom
	var door:Dictionary=world.warp_at(at)
	if door.is_empty() or door.to.map!="unova_"+destination or world.is_blocked(approach):
		report("bad entrance "+town+" "+str(at)+" -> "+destination);return
	var inside:=vec(door.to.at)
	var exits:Array=[]
	for e in db.load_map("unova","unova_"+destination).warps:
		if e.to.map==current and vec(e.to.at)==approach:
			exits.append(vec(e.at))
	if exits.is_empty():report("no exit for "+destination);return
	for i in exits.size():
		world.running=i%2==0
		leave(at-approach,destination,inside.x,inside.y)
		if not issues.is_empty():return
		if i==0:
			resume()
			frontage_count+=1
		var next:Vector2i=exits[i]-inside_step
		if not seek(next.x,next.y):return
		leave(inside_step,town,approach.x,approach.y)
		if not issues.is_empty():return
		if not world.cam.zoom.is_equal_approx(zoom):report("street framing lost at "+town);return
		exits_used+=1

func inline_walk(town:String,at:Vector2i,dir:Vector2i,n:int)->void:
	load_walk(town,at)
	for i in n:
		world.running=i%4!=0
		if not world.step(dir):
			report("stopped at "+str(world.player_pos));return
		world.tick_walk(1.)
		side_lane_steps+=1
		if world.player_pos!=at+(i+1)*dir or world.map_data.id!=current:
			report("lane departure "+str(world.player_pos));return

func walking_party(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	var completed:=game._flags() as Dictionary
	completed.merge({"u1_started":true,"u1_father":true,"u1_ferris":true,"u1_ghetsis":true,
		"u1_dream_mist":true,"u1_skull_back":true,"u1_bridge":true,"u1_tower":true,
		"u1_surf":true,"u1_light_stone":true,"u1_dragons":true,"u2_ferry":late,
		"u2_charles":late,"u2_frigate_port":late,"u2_professor":late,"u2_flight":late,"u2_zinzolin":late,
		"u2_started":late,"u2_colress_4":late,"u2_subway":late,"u2_champion":late},true)
	for i in range(1,9):
		completed["u1_badge_"+str(i)]=true
		completed["u2_badge_"+str(i)]=late

func inspect_era(late:bool)->void:
	walking_party(late)
	inline_walk("nimbasa",Vector2i(3,19),R,56)
	inline_walk("nimbasa",Vector2i(59,18),L,56)
	inline_walk("mistralton",Vector2i(49,42),D,9)
	inline_walk("mistralton",Vector2i(49,51),U,9)
	for group in [BOTH,LATE if late else EARLY]:
		for town in group:
			for row in group[town]:
				if not issues.is_empty():return
				round_trip(town,row)

func start_walk()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.snd.music_on=false
	game.snd.sfx_on=false
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,65,[33,57,70,15])]
	world=game.world

func run()->void:
	Save.use_test_slot()
	await start_walk()
	inspect_era(false)
	if issues.is_empty():inspect_era(true)
	Save.clear_test_slot()
	if frontage_count!=52 or side_lane_steps!=260 or restores!=52 or exits_used!=152:
		report("incomplete street visit")
	print("UNOVA FACINGS ","PASS" if issues.is_empty() else "FAIL"," doors=",frontage_count,
		" exits=",exits_used," transfers=",transitions," saves=",restores," lane_steps=",side_lane_steps)
	quit(0 if issues.is_empty() else 1)
