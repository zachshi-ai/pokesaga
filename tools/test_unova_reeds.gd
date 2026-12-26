extends "res://tools/test_unova_soundings.gd"
## Follow the reed beds without Surf. Try to walk into each deep pool,
## use the in-game prompt and visit every deep cell without dismounting.
const Calendar=preload("res://core/unova_seasons.gd")
const WARM=Vector2i(44,43)
const COLD=Vector2i(43,50)
var reeds:=0
var pools:=0
var swum:=0
var guides:=0
var turns:=0
var corners:=0

func talk_to_warden(winter:bool)->void:
	var q:=COLD if winter else WARM
	var other:=WARM if winter else COLD
	var guard:Dictionary=world._npc_at(q)
	if not guard.has("winter_post") or world._npc_at(other).has("winter_post"):
		report("duty position "+str(q)+" "+str(guard));return
	if ("积雪" if winter else "芦苇") not in guard.lines[0]:
		report("wrong advice");return
	if not seek(q.x-1,q.y):return
	world.facing="right"
	if world.can_step(Vector2i.RIGHT):report("walk through warden");return
	game._on_action()
	if game._dialogs.is_empty():report("silent warden");return
	game._close_all_dialogs()
	guides+=1

func wade()->void:
	for y in range(38,54):
		for i in world.tile_size.x:
			var x:int=i if y%2 else world.tile_size.x-1-i
			var q:=Vector2i(x,y)
			if world.is_water(q) or world.blocked_by_terrain(q) or world.tile_at(q)!=11:continue
			if not seek(x,y):return
			if world.player_pos!=q or world.surfing or not world.wild_tile_here():
				report("reed bed "+str(q));return
			reeds+=1

func lap(bank:Vector2i,dir:Vector2i,bounds:Rect2i)->void:
	if not seek(bank.x,bank.y):return
	world.facing=DIR[dir]
	var entry:=bank+dir
	if world.surfing or not world.is_water(entry) or world.can_step(dir):
		report("walked into pool "+str(entry));return
	game._on_action()
	if game._has_rod():press("冲浪","这里是水面")
	press("好","要冲浪吗")
	world.tick_walk(1.)
	if not world.surfing or world.player_pos!=entry:
		report("not surfing at "+str(entry));return
	pools+=1
	var only_water:=PackedByteArray()
	only_water.resize(ceili(world.tile_size.x*world.tile_size.y/8.))
	for y in range(bounds.position.y,bounds.end.y):
		for i in bounds.size.x:
			var q:=Vector2i(bounds.position.x+i if y%2 else bounds.end.x-1-i,y)
			if not world.is_water(q):
				if q==Vector2i(39,43):
					if world.tile_at(q)!=11 or world.blocked_by_terrain(q):report("lost corner reed")
					continue
				if not world.blocked_by_terrain(q):report("walkable stone "+str(q))
				corners+=1
				continue
			if not go(q,only_water,true):return
			if not world.surfing:report("wrong surf animation");return
			swum+=1
	if not go(entry,only_water,true):return
	resume()
	if not world.step(-dir):report("stuck at bank");return
	world.tick_walk(1.)
	if world.surfing or world.player_pos!=bank:report("did not dismount");return

func tour(period:String)->void:
	era=period
	var late:=era=="b2"
	game._flags().merge({"u1_started":true,"u1_ghetsis":late,"u1_memory":false,
		"u2_started":late,"u2_champion":late,"u1_hm_3":true,"u2_hm_3":late},true)
	db.set_unova_era(era)
	world.taken=game._flags()
	current="unova_icirrus"
	var raw:Dictionary=db.load_map("unova",current)
	var first:Dictionary=Calendar.apply(raw,1)
	db.regions.unova.maps[current]=first
	world.load_map(first)
	world.refresh_story_actors(game._flags())
	world.warp_to(Vector2i(24,37))
	world.finish_walk()
	world.running=true
	for month in [1,4]:
		if not issues.is_empty():break
		var winter:bool=month==4
		talk_to_warden(winter)
		wade()
		lap(Vector2i(31,44),Vector2i.RIGHT,Rect2i(32,43,8,4))
		lap(Vector2i(36,48),Vector2i.DOWN,Rect2i(35,49,3,4))
		lap(Vector2i(58,48),Vector2i.DOWN,Rect2i(57,49,4,4))
		# Save on tomorrow's post. On reload the warden must be there,
		# and only the player moves, by one walkable tile on this bank.
		var here:=WARM if winter else COLD
		if not seek(here.x,here.y):break
		if not game._manual_save():report("save before season change");break
		db.regions.unova.maps[current]=Calendar.apply(raw,1 if winter else 4)
		game._restore_from_save()
		game._close_all_dialogs()
		if world.surfing or world.player_pos.distance_to(here)!=1. or not world._npc_at(here).has("winter_post"):
			report("occupied save at "+str(here)+" now "+str(world.player_pos));break
		resume()
		turns+=1
	db.regions.unova.maps[current]=raw
	if raw.has("drift_season") or not raw.npcs.any(func(n):return n.has("winter_post") and vec(n.at)==WARM):
		report("changed original map")

func run()->void:
	db=root.get_node("Data")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57])]
	world=game.world
	tour("bw")
	if issues.is_empty():tour("b2")
	Save.clear_test_slot()
	if reeds!=980 or swum!=180 or pools!=12 or corners!=56 or turns!=4 or guides!=4 or restores!=16:report("incomplete survey")
	print("UNOVA REEDS ", "PASS" if issues.is_empty() else "FAIL"," steps=",steps," waded=",reeds,
		" surf=",swum," pools=",pools," blocked=",corners," talks=",guides," switches=",turns," restores=",restores)
	quit(0 if issues.is_empty() else 1)
