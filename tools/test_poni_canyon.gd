extends "res://tools/island_route.gd"
## Follow the two different versions at the fork. Visit the optional
## shelves on the way back. Test pre-upgrade and newly saved positions.
var recovered:=0
var crossings:=0
var loaded:=0
var animation:=0
const Field=preload("res://core/emerald_field.gd")

func old(mid:String,expected:String)->void:
	if plot.old_road_landing("alola_"+mid,world.taken)!="alola_"+expected:
		issue("old landing "+mid+" -> "+expected)
	else:recovered+=1

func cycle(prefix:String,count:int)->void:
	var seen:={}
	for f in world.get_children():
		if not f is Field or f.is_queued_for_deletion():continue
		for i in 12:
			f._process(0.125)
			for n in f.animated:
				var name:String=n.texture.resource_path.get_file()
				if name.begins_with(prefix):seen[name]=true
	if seen.size()!=count:issue("animation "+str([prefix,seen.size()]))
	else:animation+=seen.size()

func wind(reverse:bool)->void:
	for y in [28,29,30]:
		var left:bool=reverse!=(y==29)
		var a:=39 if left else 20
		if not walk(Vector2i(a,y)):return
		for i in 19:
			var pos:=Vector2i(a+(-1 if left else 1)*(i+1),y)
			var n:=steps
			if not walk(pos):return
			if steps!=n+1:issue("bridge detour "+str(pos));return
			if y==29 and pos.x in [23,30,36] and not reverse and world.taken.a_version=="sun":
				await photo("up"+str(pos.x))
				if pos.x==30:
					cycle("poni_pennant_",12)
					cycle("rapids_5x5_",12)
					cycle("rapids_4x4_",12)
		crossings+=1
	var p:Vector2i=world.player_pos
	if not game._persist():issue("save");return
	game._restore_from_save()
	if world.map_data.id!=current or world.player_pos!=p:issue("reopen")
	else:loaded+=1
	travel=flood(PackedByteArray(),{})

func itinerary(v:String)->void:
	game._flags().clear()
	enter("alola_ancient_path",{"a_version":v,"a_started":true,"a_starter":722,"a_flute1":true,"a_flute2":true,
		"a_seafolk":true,"a_machamp":true,"a_hapu_chosen":true,"a_skull_apology":true})
	if not through("canyon",Vector2i.UP):return
	old("canyon_174","canyon")
	old("canyon_172","canyon")
	check_gate("canyon_171",true)
	if v.begins_with("ultra"):
		if not await encounter("a_recon_canyon"):return
	else:
		if not await encounter("a_hapu","sun"):return
		check_gate("canyon_171",true)
		if not await encounter("a_mina_gift","sun"):return
	check_gate("canyon_171",false)
	old("canyon_171","canyon_171")
	old("canyon_174","canyon_172")
	if not walk(Vector2i(80,90)):return
	if v=="moon":await photo("lower")
	if not through("canyon_171",Vector2i.UP):return
	if not walk(Vector2i(73,103)):return
	if v=="sun":
		await photo("spring")
		cycle("beacon_",6)
	if not walk(Vector2i(73,94)):return
	if not through("canyon_172",Vector2i.UP):return
	check_gate("canyon_173",true)
	if not await encounter("a_dragon_guard0"):return
	check_gate("canyon_173",false)
	old("canyon_174","canyon_174")
	if not through("canyon_173",Vector2i.UP):return
	if not through("canyon_174",Vector2i.UP):return
	await wind(false)
	check_gate("canyon_175",true)
	if not await encounter("a_dragon_guard1"):return
	check_gate("canyon_175",false)
	if not through("canyon_175",Vector2i.UP):return
	var where:="altar" if v.ends_with("sun") else "moone"
	check_gate(where,true)
	if not await encounter("a_dragon"):return
	check_gate(where,false)
	if not through("canyon_174",Vector2i.DOWN):return
	await wind(true)
	if not through("canyon_173",Vector2i.DOWN):return
	if not walk(Vector2i(14,20)):return
	if v=="moon":await photo("ledge")
	if not through("canyon_172",Vector2i.DOWN):return
	if not through("canyon_171",Vector2i.DOWN):return
	if not walk(Vector2i(66,31)):return
	if v=="moon":await photo("copper")
	if not walk(Vector2i(50,60)):return
	if not through("canyon",Vector2i.DOWN):return
	if not walk(Vector2i(99,56)):return
	if v=="moon":await photo("upper")
	if not through("ancient_path",Vector2i.DOWN):return

func run()->void:
	await begin("alola","sun")
	game.save_data.party=[load("res://core/party.gd").make(722,51,[33])]
	for v in ["sun","moon","ultra_sun","ultra_moon"]:await itinerary(v)
	if transitions!=48 or retired!=18 or crossings!=24 or recovered!=20 or locks!=34 or loaded!=8 or animation!=42:issue("coverage")
	print("PONI CANYON ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," trips=",transitions," legacy=",recovered,
		" locks=",locks," retired=",retired," actors=",cast_count," bridge=",crossings," saved=",loaded," frames=",animation,
		" issues=",problems.size())
	await done()
