extends SceneTree
## Save a player camera frame and a full field plate from the game renderer.
## Use a display with --resolution 480x320 and pass OUTPUT [FIRST LAST | IDLIST].
const Field = preload("res://core/emerald_field.gd")
var port: SubViewport
var db
var root_dir: String
var failures := 0

func _initialize():
	run.call_deferred()

func field_entries() -> Array:
	var entries := []
	for file in ["maps", "other-headers"]:
		var rows = FileAccess.open("res://doc/field-audit/4.69/"+file+".tsv", FileAccess.READ)
		rows.get_line()
		while not rows.eof_reached():
			var parts = rows.get_line().split("\t")
			if parts.size()<6:continue
			var path:String = parts[-1]
			var region:String=parts[2].get_slice("_",0)
			if path.begins_with("content/regions/"):region=path.get_slice("/",2)
			entries.append([entries.size()+1, region, parts[2], path, file=="other-headers"])
	return entries

func run():
	var args := OS.get_cmdline_user_args()
	if args.size()<1 or not args[0].is_absolute_path():
		printerr("Pass an absolute output path")
		quit(1)
		return
	root_dir=args[0]
	DirAccess.make_dir_recursive_absolute(root_dir)
	port=SubViewport.new()
	port.disable_3d=true
	port.canvas_item_default_texture_filter=Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	port.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	root.add_child(port)
	db=root.get_node("Data")
	await process_frame
	var order=field_entries()
	var selected={}
	if args.size()==2:
		for number in args[1].split(","):selected[number.to_int()]=true
	for row in order:
		if selected and not selected.has(row[0]):continue
		if args.size()>=3 and (row[0]<args[1].to_int() or row[0]>args[2].to_int()):continue
		await shoot(row)
	print("FINISHED failures=",failures)
	quit(int(failures>0))

func shoot(row:Array):
	var stem=root_dir.path_join("%04d"%row[0])
	var area:String=row[1]
	var key:String=row[2]
	var path:String=row[3]
	if area=="unova":
		db.set_unova_era("bw" if "/bw/" in path else "b2")
	var flags={"s_flower_path":"/flower/" in path, "a_version":"ultra_moon","g_version":"sword"}
	var map:Dictionary=db.load_map(area,key)
	if map.is_empty() or (row[4] and not map.has("facility_room")):
		map=db.load_json("res://"+path)
		map["id"]=key
		map["region"]=area
	if map.is_empty() or not map.has("size"):
		printerr("Missing field ",row)
		failures+=1
		return
	port.size=Vector2i(480,320)
	port.canvas_transform=Transform2D.IDENTITY
	var field=load("res://core/world.gd").new()
	port.add_child(field)
	field.taken=flags
	field.load_map(map)
	field.finish_walk()
	if not row[4] or map.has("facility_room"):
		field.refresh_story_actors(flags)
	if map.has("excavation_zones"):
		var mine=load("res://scenes/underground_walk.gd")
		var glints=mine.Glints.new()
		field.npcs=[]
		for spot in map.excavation_zones:
			field.npcs.append(mine.guide_actor(spot))
			glints.ore.append_array(spot.sites)
		field._draw_npcs()
		glints.z_index=5
		field.add_child(glints)
	field.cam.force_update_scroll()
	await process_frame
	await RenderingServer.frame_post_draw
	var camera=port.get_texture().get_image()
	if camera.save_png(stem+"-view.png")!=OK:failures+=1
	field.cam.enabled=false
	field.process_mode=Node.PROCESS_MODE_DISABLED
	field._player_sprite.hide()
	field._player_shadow.hide()
	var size:Vector2i=field.tile_size
	for node in field._tile_nodes:
		if node is Field:
			node.set_process(false)
			for y in range(0,size.y,Field.CHUNK):
				for x in range(0,size.x,Field.CHUNK):
					var k=node._chunk(Vector2i(x,y))
					if not node.active.has(k):node._change(k,true)
	const STRIDE=2048
	# A camera can legally look above tile zero (e.g. the museum's pediment).
	# Include the roofline in the plate, keep tile zero flush with the left
	# edge and measure the extra headroom from the saved image height.
	var art:Dictionary=map.get("hoenn_art",{})
	var north:int=art.get("camera_bounds",[0,0])[1]
	var top:=0
	if north<0:
		for layer in ["p","street_props"]:
			for prop in art.get(layer,[]):
				if prop.size()!=4 or prop[3].size()<2 or int(prop[3][1])<=52:continue
				var roof:=(int(prop[2])+1)*16-int(prop[3][1])
				if roof<0:top=mini(top,maxi(north,roof-6))
	var px=size*16-Vector2i(0,top)
	var sheet=Image.create(px.x,px.y,false,camera.get_format())
	for y in range(0,px.y,STRIDE):
		for x in range(0,px.x,STRIDE):
			var dims=Vector2i(STRIDE,STRIDE).min(px-Vector2i(x,y))
			port.size=dims
			port.canvas_transform=Transform2D(0.0,Vector2(-x,-y-top))
			await process_frame
			await RenderingServer.frame_post_draw
			var piece=port.get_texture().get_image()
			sheet.blit_rect(piece,Rect2i(Vector2i.ZERO,dims),Vector2i(x,y))
	if sheet.save_png(stem+".png")!=OK:failures+=1
	print(row[0]," ",key," ",size," actors=",field.npcs.size()," start=",field.player_pos)
	field.queue_free()
	await process_frame
