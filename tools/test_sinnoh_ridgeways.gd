extends "res://tools/test_sinnoh_solar.gd"
## Ordinary foot travel, water and dry underpasses. Enter from both
## banks, try to leave through each rail, save at the very same column
## on either level. The save restore and stride use the game shell.
var spans:=0
var paired:=0
var piers:=0
var estuaries:=0
var fords:=0
var openings:=0
const FIELDS:=["205","207","208","211","route_210_north","215","216","225"]

func state(pt:Vector2i,low:bool,wet:bool)->void:
	span_check(low,pt)
	if world.surfing!=wet or world.is_water(pt)!=wet:report("water at "+str(pt)+" low="+str(low)+" want="+str(wet)+" surf="+str(world.surfing))
	if wet:ocean+=1
	if low and not world.open_arch().has_point(pt*16+Vector2i(8,8)):report("wrong tunnel")

func opening(a:Array)->void:
	var area:=Rect2i(int(a[0]),int(a[2]),int(a[1])-int(a[0])+1,int(a[3])-int(a[2])+1)
	var saved:={}
	var seen:={}
	for low in [true,false]:
		if not issues.is_empty():return
		var across:bool=bool(a[4])==low
		var width:int=area.size.y if across else area.size.x
		var length:int=area.size.x if across else area.size.y
		var f:Vector2i=R if across else D
		var lateral:Vector2i=D if across else R
		for j in width:
			var source:=area.position+j*lateral-f
			var dest:=source+f*(length+1)
			for d in [f,-f]:
				var start:=source if d==f else dest
				if world.blocked_by_terrain(start) or not world._npc_at(start).is_empty():continue
				world.warp_to(start)
				world.surfing=world.is_water(start)
				if not world.surfing and world.is_blocked(start):continue
				if world.is_waterfall(start):continue
				var wet:bool=world.surfing
				if wet and not low:report("damp bridge "+str(start));return
				for n in range(1,length+1):
					var p:Vector2i=start+d*n
					if not world.step(d):report("no entry from "+str(world.player_pos)+" to "+str(p));return
					world.tick_walk(1.)
					steps+=1
					state(p,low,wet)
					if not issues.is_empty():return
					if not saved.has([low,wet]):
						if not game._persist():report("no save");return
						game._restore_from_save()
						game._close_all_dialogs()
						world.finish_walk()
						state(p,low,wet)
						saves+=1
						saved[[low,wet]]=true
					for side in [lateral,-lateral]:
						if area.has_point(p+side):continue
						if world.can_step(side) or world.step(side):report("changed floor at "+str(p)+" dir "+str(side));return
						fences+=1
				seen[low]=true
				if world.can_step(d):
					if not world.step(d):report("failed departure")
					world.tick_walk(1.)
					steps+=1
					if world.player_pos!=start+d*(length+1) or world.surfing!=wet:report("wrong bank "+str(start))
					stacks+=1
	if not seen.has(true) or not seen.has(false):report("unvisited "+str(a))
	openings+=1

func railings()->void:
	for span in world.overpass.planks:
		var l:=int(span[0])
		var t:=int(span[1])
		var r:=int(span[2])
		var b:=int(span[3])
		var horizontal:=r-l>b-t
		var side:=D if horizontal else R
		var along:=R if horizontal else D
		for f in [side,-side]:
			var begin:=Vector2i(l,t) if f==-side else (Vector2i(l,b) if horizontal else Vector2i(r,t))
			for n in range(maxi(r-l,b-t)+1):
				var p:Vector2i=begin+n*along
				if world.elevation_at(p)==15:continue
				if current=="sinnoh_215" and p==Vector2i(37,7) and f==L:continue
				world.warp_to(p)
				world.surfing=false
				if world.can_step(f) or world.step(f):report("jumped rail "+str(p)+" "+str(f));return
				piers+=1
		spans+=1

func valley()->void:
	if not issues.is_empty():return
	load_start("211",28,20)
	if not approach(27,16):return
	world.facing="up"
	if world.can_step(U) or world.object_at(Vector2i(27,15)).get("kind")!="rock":report("shortcut to jetty");return
	game._on_action()
	game._close_all_dialogs()
	if not world.can_step(U):report("smash unavailable");return
	if not approach(16,16):return
	world.facing="right"
	world.toggle_surf()
	if not world.walking or not world.surfing:report("no launch at the slip");return
	world.tick_walk(1.)
	var full:=road()
	full.fill(255)
	for c in [Vector2i(17,2),Vector2i(18,30),Vector2i(18,16),Vector2i(16,16)]:
		if not go(c,full,true):return
		estuaries+=1
	if world.surfing:report("slip did not dismount")
	if not approach(16,22):return
	if world._npc_at(Vector2i(16,23)).get("local_id","")!="LOCALID_ITEM_TM12":report("object under south span missing")
	else:
		take(16,22,D,"TM12")
		fords+=1

func run()->void:
	db=root.get_node("Data")
	Side=load("res://core/sinnoh_side.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"sinnoh")
	game._close_all_dialogs()
	world=game.world
	era="sinnoh"
	world.taken=game._flags()
	game._flags().s_started=true
	var members:=load("res://core/party.gd")
	game.save_data.js_repel=1000
	game.save_data.party=members.compact([members.make(392,82,[53,249,70,431]),members.make(395,79,[57,127,432])])
	game._flags().merge({"s_mine":true,"s_poketch":true,"s_coronet_cyrus":true,"s_fantina_ready":true},true)
	game._flags().merge(load("res://core/platinum_door_audit.gd").completed_field(),true)
	for name in FIELDS:
		if not issues.is_empty():break
		current="sinnoh_"+name
		world.load_map(db.load_map(era,current))
		world.refresh_story_actors(game._flags())
		if not world.overpass.has("planks"):report("missing spans");break
		railings()
		for a in world.overpass.arches:
			if not issues.is_empty():break
			opening(a)
			await process_frame
	valley()
	if issues.is_empty() and (spans!=23 or openings!=26 or ocean==0):report("missing route")
	print("SINNOH RIDGEWAYS %s bridges=%d arches=%d through=%d layers=%d water=%d sides=%d rails=%d saves=%d river=%d objects=%d steps=%d failures=%d"%["PASS" if issues.is_empty() else "FAIL",spans,openings,stacks,checks,ocean,fences,piers,saves,estuaries,fords,steps,issues.size()])
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
