extends "res://tools/test_unova_stations.gd"
## Each visit starts outside. Walk the connected platform, board every
## outbound ride and reverse it. No placement at intermediate stations.
var used_rides:={}
var observed_rides:={}
var foremen_seen:={}
var podium:=""
var tick_samples:=0
var medals:=0
var grabs:=0

func island()->Dictionary:
	var start:Vector2i=world.player_pos
	var area:={start:true}
	var queue:Array[Vector2i]=[start]
	var i:=0
	while i<queue.size():
		var pt:Vector2i=queue[i]
		i+=1
		world.player_pos=pt
		for d in DIR:
			var q:Vector2i=pt+d
			if area.has(q) or not world.warp_at(q).is_empty() or not world._warp_from(pt,d).is_empty():continue
			if not world.can_step(d) or world.hop_wanted(d):continue
			area[q]=true
			queue.append(q)
	world.player_pos=start
	if not world.warp_at(start).is_empty():area.erase(start)
	return area

func boarding_square(pt:Vector2i,area:Dictionary)->Vector2i:
	for d in DIR:
		if area.has(pt-d):return pt-d
	return Vector2i(-1,-1)

func jump_to(here:Vector2i,dist:Vector2i,kind:String)->void:
	var from:=boarding_square(here,island())
	if from.x<0:report("trapped on "+str(world.player_pos)+" for "+str(here));return
	if not seek(from.x,from.y):return
	if not world.step(here-from):report("cannot board");return
	world.tick_walk(1.)
	if not game._escort_active:report("no ride "+str(here));return
	if kind=="lily" and not world.get_children().any(func(leaf):return leaf.get_script()==preload("res://core/unova_funfair.gd") and leaf.mode=="lily" and leaf.z_index<world._player_shadow.z_index):
		report("pad above rider");return
	var elapsed:=0
	var high:=0.
	var moved:=false
	while game._escort_active and elapsed<200:
		await process_frame
		elapsed+=1
		high=maxf(high,world.jump_lift)
		if world.render_pos.distance_to(Vector2(here))>.3 and world.render_pos.distance_to(Vector2(dist))>.3:
			moved=true
			if not observed_rides.has(kind):
				observed_rides[kind]=true
				await photo(kind)
	if not moved or elapsed<4 or game._escort_active or world.player_pos!=dist or world.walking or game.panel_open>0:
		report("bad landing "+str([here,dist,world.player_pos,elapsed]));return
	if kind=="cannon" and high<25.:report("low shot");return
	if world.surfing or world.jump_lift!=0.:report("bad footing");return
	tick_samples+=elapsed
	trips+=1

func tour_floor()->void:
	if not issues.is_empty():return
	var area:=island()
	if area.is_empty():report("no exit from "+str(world.player_pos));return
	for who in world.npcs:
		var tile:=boarding_square(vec(who.at),area)
		if tile.x<0:continue
		if who.get("role","")==podium and not observed_rides.has(podium):
			if not seek(tile.x,tile.y):return
			await photo(podium)
			observed_rides[podium]=true
			medals+=1
			resume()
		var id:String=who.get("unova_trainer","")
		if current=="unova_bw_gym_driftveil" and id!="":
			if not seek(tile.x,tile.y):return
			foremen_seen[id]=true
	for obj in world.objects:
		if not obj.has("unova_item") or game._flags().has(obj.flag) or not area.has(vec(obj.at)):continue
		var label:String=load("res://core/unova_side.gd").item_name(str(obj.unova_item))
		var old:int=game._bag_count(label)
		if not seek(obj.at[0],obj.at[1]):return
		act("up")
		if game._bag_count(label)!=old+1 or not game._flags().get(obj.flag,false):report("missing "+label);return
		grabs+=1
		resume()
	for row in world.map_data.get("unova_mechanisms",[]):
		if not issues.is_empty():return
		var key:=current+"-"+str(row.index)
		if used_rides.has(key):continue
		var a:=vec(row.from)
		var b:=vec(row.to)
		if boarding_square(a,area).x<0:
			if boarding_square(b,area).x<0:continue
			a=vec(row.to);b=vec(row.from)
		used_rides[key]=true
		await jump_to(a,b,row.kind)
		if not issues.is_empty():return
		await tour_floor()
		if not issues.is_empty():return
		await jump_to(b,a,row.kind)

func platform_halls(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":late,"u1_starter":495,
		"u1_bridge":true,"u1_light_stone":true,"u2_charles":late,"u2_frigate_port":late,
		"u1_release":true,"u1_tower":true,"u1_dragons":true,"u2_started":late,"u2_starter":501,
		"u2_rood":late,"u2_professor":late,"u2_zinzolin":late,"u2_shadow":late,"u2_marlon":late},true)
	Engine.time_scale=2.
	for district in [["driftveil",52,17,5],["mistralton",14,13,6],["opelucid",21,17,7 if late else 8],["humilau",15,45,8]]:
		if not issues.is_empty():return
		if not late and district[0]=="humilau":continue
		var city:String=district[0]
		podium=("u2_badge_" if late else "u1_badge_")+str(district[3])
		var gym:=era+"_gym_"+city
		load_walk(city,Vector2i(district[1],district[2]))
		match city:
			"driftveil":
				leave(U,zone(98),6,14)
				read_at(2,3,"up")
				pass_at(7,5,U,gym,11 if late else 15,87 if late else 26)
			"mistralton":leave(U,gym,10 if late else 14,49 if late else 39)
			"opelucid":leave(U,gym,22 if late else 31,54)
			"humilau":leave(U,gym,15,74)
		if not issues.is_empty():return
		game.toast.hide()
		game._refresh_hud()
		await photo(city)
		if not late and city=="opelucid":
			seek(31,51)
			postpone(U)
			if world.player_pos.y<49:report("skipped to balcony");return
		await tour_floor()
		if not observed_rides.has(podium):report("leader on unreachable platform "+str(world.npcs.map(func(n):return [n.at,n.get("role","")])));return
		match city:
			"driftveil":
				pass_at(11 if late else 15,87 if late else 26,D,98,7,5)
				pass_at(7,14,D,city,52,17)
				progress(podium)
			"mistralton":pass_at(11 if late else 15,49 if late else 39,D,city,14,13)
			"opelucid":
				if not late:
					pass_at(32,6,U,gym,31,51)
					game._flags()[podium]=true
					world.refresh_story_actors(game._flags())
					person(32,7,podium)
					pass_at(31,51,U,gym,32,6)
					pass_at(32,6,U,gym,31,51)
				pass_at(23 if late else 32,54,D,city,21,17)
			"humilau":pass_at(16,74,D,city,15,45)
	Engine.time_scale=1.

func run()->void:
	var args:=OS.get_cmdline_user_args()
	if args.size()>0 and args[0].is_absolute_path():
		snapshots=args[0]
		DirAccess.make_dir_recursive_absolute(snapshots)
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.snd.music_on=false
	game.snd.sfx_on=false
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,65,[33,57,70,15])]
	world=game.world
	await platform_halls(false)
	if issues.is_empty():await platform_halls(true)
	Save.clear_test_slot()
	if trips!=140 or medals!=7 or foremen_seen.size()!=5 or grabs!=5 or denied!=1:report("incomplete")
	print("UNOVA PLATFORMS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" trips=",trips," samples=",tick_samples," leaders=",medals," staff=",foremen_seen.size()," collected=",grabs," denied=",denied," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
