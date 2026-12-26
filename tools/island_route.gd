extends "res://tools/island_visit.gd"
## Walk the current route with actor flags applied in order. Battles and item
## rewards are exercised separately by the new-game journeys.
var plot
var cast_count:=0
var retired:=0
var locks:=0

func begin(region:String,version:="sun")->void:
	plot=load("res://core/alola_campaign.gd")
	await super.begin(region,version)

func check_gate(place:String,closed:bool)->void:
	var msg:String=plot.gate({"map":"alola_"+place},world.taken,world.map_data)
	if msg.is_empty()==closed:issue("gate "+place+" "+msg)
	else:locks+=1

func encounter(id:String,snapshot:="ultra_sun")->bool:
	var m:Dictionary=world.map_data
	var event:Dictionary
	for e in plot.events_for(current,world.taken):
		if e.id==id and plot.active(e,world.taken):event=e
	if event.is_empty():issue("out of order "+id);return false
	var people:Array=[event.who]+event.get("guests",[])
	var marks:Array=m.get("alola_staging",{}).get(id,[[event.anchor,"down"]])
	if marks.size()!=people.size():issue("partial cast "+id);return false
	for i in people.size():
		var role:=id if i==0 else "%s_guest%d"%[id,i]
		var spot:=vec(m.alola_anchors[marks[i][0]])
		var npc:Dictionary=world._npc_at(spot)
		if npc.get("name","")!=people[i] or npc.get("facing","")!=marks[i][1]:
			issue("wrong actor or facing "+role+" "+str(spot));return false
		if not speak(spot,"role",role):return false
		if i==0 and world.taken.a_version==snapshot:await photo(id)
		cast_count+=1
	world.taken[id]=true
	world.refresh_story_actors(world.taken)
	for n in world.npcs:
		var role:String=n.get("role","")
		if role==id or role.begins_with(id+"_guest"):issue("still present "+role);return false
	retired+=1
	travel=flood(PackedByteArray(),{})
	return true
