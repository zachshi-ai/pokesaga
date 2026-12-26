extends RefCounted
## Unfinished pushes belong to the current room only. A trip out and
## back resets them. A filled socket remains recorded in field flags.
const KEY:="unova_pushes"
const SINNOH:="sinnoh_pushes"

static func record(w,save:Dictionary)->void:
	save.erase(KEY)
	save.erase(SINNOH)
	var m:Dictionary=w.map_data
	var local:bool=m.has("platinum_native")
	if not local and not (m.get("unova_native",false) and m.physics.has("strength_pits")):return
	var positions:Dictionary={}
	for obj in w.objects:
		if obj.kind!="boulder" or not obj.has("legacy_at"):continue
		var key:String=w._object_key(obj)
		if w.taken.get(key,false) or obj.at==obj.legacy_at:continue
		positions[key]=obj.at.duplicate()
	if not positions.is_empty():
		var state:={"map":m.id,"era":m.get("unova_era",""),"at":positions}
		if local and w.stone_start.x>=0:state.start=[w.stone_start.x,w.stone_start.y]
		save[SINNOH if local else KEY]=state
	elif local:
		w.stone_start=Vector2i(-1,-1)

static func restore(w,save:Dictionary,hero:Vector2i)->void:
	var state:Dictionary=save.get(SINNOH if w.map_data.has("platinum_native") else KEY,{})
	if state.is_empty() or state.get("map")!=w.map_data.id or state.get("era")!=w.map_data.get("unova_era",""):return
	var active:Dictionary={}
	var placed:Dictionary={}
	var updates:Array=[]
	for row in w.objects:
		var key:String=w._object_key(row)
		if row.kind!="boulder" or w.taken.get(key,false):continue
		var cell:Array=state.at.get(key,row.at)
		if cell.size()!=2:return
		var pt:=Vector2i(int(cell[0]),int(cell[1]))
		if placed.has(pt) or pt==hero:return
		placed[pt]=true
		if not state.at.has(key):continue
		if w.is_blocked(pt) or w.is_water(pt) or (w.is_hole(pt) and not w.hole_filled(pt)):return
		if not w.warp_at(pt).is_empty():return
		var obstacle:Dictionary=w.object_at(pt)
		if obstacle.get("kind","boulder")!="boulder":return
		active[key]=true
		updates.append([row,[pt.x,pt.y]])
	if active.size()!=state.at.size():return
	for entry in updates:entry[0].at=entry[1]
	if state.has("start") and state.start is Array and state.start.size()==2 and w.map_data.has("platinum_native"):
		w.stone_start=Vector2i(int(state.start[0]),int(state.start[1]))
	w._draw_objects()

## Reset only loose puzzle stones. Keep broken rocks, collected items,
## crew and campaign gates. Return to the player's first push, never to
## the map spawn (a separate hall may lead to a different exit).
static func retry_allowed(w)->bool:
	var start:Vector2i=w.stone_start
	if not w.map_data.has("platinum_native") or start.x<0 or w.is_blocked(start) or w.is_water(start):return false
	if w.is_ice(start) or w.is_climb(start) or w.elevation_at(start)==15 or not w.warp_at(start).is_empty():return false
	var nearby:=false
	var changed:=false
	for obj in w.objects:
		if obj.kind!="boulder" or not obj.get("platinum_obstacle",false):continue
		if w.taken.get(w._object_key(obj),false):continue
		var at:=Vector2i(int(obj.legacy_at[0]),int(obj.legacy_at[1]))
		if at==start or w.is_blocked(at):return false
		if (at-start).length_squared()==1:nearby=true
		if obj.at!=obj.legacy_at:changed=true
	return nearby and changed

static func offer(g)->bool:
	var w=g.world
	if not retry_allowed(w):return false
	var start:Vector2i=w.stone_start
	var room:String=w.map_data.id
	g._pick("石头推不动了。要重新摆放这里的巨石吗？",["继续尝试","复位巨石，回到第一次推石的位置"],func(i:int):
		if i!=1 or w.map_data.id!=room or w.stone_start!=start or not retry_allowed(w):return
		for obj in w.objects:
			if obj.kind=="boulder" and obj.get("platinum_obstacle",false):
				obj.at=obj.legacy_at.duplicate()
		w.stone_start=Vector2i(-1,-1)
		w.surfing=false
		w.warp_to(start)
		w._draw_objects()
		g._persist()
		g._show_toast("巨石已复位，拿到的道具仍在背包里。"))
	return true
