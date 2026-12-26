extends "res://tools/audit_ds_fields.gd"
## Audit every stored walk-in animation, including the actor-dependent
## first step of ten Sinnoh buildings. Kanto league aisles deliberately
## advance several steps into the next battle room.
var paths:=0
var guarded:=0
var failures:=[]
var layouts:={}

func check_entry(m:Dictionary,t:Dictionary,origin:Vector2i,finish:Vector2i)->void:
	var first:=origin+Vector2i.DOWN
	guarded+=1
	for open in [true,false]:
		world.running=open
		world.taken={"s_started":true,"s_library_entry":open,"s_library":open,
			"s_fantina_ready":open,"s_suite_returned":open,"s_badge_6":not open}
		world.load_map(m)
		world.finish_walk()
		world.refresh_story_actors(world.taken)
		var occupied:bool=not world._npc_at(first).is_empty()
		var key:String=m.id
		layouts[key]=int(layouts.get(key,0))|(2 if occupied else 1)
		for fixture in [false,true]:
			if fixture:
				if occupied:
					world.npcs=world.npcs.filter(func(actor):return point(actor.at)!=first)
				else:world.npcs.append({"at":[first.x,first.y],"local_id":"returning_guest"})
				occupied=not occupied
			world.arrive(t)
			if occupied:
				if world.walking or world.player_pos!=finish or world.render_pos!=Vector2(finish):
					failures.append([key,"crossed staff"])
			else:
				if not world.walking or world.render_pos!=Vector2(origin):failures.append([key,"sill"])
				if world.step(Vector2i.DOWN):failures.append([key,"interrupted"])
				world.tick_walk(1.)
				if world.walking or world.player_pos!=first or world.render_pos!=Vector2(first):
					failures.append([key,"first step",world.player_pos])
			if world.is_blocked(world.player_pos) or not world._npc_at(world.player_pos).is_empty():
				failures.append([key,"blocked exit"])
			paths+=1

func run():
	db=root.get_node("Data")
	world=Walker.new()
	root.add_child(world)
	var total:=0
	var long_walks:=0
	for location in ["regions/kanto/maps","regions/sevii/maps","hoenn_native/maps","hgss/maps","platinum_native/maps",
			"unova_native/bw","unova_native/b2","regions/kalos/maps","regions/alola/maps",
			"regions/galar/maps","regions/armor/maps","regions/crown/maps"]:
		var root_dir:="res://content/"+str(location)
		if not DirAccess.dir_exists_absolute(root_dir):continue
		for file in DirAccess.get_files_at(root_dir):
			if file.get_extension()!="json":continue
			var data:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(root_dir+"/"+file))
			for w in data.get("warps",[]):
				var dest:Dictionary=w.get("to",{})
				if not dest.has("arrival_from"):continue
				var start:Vector2i=point(dest.arrival_from)
				var at:Vector2i=point(dest.at)
				total+=1
				if (at-start).length_squared()==1:continue
				if location=="regions/kanto/maps" and dest.map.begins_with("pokemon_league_") and at-start==Vector2i(0,-5):
					long_walks+=1
					continue
				if location=="platinum_native/maps" and at-start==Vector2i(0,2):
					check_entry(db.load_map("sinnoh",dest.map),dest,start,at)
					continue
				failures.append([data.id,dest.map,start,at])
	if paths!=40 or guarded!=10 or long_walks!=3 or total<1230:failures.append("missing cases")
	print("STORY LANDINGS ",layouts)
	if not failures.is_empty():print(failures.slice(0,10))
	print("FIELD DOORS ","PASS" if failures.is_empty() else "FAIL"," animations=",total," guarded=",guarded,
		" stages=",paths," league=",long_walks," failed=",failures.size())
	quit(int(not failures.is_empty()))
