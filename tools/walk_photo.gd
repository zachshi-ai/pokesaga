extends RefCounted
## Optional snapshots for walks that normally work without a display.
static func save(tree:SceneTree,key:String)->void:
	if DisplayServer.get_name()=="headless":return
	var args:=OS.get_cmdline_user_args()
	if args.is_empty() or not args[0].is_absolute_path():return
	await tree.process_frame
	await tree.process_frame
	await RenderingServer.frame_post_draw
	var folder:String=args[0]
	DirAccess.make_dir_recursive_absolute(folder)
	var pic:=tree.root.get_texture().get_image()
	var result:=pic.save_png(folder.path_join(key+".png"))
	if result!=OK:push_error("walk image "+key+" "+error_string(result))

## Check the camera in world pixels, including the negative overscan above
## row zero. A full roof and room for the next downward step must coexist.
static func fits(world, roof:int) -> bool:
	var c: Camera2D=world.cam
	var half:=160.0/c.zoom.y
	var top:=clampf(c.position.y-half,float(c.limit_top),float(c.limit_bottom)-2.0*half)
	var feet:=float(world.player_pos.y+1)*16.
	return top<=roof-3. and (feet-top)*c.zoom.y<=300.
