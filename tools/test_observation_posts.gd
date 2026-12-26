extends "res://tools/island_visit.gd"
## Traverse annexes using Boot's regional landing and story checks. A run
## button may remain held across a doorway. Its direction must not carry.
var plot
const Field=preload("res://core/emerald_field.gd")
const Grid=preload("res://core/city_grid.gd")
const LIGHT:="alola_pass_ultra_megalopolis"
const DOCK:="alola_pass_aether_dock"
var loads:=0
var flash:=0
var grids:=0
var barriers:=0
var former:=0
var clues:=0
var prize:=0

func cross(destination:String,d:Vector2i,actually:="")->bool:
	if actually.is_empty():actually=destination
	for w in world.map_data.warps:
		if w.to.map!=destination or w.get("lane",false):continue
		var at:=vec(w.at)
		var expected:=vec(plot.light_bridge(world.map_data,w.to,game._flags()).at)
		if not walk(at-d):return false
		game.held_dir=DIR[d]
		game.run_held=true
		world.running=true
		if not world.step(d):issue("closed "+destination);return false
		world.tick_walk(1.)
		steps+=1
		if passage.get("map","")!=destination:issue("wrong crossing "+destination);return false
		game._on_warp_ready(passage)
		passage={}
		game.run_held=false
		world.running=false
		world.finish_walk()
		if world.map_data.id!=actually or world.player_pos!=expected or not game.held_dir.is_empty() or world.is_blocked(expected):
			issue("landing "+str([destination,actually,expected,world.map_data.id,world.player_pos,game.held_dir,game._last_dialog_lines()]))
			return false
		current=actually
		travel=flood(PackedByteArray(),{})
		transitions+=1
		return true
	issue("missing warp "+destination)
	return false

func same_save()->bool:
	var pos:Vector2i=world.player_pos
	if not game._persist():issue("save");return false
	game._restore_from_save()
	if world.player_pos!=pos or world.map_data.id!=current:issue("restored "+str([world.map_data.id,pos,world.player_pos]));return false
	travel=flood(PackedByteArray(),{})
	loads+=1
	return true

func read_at(name:String,line:="")->bool:
	for o in world.map_data.objects:
		if o.get("relay","")!=name:continue
		var pos:=vec(o.at)
		for d in DIR:
			if not travel.has(pos-d):continue
			if not walk(pos-d):return false
			world.facing=DIR[d]
			world.finish_walk()
			game._on_action()
			if not line.is_empty():
				var lines:=str(game._last_dialog_lines())
				if not lines.contains(line):issue("missing clue "+str([name,line,lines]));return false
				game._close_all_dialogs()
			elif game.panel_open<1:issue("no choices");return false
			clues+=1
			return true
	issue("missing "+name)
	return false

func view(tag:String)->void:
	if game._flags().a_version=="ultra_sun":await photo(tag)

func lights(on:bool,tag:String)->void:
	for j in 8:await process_frame
	for node in world.get_children():
		if not node is Field or node.is_queued_for_deletion():continue
		for lamp in node.get_children():
			if not lamp is Grid:continue
			if lamp.powered!=on or lamp.lines.is_empty():issue("power "+tag);return
			await view(tag)
			grids+=1
			return
	issue("no current "+tag)

func receiver(tag:String,hits:int)->bool:
	if not read_at(tag,"闪了%d次"%hits):return false
	if int(game._flags().atlas_relay_readings.get(tag,0))!=hits:issue("record "+tag);return false
	for node in world.get_children():
		if not node is Field or node.is_queued_for_deletion():continue
		for key in node.cycles:
			if not key.contains("receiver_"):continue
			var frames:Array=node.cycles[key]
			if frames.size()!=26:issue("phase");return false
			var n:=0
			for i in frames.size():
				if frames[i].resource_path.ends_with("_1.png") and not frames[i-1].resource_path.ends_with("_1.png"):n+=1
			if n!=hits:issue("lamp "+str(n));return false
			flash+=n
			await view(current)
			return true
	issue("no receiver")
	return false


func expedition(v:String)->void:
	var sun:=v.ends_with("sun")
	var home:="alola_altar" if sun else "alola_moone"
	var start:={"a_started":true,"a_version":v,"a_starter":722}
	for link in [["aether_dock",DOCK,"alola_hano","a_aether_invite"],
			["ultra_megalopolis",LIGHT,home,"a_wormhole"],["hoenn_pacifidlog","alola_pass_hoenn_pacifidlog","alola_seafolk","a_flute1"]]:
		var origin:={"id":link[0]}
		var target:={"map":link[1]}
		var f:=start.duplicate()
		if plot.known_return(origin,target,f):issue("unknown shore")
		f["a_visited_"+link[2]]=true
		for flag in [link[3],"a_dragon"]:f[flag]=true
		if not plot.known_return(origin,target,f):issue("missed shore")
		if plot.known_return({"id":"other"},target,f):issue("invalid transit")
		barriers+=3
		start.merge(f,true)
	game._flags().clear()
	enter("aether_dock",start)
	if not cross(DOCK,Vector2i.LEFT):return
	await view("causeway")
	if not cross("aether_dock",Vector2i.LEFT):return
	if not cross("aether_lobby",Vector2i.UP):return
	if not cross("aether_lab",Vector2i.LEFT):return
	if not walk(Vector2i(8,8)):return
	await view("lab")
	if not same_save():return
	if not cross("aether_lobby",Vector2i.UP):return
	if not cross("aether_conservation",Vector2i.UP):return
	if not walk(Vector2i(23,17)):return
	for tile in [Vector2i(19,20),Vector2i(20,19),Vector2i(28,19)]:
		if not world.is_blocked(tile) or world.is_water(tile):issue("walk through pond "+str(tile))
	await view("pool")
	if not cross("aether_mansion",Vector2i.UP):return
	await view("books")
	if not cross("aether_conservation",Vector2i.DOWN):return
	if not walk(Vector2i(10,12)):return
	await view("pavilion")
	if not cross("aether_lobby",Vector2i.UP):return
	if not cross("aether_dock",Vector2i.DOWN):return
	await view("pier")
	if not same_save():return
	enter("alola_pass_hoenn_pacifidlog",start)
	if not walk(Vector2i(12,13)):return
	await view("sandbar")
	enter("ultra_megalopolis",start)
	if not cross(LIGHT,Vector2i.RIGHT):return
	if not walk(Vector2i(16,16)):return
	await view("skybridge")
	if not cross("ultra_megalopolis",Vector2i.UP):return
	if not read_at("guide","接收器"):return
	await lights(false,"array")
	if not cross("ultra_tower",Vector2i.UP):return
	if not cross("ultra_plant",Vector2i.UP):return
	if not read_at("board","还要调查"):return
	if not cross("ultra_tower",Vector2i.DOWN):return
	if not cross("ultra_desert",Vector2i.DOWN):return
	if not await receiver("沙漠",3):return
	if not same_save():return
	if not cross("ultra_crater",Vector2i.LEFT):return
	if not await receiver("峡谷",1):return
	if not cross("ultra_desert",Vector2i.RIGHT):return
	if not cross("ultra_tower",Vector2i.UP):return
	if not read_at("guide","还要调查森林"):return
	if not cross("ultra_forest",Vector2i.DOWN):return
	if not await receiver("森林",2):return
	if not cross("ultra_tower",Vector2i.UP):return
	await lights(false,"dormant")
	if not cross("ultra_plant",Vector2i.UP):return
	var before:int=game._bag_count("雷之石")
	if not read_at("board"):return
	if not choose("峡谷　·　闪灯1次"):return
	game._on_back()
	if game.panel_open or game._flags().get("atlas_relay_online",false):issue("cancel");return
	if not read_at("board") or not choose("沙漠　·　闪灯3次"):return
	if not str(game._last_dialog_lines()).contains("不匹配"):issue("mismatch");return
	game._close_all_dialogs()
	if game._bag_count("雷之石")!=before:issue("early reward");return
	if not read_at("board"):return
	await view("choices")
	for name in ["峡谷　·　闪灯1次","森林　·　闪灯2次","沙漠　·　闪灯3次"]:
		if not choose(name):return
	if not str(game._last_dialog_lines()).contains("雷之石"):issue("no gift");return
	game._close_all_dialogs()
	if not same_save():return
	if not read_at("board","正常工作"):return
	if game._bag_count("雷之石")!=before+1 or game._flags().get("a_ultra_necrozma",false):issue("gift or chapter");return
	prize+=1
	await lights(true,"power")
	if not cross("ultra_tower",Vector2i.DOWN):return
	if not walk(Vector2i(19,14)):return
	await lights(true,"online")
	if not cross("ultra_megalopolis",Vector2i.LEFT):return
	await lights(true,"street")
	if not cross(LIGHT,Vector2i.RIGHT):return
	if not cross("alola_moone" if sun else "alola_altar",Vector2i.LEFT,home):return

func old_saves()->void:
	for rid in ["alola","aether","ultra"]:
		for mid in db.load_region(rid).map_ids:
			if rid=="alola" and not mid.begins_with("alola_pass_"):continue
			enter(mid,{})
			for pair in world.map_data.street_relocations:
				if world.street_landing(vec(pair[0]),false)!=vec(pair[1]):issue("wrong prior landing "+str(pair));return
				former+=1

func run()->void:
	await begin("alola","ultra_sun")
	plot=load("res://core/alola_campaign.gd")
	old_saves()
	for version in ["ultra_sun","moon"]:
		await expedition(version)
		if problems:break
	if loads!=8 or grids!=10 or flash!=12 or prize!=2 or transitions<50 or former<37:issue("coverage")
	print("OBSERVATORIES ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," trips=",transitions,
		" old=",former," loads=",loads," readings=",clues," pulses=",flash," grids=",grids," awards=",prize," gates=",barriers)
	await done()
