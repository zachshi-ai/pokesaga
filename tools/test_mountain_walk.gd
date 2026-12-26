extends "res://tools/island_visit.gd"
## Take the entire mountain path in both directions. Then check the casts
## of the four campaigns separately, including the post-League altars.
var campaign
const Field=preload("res://core/emerald_field.gd")
const COURTS={
	"conflict":[12,8,785,12,37],"life":[11,7,786,11,34],
	"abundance":[9,8,787,17,35],"hope":[11,8,788,9,33]
}
var poses:=0
var altars:=0
var tablets:=0
var frames:=0
var retired:=0

func cycles()->void:
	var seen:={}
	for node in world.get_children():
		if not node is Field or node.is_queued_for_deletion():continue
		for i in 12:
			node._process(0.125)
			for sprite in node.animated:
				var f:String=sprite.texture.resource_path.get_file()
				for k in ["gulls_","rapids_5x5_","rapids_4x4_"]:
					if f.begins_with(k):seen.get_or_add(k,{})[f]=true
	for k in ["gulls_","rapids_5x5_","rapids_4x4_"]:
		if seen.get(k,{}).size()!=12:issue("cycle "+k+" "+str(seen.get(k,{}).size()))
		else:frames+=12

func hike()->void:
	enter("alola_1",{"a_started":true,"a_version":"sun","a_search_hala":true,"a_starter":722})
	if not through("iki",Vector2i.LEFT):return
	for home in ["iki_west_house","hala_house","iki_east_house","iki_south_house"]:
		var pos:Vector2i
		for w in world.map_data.warps:
			if w.to.map=="alola_"+home:pos=vec(w.at)+Vector2i.DOWN
		if not through(home,Vector2i.UP):return
		if not through("iki",Vector2i.DOWN):return
		if world.player_pos!=pos:issue("wrong doorstep "+home)
	if walk(Vector2i(13,16)):await photo("village")
	if not through("mahalo",Vector2i.UP):return
	if walk(Vector2i(19,10)):await photo("gate")
	if not through("mahalo_bridge",Vector2i.RIGHT):return
	for x in [22,25,36,42,49,56,63,71,78]:
		if not walk(Vector2i(x,32)):return
		await photo("ravine"+str(x))
		if x==42:cycles()
		if x==22 and walk(Vector2i(34,22)):await photo("first")
		if x==63:
			if walk(Vector2i(53,42)):await photo("second")
			if walk(Vector2i(59,59)):await photo("third")
			walk(Vector2i(67,36))
	if not through("conflict",Vector2i.RIGHT):return
	if not walk(Vector2i(12,10)):return
	if not through("mahalo_bridge",Vector2i.LEFT):return
	if not through("mahalo",Vector2i.LEFT):return
	if not through("iki",Vector2i.DOWN):return
	if not through("1",Vector2i.RIGHT):return

func scenes(v:String)->void:
	for k in ["iki","mahalo","mahalo_bridge","life","hope","conflict"]:
		var mid:String="alola_"+k
		var m:Dictionary=db.load_map("alola",mid)
		var prepare:={"a_version":v,"a_started":true}
		var page:Array=campaign.events_for(mid,prepare)
		for e in page:
			for other in page:prepare[other.id]=true
			for req in e.require:prepare[req]=true
			prepare[e.id]=false
			enter(mid,prepare)
			var marks:Array=m.get("alola_staging",{}).get(e.id,[[e.anchor,"down"]])
			if marks.size()!=1+e.get("guests",[]).size():issue("incomplete cast "+e.id)
			for i in marks.size():
				var id:String=e.id if not i else "%s_guest%d"%[e.id,i]
				var pose:Array=marks[i]
				var at:=vec(m.alola_anchors[pose[0]])
				if world._npc_at(at).get("facing","")!=pose[1]:issue("direction "+id)
				if speak(at,"role",id):poses+=1
			if v=="sun" and e.id in ["a_festival","a_olivia","a_bridge","a_hapu_chosen"]:
				if walk(vec(m.spawn)):await photo(str(e.id))
			world.taken[e.id]=true
			world.refresh_story_actors(world.taken)
			if world.npcs.any(func(n):return n.get("role","")==e.id):issue("actor stayed "+e.id)
			else:retired+=1

func court(k:String,v:String)->void:
	var a:Array=COURTS[k]
	var at:=Vector2i(a[0],a[1])
	var id:="tapu"+str(a[2])
	var flags:={"a_version":v,"a_started":true,"a_credits":false}
	enter("alola_"+k,flags)
	if world._npc_at(at).get("alola_side","")==id:issue("early guardian")
	flags.a_credits=true
	enter("alola_"+k,flags)
	if not walk(Vector2i(a[3],a[4]+1)):return
	world.step_interact()
	if world.last_obj.get("kind","")!="sign":issue("bad inscription "+str(world.last_obj))
	else:tablets+=1
	if speak(at,"alola_side",id):altars+=1
	if v=="sun" and walk(at+2*Vector2i.DOWN):await photo(k)

func run()->void:
	await begin("alola","sun")
	campaign=load("res://core/alola_campaign.gd")
	await hike()
	for v in ["sun","moon","ultra_sun","ultra_moon"]:
		await scenes(v)
		for k in COURTS:await court(k,v)
	if transitions!=16 or altars!=16 or tablets!=16 or retired<35 or poses<70 or frames!=36:issue("coverage")
	print("MOUNTAIN WALK ","PASS" if problems.is_empty() else "FAIL"," steps=",steps,
		" transitions=",transitions," roles=",poses," retired=",retired," altars=",altars,
		" tablets=",tablets," frames=",frames," issues=",problems.size())
	await done()
