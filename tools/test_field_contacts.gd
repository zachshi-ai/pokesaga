extends "res://tools/test_native_streets.gd"
## Test interaction from a real standing square. Use the world's
## A-button target resolution, including desk reach and crowded aisles.
## This isolates interaction checks from the separate traversal tests.
var examined:=0
var desks:=0
var boards:=0
var tag:=""
var audit:=[]
var failures:={}
var shared:=0
var services:=0
var locks:={}
var opened:={}
var temporary:=0
var ice_checks:=0
var shutter_checks:=0
# A script may use the only reading position until its owner steps aside.
# Both the interfering character now and the very same target afterwards
# must resolve via A. Keep a missing second phase as a failing result.
const OCCUPANTS:={
	"TwinleafTownRivalHouse2F_PC":"RIVAL",
	"ValleyWindworksOutside_Door":"GRUNT_M",
	"EternaCity_Statue":"CYRUS",
	"GalacticHQControlRoom_MachineUxie":"UXIE",
	"GalacticHQControlRoom_MachineMesprit":"MESPRIT",
	"GalacticHQControlRoom_MachineAzelf":"AZELF",
	"GalacticHQControlRoom_Button":"SATURN",
	"TurnbackCaveGiratinaRoom_Portal":"GIRATINA",
	"FLAG_OBTAINED_HIDDEN_MT_CORONET_B1F_GREEN_SHARD":"ITEM_ULTRA_BALl",
	"FLAG_OBTAINED_HIDDEN_OREBURGH_CITY_PEARL":"ITEM_YELLOW_SHARD",
}

func usable(at:Vector2i)->bool:
	if world.is_blocked(at):return false
	var warp:Dictionary=world.warp_at(at)
	if warp.get("trigger","") in ["door","step","panel"]:return false
	return true

func check_face(n:Dictionary,is_person:bool,shared_part:=false,occupant:="")->bool:
	var target:=vec(n.at)
	var approaches:=[]
	var near:=false
	for step in DIR:
		var d:Vector2i=step
		for distance in ([1,2] if is_person else [1]):
			if distance==2 and not world.is_desk(target-d):continue
			var at:Vector2i=target-d*distance
			if not usable(at):
				# Stepping onto a return mat starts a warp, but arriving from
				# the previous elevator puts you at rest on that exact mat.
				if n.get("local_id","")!="LOCALID_ENTRANCE_DOOR" or world.is_blocked(at):continue
				if at!=Vector2i(8,11) or world.warp_at(at).get("trigger","")!="step":continue
			world.player_pos=at
			world.facing=DIR[d]
			world.last_obj={}
			world.last_npc={}
			if n.get("local_id","")=="LOCALID_ENTRANCE_DOOR":world.step_interact()
			else:world._check_talk()
			if is_person:
				if world.last_npc!=n:continue
			elif world.last_obj.get("at",[])!=n.at:continue
			approaches.append([at.x,at.y])
			if distance==1:near=true
	var id:String=str(n.get("local_id",n.get("role",n.get("kind",""))))
	var text:String=str(n.get("lines",n.get("text","")))
	if shared_part:return not approaches.is_empty()
	if world.map_data.get("kalos_center",false) and (n.get("heal",false) or n.get("kalos_shop",false) or n.get("kind","")=="pc"):
		var front:Vector2i=target+Vector2i.DOWN*(2 if is_person else 1)
		if [front.x,front.y] not in approaches or (is_person and not world.is_counter(target+Vector2i.DOWN)):
			failures[str([current,"counter front",front,n.get("name","")])]=tag
		else:services+=1
	if is_person:
		examined+=1
		if not near and not approaches.is_empty():desks+=1
	else:boards+=1
	if not OS.get_cmdline_user_args().is_empty():
		audit.append([era,current,tag,n.at,id,n.get("name",""),text.left(66),approaches])
	if not approaches.is_empty():return true
	# A spectator may face a continuous rail, or a guardian stand
	# before its own shrine. Read the same exhibit from the next tile.
	# Never excuse a blocked reader unless the adjacent panel works.
	if not is_person and n.get("kind")=="sign":
		for step in DIR:
			var part:Dictionary=world.object_at(target+step)
			if part.get("kind")=="sign" and part.get("text","")!="" and part.get("text")==n.text and check_face(part,false,true):
				shared+=1
				return true
	if occupant!="":
		locks[occupant]=tag
		return false
	var issue:=str([era,current,n.at,id,n.get("name",""),text.left(25)])
	if not failures.has(issue):failures[issue]=tag
	return false

func inspect_roles(m:Dictionary,f:Dictionary,stage:String)->void:
	current=m.id
	tag=stage
	world.bike=false
	world.taken=f
	world.load_map(m)
	world.finish_walk()
	world.refresh_story_actors(f)
	# The drawing-free Walker still needs the current floor collision,
	# the correct trainer lineup and the proper lift/snowball state.
	if m.has("platinum_gym"):
		world.emerald_collision=m.physics.collision.duplicate(true)
		for tile in preload("res://core/platinum_gym.gd").overrides(world):
			world.emerald_collision[int(tile[1])][int(tile[0])]=int(tile[4])
	# Walker intentionally skips drawing, including the live lift lamps.
	if m.get("hoenn_art",{}).has("league_lamps"):
		world.terrain_phase=preload("res://core/unova_league.gd").seals(f)
	var spoken:={}
	for n in world.npcs:
		if n.get("pass_through",false):continue
		if n.get("platinum_gfx","")=="OBJ_EVENT_GFX_SNOWBALL":
			# An impact target, not a dialogue. test_sinnoh_rink slides
			# through every snowball and verifies persistence.
			if not world.is_blocked(vec(n.at)):failures[current+str(n.at)]=tag
			ice_checks+=1
			continue
		var rider:bool=era=="alola" and m.get("alola_swims",{}).keys().any(func(k):return m.alola_anchors[k]==n.at)
		if rider:world.surfing=true
		if check_face(n,true):
			if n.get("local_id","")=="LOCALID_ENTRANCE_DOOR":shutter_checks+=1
			spoken[n.get("local_id","")]=vec(n.at)
		if rider:world.surfing=false
	for o in world.objects:
		if o.get("kind","") not in ["sign","wall_map","pc"]:continue
		var script:String=o.get("source_script","")
		var rid:=str([current,vec(o.at),script])
		var person:="LOCALID_"+str(OCCUPANTS.get(script,""))
		var occupant:=""
		if OCCUPANTS.has(script) and spoken.has(person) and (spoken[person]-vec(o.at)).length_squared()<=1:occupant=rid
		if check_face(o,false,false,occupant):
			if script=="TurnbackCaveGiratinaRoom_Portal" and not f.get("s_caught_487",false):continue
			opened[rid]=true
	sections+=1

func survey_unova()->void:
	for times in ["bw","b2"]:
		era=times
		db.set_unova_era(era)
		var second:=era=="b2"
		var base:={"u1_started":true,"u2_started":second,"u1_ghetsis":second,"u1_starter":495,"u2_starter":501}
		var complete:=base.duplicate()
		for event in load("res://core/unova_campaign.gd").data().events:
			if int(event.era)!=(2 if second else 1):continue
			complete[event.id]=true
			if event.trigger.kind!="talk":continue
			var active:=base.duplicate()
			for key in event.require:active[key]=true
			inspect_roles(db.load_map("unova",event.map),active,event.id)
		for mid in db.load_region("unova").map_ids:
			var m:Dictionary=db.load_map("unova",mid)
			if m.get("unova_technical",false):continue
			inspect_roles(m,complete,"post")
			inspect_roles(m,base,"arrival")

func survey_kalos()->void:
	era="kalos"
	var chapter:=load("res://core/kalos_campaign.gd")
	var quests:=load("res://core/kalos_side.gd")
	var base:={"k_started":true,"k_dressed":true,"k_version":"x","k_starter":656}
	var complete:=base.duplicate()
	for event in chapter.data().events:
		var active:=complete.duplicate()
		for key in event.require:active[key]=true
		active.erase(event.id)
		inspect_roles(db.load_map("kalos",event.map),active,event.id)
		complete[event.id]=true
	# A free side slot can be occupied by a story actor or the previous
	# side quest. Check the live roster at each change of duty.
	for event in quests.data().events:
		var active:=complete.duplicate()
		for key in event.requires:active[key]=true
		for key in event.until:active.erase(key)
		if event.get("version","")!="":active.k_version=event.version
		inspect_roles(db.load_map("kalos",event.map),active,event.id)
		complete["ks_"+str(event.id)]=true
	for mid in db.load_region("kalos").map_ids:
		var m:Dictionary=db.load_map("kalos",mid)
		if not m.get("kalos_native",false):continue
		inspect_roles(m,base,"arrival")
		inspect_roles(m,complete,"post")

func survey_sinnoh()->void:
	era="sinnoh"
	var chapter:=load("res://core/sinnoh_campaign.gd")
	var base:={"s_started":true,"s_starter":390}
	var complete:Dictionary=load("res://core/platinum_door_audit.gd").completed_field()
	var book:Dictionary=chapter.data()
	var progress:=base.duplicate()
	for event in book.events+book.postgame:
		var active:=progress.duplicate()
		for key in event.require:active[key]=true
		active.erase(event.id)
		var name:String=chapter._map_ids.get(event.map,"")
		if name!="":inspect_roles(db.load_map("sinnoh",name),active,event.id)
		progress[event.id]=true
	for mid in db.load_region("sinnoh").map_ids:
		var m:Dictionary=db.load_map("sinnoh",mid)
		if not m.get("platinum_native",false) or m.get("platinum_technical",false):continue
		inspect_roles(m,base,"arrival")
		inspect_roles(m,complete,"post")
		if m.id=="sinnoh_turnback_cave_giratina_room":
			inspect_roles(m,complete.merged({"s_champion":true,"s_caught_487":true},true),"portal")
		if m.id in ["sinnoh_mt_coronet_b1f","sinnoh_oreburgh"]:
			var picked:=complete.duplicate()
			for item in m.npcs:
				var code:String=item.get("source_script","")
				if code.begins_with("VisibleItems_"):picked["s_pick_"+code]=true
			inspect_roles(m,picked,"collected")
		if m.get("platinum_gym",{}).get("kind","")=="lift":
			for level in range(1,4):
				var above:=complete.duplicate(true)
				above["pl_gym_"+m.id]={"floor":level}
				inspect_roles(m,above,"lift"+str(level))
		if m.has("platinum_cycling"):
			inspect_roles(m,complete.merged({"platinum_cycling_deck":true},true),"deck")

func run()->void:
	db=root.get_node("Data")
	world=Walker.new()
	root.add_child(world)
	var args:=OS.get_cmdline_user_args()
	if "--sinnoh" in args or "--all" in args:
		survey_sinnoh()
	if "--sinnoh" not in args or "--all" in args:
		survey_unova()
		survey_kalos()
	if not args.is_empty() and args[0].is_absolute_path():
		var file:=FileAccess.open(args[0],FileAccess.WRITE)
		file.store_string(JSON.stringify(audit))
		file.close()
	for panel in locks:
		if not opened.has(panel):failures[panel]=locks[panel]
		else:temporary+=1
	for record in failures:print(record," ",failures[record])
	print("FIELD CONTACTS ","PASS" if failures.is_empty() else "FAIL"," stages=",sections,
		" actors=",examined," service fronts=",services," counters=",desks," panels=",boards," shared=",shared," temporary=",temporary," entrance shutters=",shutter_checks," ice=",ice_checks," failures=",failures.size())
	world.queue_free()
	quit(0 if failures.is_empty() else 1)
