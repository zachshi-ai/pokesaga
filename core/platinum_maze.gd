extends RefCounted
## The count on the pillars excludes the vestibule and final sanctuary.
## A generated destination belongs to this visit and survives a shared save.
const ENTRY="sinnoh_turnback_cave_entrance"
const LAST="sinnoh_turnback_cave_giratina_room"
const COLUMN="sinnoh_turnback_cave_pillar_room"

static func next_room(state:Dictionary,roll:int,pattern:int)->String:
	if int(state.pillars)>=3:return LAST
	if int(state.rooms)>=30:return ENTRY
	if roll<25:return COLUMN
	return "sinnoh_turnback_cave_pillar_%d_room_%d"%[int(state.pillars)+1,pattern]

static func arrive(w,target:Dictionary)->void:
	var room:=str(w.map_data.id)
	if not room.begins_with("sinnoh_turnback_cave_"):return
	var state:Dictionary=w.taken.get_or_add("pl_turnback",{})
	if room==ENTRY or state.is_empty():
		state.clear()
		state.merge({"rooms":0,"pillars":0,"counted":true})
	elif not state.has("counted"):
		# Early saves counted the entrance itself.
		state.rooms=maxi(0,int(state.get("rooms",1))-1)
		state.counted=true
	if room==LAST:
		# Returning from the rift is the same visit, not a fourth pillar.
		if not state.has("offer"):
			state.offer=reward(w.taken)
		w.refresh_story_actors(w.taken)
		return
	if room==COLUMN:state.pillars=mini(3,int(state.pillars)+1)
	if room!=ENTRY:state.rooms=int(state.rooms)+1
	# Returning to the vestibule starts a new try. Only the stairs at
	# the central inscription leave the maze for Sendoff Spring.
	state.entry=[11,16] if room==ENTRY else target.at
	state.next=next_room(state,randi_range(0,99),randi_range(1,6))

static func destination(w,row:Dictionary)->Dictionary:
	var state:Dictionary=w.taken.get("pl_turnback",{})
	if state.is_empty() or str(w.map_data.id)==LAST:return row.to
	if row.at==state.get("entry",[]) and int(state.pillars)<3:return row.to
	return row.to.merged({"map":state.get("next",ENTRY)},true)

static func reward(flags:Dictionary)->String:
	var state:Dictionary=flags.get("pl_turnback",{})
	if not flags.get("s_caught_487",false) or int(state.get("pillars",0))!=3:return ""
	var traversed:=int(state.get("rooms",0))
	if traversed<3 or traversed>30:return ""
	if traversed==3:return "REAPER_CLOTH"
	return "RARE_BONE" if traversed<=15 else "STARDUST"
