extends RefCounted
## Check local alternatives in the same part of a 4.69 map. The build
## records the walkable surface *before* a new tree, table or railing
## went in. A valid position never moves. This runs on resume/return
## only, never during a normal step or a story warp.
static var _routes: Dictionary = {}

static func landing(world, old: Vector2i, afloat: bool) -> Vector2i:
	var m: Dictionary = world.map_data
	if not (m.has("footpaths") or m.has("walkways")):
		return old
	if world.is_water(old)==afloat and (afloat or not world.is_blocked(old)):
		if world.warp_at(old).is_empty() and world._npc_at(old).is_empty() and not world._blocked_by_object(old):
			return old
	if _routes.is_empty():
		_routes = JSON.parse_string(FileAccess.get_file_as_string("res://content/field_returns.json"))
	var name := "%s/%s/%s" % [m.get("unova_era",""),m.get("id",""),m.get("platinum_flower","")]
	for row in _routes.get(name, []):
		if int(row[0])!=old.x or int(row[1])!=old.y or bool(int(row[2]))!=afloat:
			continue
		for i in range(3, row.size(), 2):
			var q := Vector2i(int(row[i]), int(row[i+1]))
			if world.is_water(q)!=afloat or world.is_waterfall(q) or world.is_ice(q) or world.ledge_bits(q):
				continue
			if not world.warp_at(q).is_empty() or not world._npc_at(q).is_empty() or world._blocked_by_object(q):
				continue
			if not afloat and (world.is_blocked(q) or not world._dry_exit(q)):
				continue
			return q
		break
	return old
