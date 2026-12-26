extends RefCounted

# Two different sets of obstacles can occupy the very same coordinate.
# Unique cave and interior IDs already contain the era. Keep existing
# keys there, including the two boulders on the mandatory league route.
const COMMON := ["unova_2","unova_13","unova_15","unova_16","unova_18","unova_dreamyard"]

static func board(map:Dictionary) -> String:
	var id:=str(map.get("id",""))
	return id+"@"+str(map.unova_era) if id in COMMON and map.has("unova_era") else id

static func project(map:Dictionary,objects:Array,flags:Dictionary) -> void:
	if not map.id in COMMON:return
	var key:=board(map)
	var once:="u_obstacles:"+str(map.id)
	var update:=not flags.has(once)
	var old_rocks:=[]
	var old_pits:=[]
	var used:=false
	for obj in objects:
		if not obj.kind in ["boulder","cut"]:continue
		obj.legacy_map=key
		if not update:continue
		var at:Array=obj.get("legacy_at",obj.at)
		var suffix:=":%d,%d"%[at[0],at[1]]
		if not flags.get(str(map.id)+suffix,false):continue
		used=true
		if obj.kind=="cut":
			# Trees already had a second, era-specific marker.
			if flags.get(obj.get("flag",""),false):flags[key+suffix]=true
		else:
			old_rocks.append(suffix)
	if not update:return
	for group in map.physics.get("strength_pits",[]):
		if group.any(func(at):return flags.get("hole:%s:%d,%d"%[map.id,at[0],at[1]],false)):
			old_pits.append(group)
			used=true
	if not used:return
	# A pre-4.69 save cannot identify the era of a filled hole.
	# Credit its active board once. Never consume a rock for an
	# empty socket (older versions allowed sinking one in water).
	flags[once]=map.unova_era
	for i in mini(old_rocks.size(),old_pits.size()):
		flags[key+old_rocks[i]]=true
		for at in old_pits[i]:flags["hole:%s:%d,%d"%[key,at[0],at[1]]]=true
