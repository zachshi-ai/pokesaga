extends RefCounted
## Share the field encounter calendar. Apply snow to a fresh instance,
## never to a cached map or a permanently altered save.

static func season(month: int) -> int:
	return posmod(month - 1, 4)

static func apply(m: Dictionary, month: int) -> Dictionary:
	if m.has("unova_runoff") and not m.has("runoff_season"):
		m=water_level(m,month)
	if m.has("unova_foliage") and not m.has("field_season"):
		m=m.duplicate()
		m.field_season=season(month)
		if m.field_season==2:
			m.hoenn_art=m.hoenn_art.duplicate()
			m.hoenn_art.autumn_layers=m.unova_foliage
	if not m.has("unova_drifts") or m.has("drift_season"):return m
	var out:=m.duplicate()
	out.drift_season=season(month)
	if out.drift_season!=3:return out
	out.physics=m.physics.duplicate()
	out.physics.collision=m.physics.collision.duplicate(true)
	for r in m.unova_drifts.steps:
		for y in range(int(r[1]),int(r[3])+1):
			for x in range(int(r[0]),int(r[2])+1):
				out.physics.collision[y][x]=0
	out.hoenn_art=m.hoenn_art.duplicate()
	out.hoenn_art.snow_layers=m.unova_drifts.layers
	if m.hoenn_art.has("frost_pages"):
		out.hoenn_art.street_pages=m.hoenn_art.street_pages.duplicate(true)
		for page in out.hoenn_art.street_pages:
			page[0]=m.hoenn_art.frost_pages.get(page[0],page[0])
	if m.get("npcs",[]).any(func(person):return person.has("winter_post")):
		# Switch both duty station and dialogue on the active map only.
		out.npcs=m.npcs.duplicate(true)
		for person in out.npcs:
			if person.has("winter_post"):person.merge(person.winter_post,true)
	return out

static func thaw(m: Dictionary, place: Vector2i) -> Vector2i:
	if int(m.get("drift_season",3))==3:return place
	var route: Dictionary=m.unova_drifts
	for i in route.steps.size():
		var r: Array=route.steps[i]
		if place.x>=int(r[0]) and place.x<=int(r[2]) and place.y>=int(r[1]) and place.y<=int(r[3]):
			return Vector2i(int(route.landings[i][0]),int(route.landings[i][1]))
	# This small hollow, too, has no way out after the thaw. The actual
	# cottage on the upper bank still has a jump home. Leave it intact.
	if m.id=="unova_icirrus" and ((place.x>=33 and place.x<=37 and place.y>=57) or (place.x>=38 and place.x<=42 and place.y>=60)):
		return Vector2i(37,55)
	return place


# Independent of the four calendar seasons. The blast is heard inside the
# house and the city stays frozen through the confrontation in the chasm.
static func siege_phase(flags: Dictionary) -> String:
	if flags.get("u2_splicers",false) and not flags.get("u2_ghetsis",false):
		return "frozen"
	return ""

# The wet months cover only the five low crossings. Both banks, the
# pump-room stairs, and all plot actors stay on the all-season gallery.
static func water_level(base:Dictionary,month:int)->Dictionary:
	var out:=base.duplicate()
	out.runoff_season=season(month)
	if int(out.runoff_season)<2:return out
	out.physics=base.physics.duplicate()
	out.physics.water=base.physics.water.duplicate(true)
	out.physics.phenomena=base.physics.phenomena.duplicate()
	for r in base.unova_runoff.cells:
		var left:=int(r[0])
		var right:=int(r[2])+1
		for y in range(int(r[1]),int(r[3])+1):
			var line:String=out.physics.phenomena[y]
			out.physics.phenomena[y]=line.left(left)+"2".repeat(right-left)+line.substr(right)
			for x in range(left,right):out.physics.water[y][x]=0
	out.hoenn_art=base.hoenn_art.duplicate()
	out.hoenn_art.street_layer=[base.unova_runoff.drained,0,0]
	return out

static func dry_footing(m:Dictionary,spot:Vector2i,afloat:bool)->Vector2i:
	if afloat or int(m.get("runoff_season",0))>=2:return spot
	var runoff:Dictionary=m.unova_runoff
	for i in runoff.cells.size():
		var r:Array=runoff.cells[i]
		if spot.x>=r[0] and spot.x<=r[2] and spot.y>=r[1] and spot.y<=r[3]:
			return Vector2i(int(runoff.landings[i][0]),int(runoff.landings[i][1]))
	return spot
