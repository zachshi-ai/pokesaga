extends "res://tools/field_visit.gd"
## Walk each clear file, including both approaches, in the live field.
## First leg at walking speed, return holding B. No teleport on a span.
var lanes:=0
var ends:=0
var crossings:=0
var rails:=0
var maps:=0
var tags:={}

func inspect_span(row:Array,reserved:Dictionary)->void:
	var direction:=Vector2i.DOWN if int(row[3]) else Vector2i.RIGHT
	var side:=Vector2i(direction.y,direction.x)
	var origin:=vec(row)
	var n:=int(row[2])-(origin.x if direction.x else origin.y)
	var clear:=0
	var start:=0
	var finish:=0
	var shown:=false
	var routes:={}
	for offset in range(-1,2):
		var a:=origin+side*offset
		var free:=true
		for j in range(n+1):
			var pt:=a+direction*j
			if world.is_water(pt) or world.object_at(pt).get("kind","hidden")!="hidden" or not world.warp_at(pt).is_empty():
				issue("obstruction on deck "+str(pt))
			if reserved.has(pt):free=false
			elif not travel.has(pt):issue("deck inaccessible "+str(pt))
		if not free:continue
		routes[offset]=a
		clear+=1
	for edge in [-1,1]:
		var count:=0
		for offset in range(-1,2):
			var outer:Vector2i=origin+direction*(-1 if edge<0 else n+1)+side*offset
			if not reserved.has(outer) and travel.has(outer) and not world.is_water(outer):
				count+=1
		if count<2:issue("blocked bank "+str([row,edge,count]))
		ends+=1
	if clear<2:issue("single file "+str(row));return
	for offset in [0,-1,1]:
		if not routes.has(offset):continue
		var a:Vector2i=routes[offset]
		var b:=a+direction*n
		if travel.has(a-direction) and not reserved.has(a-direction) and not world.is_water(a-direction):
			a-=direction
			start+=1
		if travel.has(b+direction) and not reserved.has(b+direction) and not world.is_water(b+direction):
			b+=direction
			finish+=1
		world.running=false
		if not walk(a):return
		for reverse in [false,true]:
			world.running=reverse
			var to:Vector2i=a if reverse else b
			var arrow:Vector2i=-direction if reverse else direction
			for j in range(absi(b.x-a.x)+absi(b.y-a.y)):
				var at:Vector2i=world.player_pos
				if at==to:break
				if j==(n>>1) and not reverse:
					for border in [-1,1]:
						if offset*border!=1:continue
						var rail:Vector2i=at+border*side
						if not reserved.has(rail) and world.is_blocked(rail) and not world.is_water(rail):
							if world.step(side*border):issue("through railing "+str(rail));return
							rails+=1
					if not shown and not tags.has(current):
						tags[current]=true
						await photo(current)
						shown=true
				if not world.step(arrow):issue("snag "+str(at));return
				world.tick_walk(1.)
				steps+=1
				if world.player_pos!=at+arrow or not passage.is_empty() or world.surfing or world.is_water(world.player_pos):
					issue("fell off "+str(at));return
			if world.player_pos!=to:issue("drift")
		lanes+=1
	if not start or not finish:issue("no through walk "+str(row))
	crossings+=1

func find_items()->void:
	for id in ["6","malie_garden","17"]:
		var at:Vector2i={"6":Vector2i(14,64),"malie_garden":Vector2i(28,63),"17":Vector2i(26,52)}[id]
		enter("alola_"+id,{"a_started":true,"a_version":"ultra_sun","a_starter":722})
		var thing:Dictionary=world.object_at(at)
		if thing.is_empty() or thing.kind!=("item" if id=="17" else "hidden"):
			issue("lost find "+str(at));continue
		for dir in DIR:
			var spot:Vector2i=at-dir
			if not travel.has(spot):continue
			if not walk(spot):return
			world.facing=DIR[dir]
			await photo("find_"+id)
			var before:int=game._bag_count(thing.name)
			game._on_action()
			if game._bag_count(thing.name)<=before or not world.object_at(at).is_empty():
				issue("unavailable "+str(thing.name))
			game._close_all_dialogs()
			break
		if id=="17" and not game._flags().get("a_ultra_pick_8_29_49",false):issue("old key")
		enter("alola_"+id,{})
		if not world.object_at(at).is_empty():issue("duplicate")
	enter("alola_17",{"a_version":"moon","a_ultra_pick_8_29_49":false,"alola_17:29,49":false})
	if not world.object_at(Vector2i(26,52)).is_empty():issue("leaked across editions")

func run()->void:
	await begin("galar")
	for region in ["galar","armor","crown","alola"]:
		for mid in db.load_region(region).map_ids:
			var m:Dictionary=db.load_map(region,mid)
			if not m.has("bridges"):continue
			enter(mid,{"a_started":true,"a_version":"ultra_sun","a_starter":722})
			var reserved:={}
			for spot in m.street_actors:reserved[vec(spot)]=true
			for actor in m.npcs:reserved[vec(actor.at)]=true
			maps+=1
			for row in m.bridges:await inspect_span(row,reserved)
	await find_items()
	if maps<36 or crossings<79 or ends!=crossings*2 or lanes<2*crossings or rails<75:issue("coverage")
	print("BOARDWALKS ","PASS" if problems.is_empty() else "FAIL"," maps=",maps," spans=",crossings,
		" landings=",ends," lanes=",lanes," rails=",rails," steps=",steps," issues=",problems.size())
	await done()
