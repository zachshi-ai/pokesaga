extends "res://tools/test_field_contacts.gd"
## Test the visible cast, including characters who use a vacant slot on
## another actor's departure, against the game's directional A resolver.
var story_tests:=0
var side_tests:=0
var visits:=0
var helpers:=0
var doorstep_people:={}
var observed:={}
var passed:={}

func examine_stage(m:Dictionary,f:Dictionary,stage:String,speaker:="")->void:
	var prefix:String=f.get("a_version","") if era=="alola" else f.get("g_version","")
	inspect_roles(m,f,prefix+"-"+stage)
	var people:={}
	for n in world.npcs:
		var pos:=vec(n.at)
		if n.get("pass_through",false):continue
		if people.has(pos):failures[str([current,"two actors",pos,people[pos],n.name])]=tag
		people[pos]=n.get("role",n.get("name",""))
		if not speaker.is_empty() and speaker==n.get("role",""):observed[tag]=true
	if not speaker.is_empty():
		if not observed.has(tag):failures[str([current,"actor missing",speaker])]=tag
		story_tests+=1
	if not m.get("hoenn_art",{}).has("street_doors"):return
	for w in m.warps:
		if not w.has("front_tag"):continue
		var pos:=vec(w.at)
		var arrival:=pos+Vector2i.DOWN
		if people.has(pos) or people.has(arrival):
			failures[str([current,"occupied door",pos])]=tag
			continue
		var next:=arrival+Vector2i.DOWN
		if people.has(next):
			doorstep_people[str([current,next,people[next]])]=tag
		if world.is_blocked(arrival) or not [Vector2i.DOWN,Vector2i.LEFT,Vector2i.RIGHT].any(func(d):
				return usable(arrival+d) and world.warp_at(arrival+d).is_empty()):
			failures[str([current,"no way off porch",arrival])]=tag
		else:visits+=1

func islands()->void:
	era="alola"
	var campaign=load("res://core/alola_campaign.gd")
	var side=load("res://core/alola_side.gd")
	for v in ["sun","moon","ultra_sun","ultra_moon"]:
		var start:={"a_version":v,"a_started":true,"a_starter":722}
		var f:=start.duplicate()
		for e in campaign.data()[v].events:
			if e.id=="a_poipole_return":continue
			examine_stage(db.load_map(era,e.map),f,e.id,e.id)
			for action in e.steps:
				if action.has("flag"):f[action.flag]=true
			f[e.id]=true
		for mid in db.load_region(era).map_ids:
			var m:Dictionary=db.load_map(era,mid)
			examine_stage(m,start,"arrival")
			examine_stage(m,f,"post")
		for row in side.rows().values():
			var active:=f.duplicate()
			for key in row.require:active[key]=true
			for key in row.get("until",[]):active.erase(key)
			if not side.eligible(row,active):
				active.a_reverse_world=true
				if not side.eligible(row,active):continue
			var site:Dictionary=db.load_map(era,row.map)
			examine_stage(site,active,"side-"+row.id,"alola_side_"+row.id)
			side_tests+=1

func mainland()->void:
	era="galar"
	var early:Dictionary=load("res://core/galar_campaign.gd").data()
	var late:Dictionary=load("res://core/galar_later.gd").data()
	var dlc=load("res://core/galar_expansion.gd")
	dlc.load_events()
	for v in ["sword","shield"]:
		var start:={"g_version":v,"g_started":true,"g_starter":810}
		var f:=start.duplicate()
		for book in [early,late]:
			for e in book.events:
				if e.get("version",v)!=v:continue
				for req in e.require:
					if str(req).begins_with("g_badge_"):f[req]=true
				examine_stage(db.load_map(era,e.map),f,e.id,e.id)
				f[e.id]=true
			for side in book.get("side_events",[]):
				var active:=f.duplicate()
				for req in side.require:active[req]=true
				examine_stage(db.load_map(era,side.map),active,side.id,side.id)
				side_tests+=1
		for mid in dlc.maps:
			for e in dlc.maps[mid]:
				var active:=f.duplicate()
				for req in e.require:active[req]=true
				if e.has("unless"):active.erase(e.unless)
				if e.has("branch"):active[e.branch[0]]=e.branch[1]
				examine_stage(db.load_map(mid.split("_")[0],mid),active,e.id,e.id)
				helpers+=1
		for rows in dlc.maps.values():
			for event in rows:f[event.id]=true
		for region in ["galar","armor","crown"]:
			for mid in db.load_region(region).map_ids:
				var site:Dictionary=db.load_map(region,mid)
				examine_stage(site,start,"arrival")
				examine_stage(site,f,"post")

func run()->void:
	db=root.get_node("Data")
	world=Walker.new()
	root.add_child(world)
	var args:=OS.get_cmdline_user_args()
	if "--galar" not in args:islands()
	if "--alola" not in args:mainland()
	if args and args[0].is_absolute_path():
		var out:=FileAccess.open(args[0],FileAccess.WRITE)
		out.store_string(JSON.stringify(audit))
		out.close()
	for key in failures:print(key," ",failures[key])
	for key in doorstep_people:print("near ",key," ",doorstep_people[key])
	print("FIELD ROSTERS ","PASS" if failures.is_empty() else "FAIL"," stages=",sections,
		" required=",story_tests," side=",side_tests," expansion=",helpers," actors=",examined," panels=",boards,
		" forecourts=",visits," doorstep guests=",doorstep_people.size()," failures=",failures.size())
	world.queue_free()
	quit(int(not failures.is_empty()))
