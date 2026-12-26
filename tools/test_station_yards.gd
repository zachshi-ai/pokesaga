extends "res://tools/test_fieldcraft.gd"
## Verify the station forecourt at native resolution. Exercise the real
## station exits separately from the train, which cannot issue a warp.
const Save=preload("res://core/save_game.gd")
const SITES={
	"galar_wedgehurst":[18,8,15,12],
	"galar_meetup":[7,14,14,15],
	"galar_hammerlocke":[40,12,36,13],
	"galar_motostoke":[34,22,30,25],
	"galar_wyndon":[35,20,33,20],
	"crown_slippery":[6,7,10,7],
}
var game
var pictures:=""
var frames:=0
var upper:=0
var recoveries:=0

func shoot(platform,time:float,idx:int)->void:
	if pictures.is_empty():return
	platform.service(time)
	world.cam.force_update_scroll()
	await process_frame
	await RenderingServer.frame_post_draw
	var im:=root.get_texture().get_image()
	if im.save_png(pictures+"/"+current+"_"+str(idx)+".png")!=OK:issue("picture")

func visit(mid:String)->void:
	current=mid
	var m=db.load_map(mid.split("_")[0],mid)
	world.load_map(m)
	world.taken=game._flags()
	world.finish_walk()
	game._refresh_hud()
	await process_frame
	var platform=world.find_child("Platform",true,false)
	if not platform:issue("no train");return
	platform.set_process(false)
	var info:Dictionary=m.hoenn_art.rail_service
	var line:Array=info.line
	var track:=Rect2i(line[0],line[1],line[2]-line[0]+1,line[3]-line[1]+1)
	var previous:=flood(PackedByteArray(),{})
	for x in range(track.position.x,track.end.x):
		for y in range(track.position.y,track.end.y):
			var cell:=Vector2i(x,y)
			if info.underpass and x>=info.underpass[0]/16 and x<info.underpass[1]/16:
				if not previous.has(cell):issue("bridge closed")
				upper+=1
				continue
			if not world.blocked_by_terrain(cell):issue("walk on rails "+str(cell))
			var alternative:Vector2i=world.restored_field_position(cell,false)
			if world.is_blocked(alternative) or not previous.has(alternative):issue("old save "+str(cell))
			recoveries+=1
	var site:Array=SITES[mid]
	if not replay(previous,vec(site)):return
	passage={}
	for i in range(0,660,3):
		var t:=i/30.
		platform.service(t)
		for part:Rect2 in platform.pieces:
			if not platform.room.encloses(part):issue("train outside formation")
			if info.underpass and (part.position.x<info.underpass[1] and part.end.x>info.underpass[0]):
				issue("occluded footbridge")
		if platform.halted and platform.pieces.is_empty():issue("missing train")
		if t>14. and not platform.pieces.is_empty():issue("departure")
		frames+=1
	if not passage.is_empty() or world.player_pos!=vec(site):issue("involuntary travel")
	await shoot(platform,0.,0)
	await shoot(platform,1.4,1)
	await shoot(platform,6.,2)
	if info.underpass:
		for x in range(33,36):
			if not replay(previous,Vector2i(x,19)):continue
			for dy in [1,-1]:
				for i in 6:
					platform.service(2.+i*.5)
					if not world.step(Vector2i(0,dy)):issue("bridge step "+str(world.player_pos));break
					world.tick_walk(1.0)
					steps+=1
				var far:=Vector2i(x,25 if dy==1 else 19)
				if world.player_pos!=far:issue("bridge endpoint")
				for dx in [-1,1]:
					if x+dx not in range(33,36):continue
					for signum in [1,-1]:
						if not world.step(Vector2i(dx*signum,0)):issue("bridge corner")
						world.tick_walk(1.)
						steps+=1
	if not replay(previous,Vector2i(site[2],site[3])):return
	world.facing="up"
	await shoot(platform,9.,3)
	if mid=="crown_slippery":return
	if not world.step(Vector2i.UP):issue("doors");return
	world.tick_walk(1.0)
	if passage.get("map","")!=mid+"_station_room":issue("wrong station "+str(passage))
	else:transitions+=1

func run()->void:
	db=root.get_node("Data")
	Save.use_test_slot()
	var args:=OS.get_cmdline_user_args()
	if args and args[0].is_absolute_path():pictures=args[0]
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.snd.music_on=false
	game.snd.sfx_on=false
	game.snd.stop_music()
	await preload("regional_start.gd").enter(game,"galar")
	game._close_all_dialogs()
	world=game.world
	for s in world.warp_ready.get_connections():world.warp_ready.disconnect(s.callable)
	world.warp_ready.connect(emitted)
	for mid in SITES:await visit(mid)
	if transitions!=5 or upper!=3 or frames!=1320:issue("coverage")
	print("STATION YARDS ","PASS" if problems.is_empty() else "FAIL"," frames=",frames," sites=",SITES.size(),
		" walk=",steps," gates=",transitions," overpass=",upper," recoveries=",recoveries," issues=",problems.size())
	game.queue_free()
	for i in 6:await process_frame
	Save.clear_test_slot()
	quit(int(not problems.is_empty()))
