extends "res://tools/field_visit.gd"
## A blocked urban basin may border a fully navigable sea on the same map.
const CLOSED={
	"galar_hammerlocke":[2,21],"galar_motostoke":[20,31],"galar_wyndon":[26,17],
	"galar_circhester":[13,15],"alola_malie":[22,6],"alola_heahea":[74,14],
	"alola_konikoni":[22,47],"alola_hano":[25,12],"alola_royal":[44,33],
	"alola_po":[34,64],"alola_aether_conservation":[4,30],
	"alola_poni_wormhole":[39,22],"alola_altar":[83,51],"alola_moone":[83,51]}
const OPEN={
	"galar_outskirts":[12,8],"armor_desert":[18,8],"armor_courageous":[27,16],
	"galar_weald_altar":[6,7],"alola_16":[7,17],"alola_malie":[13,37],
	"alola_heahea":[74,28],"alola_konikoni":[34,5],"alola_hano":[25,3],"alola_royal":[61,66]}
var barred:=0
var launched:=0
var baths:=0
var f:={"g_water_bike":true,"g_started":true,"g_version":"sword","g_hero_bath":false,
	"g_starter":810,"dlc_pass":true}

func shore(mid:String,at:Vector2i,open:bool)->void:
	enter(mid,f)
	for d in DIR:
		var spot:Vector2i=at-d
		if not travel.has(spot) or world.is_water(spot) or not world.warp_at(spot).is_empty():continue
		if not walk(spot):return
		if mid.begins_with("alola_"):world.surfing=true
		else:world.bike=true
		world.facing=DIR[d]
		world.finish_walk()
		if world.is_water(at)!=open:issue("shore "+str(at))
		var moved:bool=world.step(d)
		if moved:world.tick_walk(1.);steps+=1
		if moved!=open:issue("cross "+str([spot,d,open]))
		elif moved:
			launched+=1
			if not world.surfing:issue("walked on water")
		else:barred+=1
		world.surfing=false
		world.bike=false
		return
	issue("no bank "+str(at))

func run()->void:
	await begin("galar")
	game.save_data.party=[load("res://core/party.gd").make(9,52,[57,33])]
	game._give_bag_item("洛托姆自行车","key")
	for k in CLOSED:shore(k,vec(CLOSED[k]),false)
	for k in OPEN:shore(k,vec(OPEN[k]),true)
	for x in [13,14,15]:
		enter("galar_circhester",f)
		if not walk(Vector2i(x,16)):break
		var mon:Dictionary=game.save_data.party[0]
		mon.hp=1
		mon.pp[0]=0
		mon.status="psn"
		if x==13:await photo("warm")
		game._on_action()
		await process_frame
		if x==14:await photo("offer")
		if not choose("继续赶路"):break
		await process_frame
		if mon.hp!=1 or mon.pp[0]!=0 or not mon.has("status"):issue("cancelled")
		game._on_action()
		await process_frame
		if not choose("歇一会儿"):break
		await process_frame
		game._close_all_dialogs()
		game._restore_from_save()
		mon=game.save_data.party[0]
		if mon.hp!=mon.max_hp or mon.pp[0]==0 or mon.has("status"):issue("not healed")
		if world.taken.get("g_hero_bath",false):issue("skipped story")
		if world.player_pos!=Vector2i(x,16) or world.surfing:issue("wrong save")
		baths+=1
	if baths!=3 or barred!=CLOSED.size() or launched!=OPEN.size():issue("coverage")
	print("BATHS ","PASS" if problems.is_empty() else "FAIL"," blocked=",barred," open=",launched,
		" rests=",baths," steps=",steps," errors=",problems.size())
	await done()
