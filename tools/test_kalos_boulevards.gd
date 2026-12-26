extends "res://tools/test_kalos_falls.gd"
## One walk across the whole capital, a blackout, the lighting ceremony
## and another visit from the western lookout without replaying the story.
const S="lumiose"
const W="lumiose_south_west"
const N="lumiose_north"
const E="lumiose_north_east"
const B="lumiose_plazas_south"
const P="lumiose_plazas_north"
const C="lumiose_central"
const U=Vector2i.UP
const D=Vector2i.DOWN
const L=Vector2i.LEFT
const R=Vector2i.RIGHT

var transit
var snapshots:=""
var closed:=0
var rides:=0

func shot(key:String)->void:
	if snapshots.is_empty() or not issues.is_empty():return
	await process_frame
	await RenderingServer.frame_post_draw
	if root.get_texture().get_image().save_png(snapshots+"/"+key+".png")!=OK:report("image "+key)

func closed_gate(x:int,y:int,d:Vector2i)->void:
	if not seek(x,y):return
	if not world.step(d):
		report("could not test closed area")
		return
	world.tick_walk(1.)
	if world.map_data.id!=current or world.player_pos!=Vector2i(x,y) or game._dialogs.is_empty():report("power bypass")
	else:closed+=1
	game._close_all_dialogs()

func way(x:int,y:int,d:Vector2i,room:String,a:int,b:int)->void:
	if not seek(x,y):return
	change(d,room,a,b)
	if game.name_label.text!=world.display_name():report("stale arrival label "+game.name_label.text)

func cab(name:String)->void:
	if not issues.is_empty():return
	var here:Vector2i=vec(world.map_data.kalos_cab)
	if not seek(here.x,here.y):return
	world.facing="up"
	game._on_action()
	if not preload("regional_start.gd").press(game.menu_layer,transit.DISTRICTS["kalos_"+name]):
		report("no choice "+name)
		return
	current=world.map_data.id
	if current!="kalos_"+name or not world.map_data.has("kalos_cab") or world.player_pos!=vec(world.map_data.kalos_cab):
		report("wrong taxi landing "+str(world.player_pos))
	else:rides+=1
	if game.name_label.text!=world.display_name():report("stale cab label "+game.name_label.text)

func tower()->void:
	if not seek(59,65):return
	var cam:Camera2D=world.cam
	var zoom:=cam.zoom
	var offset:=cam.offset
	if world.terrain_phase!="unlit":report("tower already lit")
	await shot("before")
	action("up")
	var lit:=false
	var frames:=0
	if not game._escort_active:report("no ceremony")
	while game._escort_active and frames<480:
		await process_frame
		frames+=1
		if frames==51:await shot("skyline")
		if world.terrain_phase=="lit" and not lit:
			lit=true
			await shot("lamp")
		if frames==112:await shot("prism")
	if not lit or not game._flags().get("k_prism",false):report("lights")
	if game._escort_active or not game.cur_story.is_empty() or game.panel_open>0:report("input lock")
	if cam.offset!=offset or not cam.zoom.is_equal_approx(zoom):report("lens not restored")
	if not issues.is_empty():return
	events+=1
	await shot("after")
	reload_walk()
	if world.terrain_phase!="lit":report("lighting reset on reload")
	if not seek(45,53):return
	world.facing="up"
	game._on_action()
	if not preload("regional_start.gd").press(game.menu_layer,"看全景"):
		report("no view from balcony")
		return
	frames=0
	while game._escort_active and frames<480:
		await process_frame
		frames+=1
		if frames==100:await shot("balcony")
	if frames==0 or world.player_pos!=Vector2i(45,53) or world.terrain_phase!="lit" or game.panel_open>0:report("balcony exit")
	else:events+=1

func tour()->void:
	var m:Dictionary=db.load_map("kalos","kalos_"+S)
	game._do_warp({"map":m.id,"region":"kalos","at":[144,124],"facing":"down","kalos_native":true})
	current=world.map_data.id
	if current!=m.id or not transit.destinations(current,game._flags()).is_empty():report("early cab")
	seek(130,116)
	await shot("lab")
	seek(102,129)
	await shot("coffee")
	seek(109,143)
	closed_gate(163,96,U)
	way(108,109,U,B,138,82)
	seek(101,51)
	seek(186,32)
	await shot("fashion")
	closed_gate(145,8,U)
	closed_gate(78,10,U)
	closed_gate(212,42,R)
	way(56,43,L,W,62,138)
	seek(38,136)
	seek(17,164)
	await shot("office")
	closed_gate(30,61,U)
	way(84,209,R,S,49,143)
	if not issues.is_empty():return
	cab(W)
	if not issues.is_empty():return
	game._flags().k_plant=true
	game._flags().k_giant=true
	world.refresh_story_actors(game._flags())
	way(31,61,U,N,28,141)
	seek(18,112)
	seek(77,80)
	await shot("museum")
	seek(140,53)
	way(173,55,R,E,34,36)
	seek(97,64)
	await shot("hotel")
	seek(85,144)
	await shot("station")
	way(88,180,D,S,163,96)
	way(162,96,U,E,87,180)
	way(68,140,L,B,212,43)
	way(212,41,R,E,68,138)
	way(66,83,L,P,199,98)
	seek(183,103)
	await shot("magenta")
	seek(174,86)
	seek(89,122)
	way(68,106,L,B,78,10)
	way(79,10,U,P,68,107)
	way(117,53,U,N,61,88)
	way(60,88,D,P,116,53)
	way(132,142,D,C,60,22)
	await tower()
	way(61,103,D,B,146,8)
	way(144,8,U,C,59,103)
	cab(P)
	cab(N)
	cab(E)
	cab(B)
	cab(S)
	cab(C)
	reload_walk()

func run()->void:
	db=root.get_node("Data")
	transit=load("res://core/kalos_lumiose.gd")
	var args:=OS.get_cmdline_user_args()
	if not args.is_empty() and args[0].is_absolute_path():snapshots=args[0]
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	# Keep the off-screen capture silent, just like a headless test.
	game.snd.music_on=false
	game.snd.sfx_on=false
	game.snd.stop_music()
	await preload("regional_start.gd").enter(game,"kalos")
	game._close_all_dialogs()
	world=game.world
	game._flags().merge({"k_starter":656,"k_rules":true,"k_dressed":true,"k_dex_helpers":true},true)
	game.save_data.party=[load("res://core/party.gd").make(130,56,[33,57,127])]
	await tour()
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	if closed!=5 or rides!=7 or events!=2 or saves!=2 or transitions!=17:report("incomplete route")
	print("KALOS BOULEVARDS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," crossings=",transitions,
		" blocked=",closed," rides=",rides," panoramas=",events," saves=",saves)
	quit(0 if issues.is_empty() else 1)
