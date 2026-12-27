extends "res://tools/test_unova_stations.gd"
## Each door is used three times, once per return threshold. The fare
## gate and berth are checked before and after each league story.
var compartments_seen:=0
var cabin_returns:=0
var passengers:=0

func camera_room(at:Vector2i)->void:
	await process_frame
	await process_frame
	var cover=world.find_child("Compartments",true,false)
	if not cover or not cover.window.has_point(at*16+Vector2i(8,8)) or world.cam.zoom.x<2.:
		report("cabin framing at "+str(at));return
	var visible:=0
	for n in world.npcs:
		if cover.window.has_point(vec(n.at)*16+Vector2i(8,8)):visible+=1
	if visible!=1:report("neighbouring cabin in view "+str(visible))

func inspection(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_starter":495,"u2_started":late,
		"u2_starter":501,"u1_skull_back":true,"u1_ghetsis":late,"u2_champion":false},true)
	load_walk(zone(39),Vector2i(18,16))
	if not world._npc_at(Vector2i(18,16)).is_empty() or world._npc_at(Vector2i(19,16)).get("name","")!="水手":report("blocked pier or missing ticket check");return
	if world.can_step(R):report("boarded before clearance");return
	await photo("closed")
	game._flags()["u2_champion" if late else "u1_ghetsis"]=true
	world.refresh_story_actors(game._flags())
	if world._npc_at(Vector2i(17,15)).get("name","")!="水手" or not world._npc_at(Vector2i(19,16)).is_empty():report("gangway not cleared");return
	await photo("admitted")
	pass_at(18,16,R,52,29,28)
	if not issues.is_empty():return
	game.toast.hide()
	game._refresh_hud()
	await photo("gangway")
	var entrances:Array=world.map_data.warps.filter(func(w):return w.at[0]<60 and w.at[1]<29)
	if entrances.size()!=15:report("missing cabins");return
	var rooms := entrances.duplicate()
	rooms.sort_custom(func(a,b):return a.at[1]>b.at[1] or a.at[1]==b.at[1] and a.at[0]<b.at[0])
	entrances.sort_custom(func(a,b):return a.at[0]<b.at[0])
	for w in entrances:
		var x:=int(w.at[0])
		var y:=int(w.at[1])
		var to:=vec(w.to.at)
		var caption:="皇家合众号·%02d 号舱" % (rooms.find(w)+1)
		if x==14:
			seek(15,16)
			await photo("port")
		for side in [0,-1,1]:
			if not issues.is_empty():return
			pass_at(x,y+1,U,52,to.x,to.y)
			if side==0:
				if x in [4,19,34,45]:
					resume()
					await photo("cabin-%d-%d"%[x,y])
				if world.display_name()!=caption:
					report("berth label "+str([caption,world.display_name()]));return
				await camera_room(to)
				compartments_seen+=1
				var saw:=false
				for n in world.npcs:
					var pt:=vec(n.at)
					if absi(pt.x-to.x)>2 or pt.y>to.y or pt.y<to.y-4:continue
					if not seek(pt.x,pt.y+1):return
					action_from(pt.x,pt.y+1)
					if game._dialogs.is_empty():report("no passenger at "+str(pt));return
					game._close_all_dialogs()
					passengers+=1
					saw=true
					break
				if not saw:report("unoccupied berth");return
			pass_at(to.x+side,to.y,D,52,x,y+1)
			if world.cam.zoom.x>=2.:report("cabin zoom on deck");return
			if world.display_name()!="皇家合众号":report("berth label stayed on deck");return
			cabin_returns+=1
	pass_at(29,28,D,39,18,16)
	if not issues.is_empty():return
	resume()
	if world.player_pos!=Vector2i(18,16) or not world._npc_at(world.player_pos).is_empty():report("dock reload");return
	await photo("returned")
	if not seek(18,15):return
	resume()
	if world.player_pos!=Vector2i(18,15) or not world.can_step(D):report("old corner no longer exits");return
	if not seek(17,16):return
	resume()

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
	await inspection(false)
	if issues.is_empty():await inspection(true)
	Save.clear_test_slot()
	if passengers!=30 or cabin_returns!=90 or compartments_seen!=30:report("incomplete")
	print("UNOVA LINER ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" cabins=",compartments_seen," returns=",cabin_returns," passengers=",passengers," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
