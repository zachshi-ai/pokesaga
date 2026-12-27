extends "res://tools/test_menu_tour.gd"
## Record elapsed time and atlas use on the real scene tree. Bound resource
## counts, not milliseconds, since the latter depend on the host and GPU.
const Field = preload("res://core/emerald_field.gd")
const Homes = preload("res://core/region_journey.gd")
var started:=0
var peak:=0
var peak_mem:=0

func used()->int:
	var ts:TileSet=Field._tiles
	if not ts:return 0
	var total:=0
	for i in ts.get_source_count():
		total+=ts.get_source(ts.get_source_id(i)).get_tiles_count()
	return total

func stamp(tag:String)->void:
	var memory:=int(Performance.get_monitor(Performance.MEMORY_STATIC)/1048576.)
	var span:=Time.get_ticks_usec()-started
	peak=maxi(peak,used())
	peak_mem=maxi(peak_mem,memory)
	print("LOAD ",tag," usec=",span," entries=",used()," static_MiB=",memory)

func begin()->void:
	started=Time.get_ticks_usec()

func run_path()->void:
	Save.use_test_slot()
	begin()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	stamp("title")
	await photo("00-title")
	if not expect(used()==0,"title did not need the field atlas"):return
	# A native-map save may be the very first field ever seen. Its props
	# can still inherit cell anchors from the shared scenery catalog.
	var plan=Field.plan_for({"hoenn_art":{"biome":"outdoors"}})
	if not expect(plan.biome=="outdoors" and not Field._catalog.get("anchors",{}).is_empty(),"native first load can anchor shared trees"):return
	Field._catalog.clear()
	begin()
	game._start_from_title(true,false)
	stamp("bedroom")
	await frames()
	stamp("first_frame")
	if not expect(used()>0 and used()<256 and Field._tiles.get_source_count()==1,"local cells and one bedroom sheet"):return
	await photo("01-home")
	game.story_on=false
	if not expect(game.world.map_data.id==Homes.HOMES.kanto.map,"home"):return
	var samples:=[["kanto","pallettown_playershouse_1f"],["kanto","kanto_main"],
		["hoenn","littleroot_town"],["hoenn","hoenn_104"]]
	for region in ["johto","sinnoh","unova","kalos","alola","galar","kanto"]:
		samples.append([region,Homes.HOMES[region].map])
	for p in samples:
		begin()
		var info:Dictionary=root.get_node("Data").load_map(p[0],p[1])
		if not expect(not info.is_empty(),p[1]):return
		var outgoing:Array=game.world._tile_nodes.duplicate()
		game.world.load_map(info)
		# The old region's terrain stays alive until the end of the frame.
		# Changing the player cell must not stream old IDs from the new atlas.
		for layer in outgoing:
			if layer is Field and is_instance_valid(layer):
				if not expect(layer.is_queued_for_deletion() and not layer.is_inside_tree(),"outgoing terrain still active on arrival in "+p[1]):return
		var spawn:Vector2i=Vector2i(info.spawn[0],info.spawn[1])
		game.world.warp_to(spawn)
		game._refresh_hud()
		stamp(p[1])
		await photo("%02d-%s"%[stops,p[1]])
	if not expect(peak<2048,"loaded more than local tile sets"):return
	var ts:TileSet=Field._tiles
	if not expect(ts.has_source(3),"animated Hoenn water"):return
	var water:TileSetAtlasSource=ts.get_source(3)
	for i in water.get_tiles_count():
		var cell=water.get_tile_id(i)
		expect(water.get_tile_animation_frames_count(cell)==8 and is_equal_approx(water.get_tile_animation_speed(cell),3.75),"full water loop")

func run()->void:
	await run_path()
	if is_instance_valid(game):
		game.queue_free()
		for i in 6:await process_frame
	Save.clear_test_slot()
	print("FIELD LOADING ","FAIL" if failed else "PASS"," views=",stops," peak=",peak," memory=",peak_mem)
	quit(int(failed))
