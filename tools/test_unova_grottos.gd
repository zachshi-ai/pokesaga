extends "res://tools/test_unova_side.gd"
## Controller-level tests of the twenty branches of one shared encounter map.
var grottos
var campaign
const ROOM := "unova_b2_zone_518"
var entrances := {}
var views := {}
var steps := 0
var snapshots := ""
var saved := 0
var returned := 0

func shot(label: String) -> void:
	if snapshots.is_empty():return
	g._refresh_hud()
	await process_frame
	await RenderingServer.frame_post_draw
	check(root.get_texture().get_image().save_png(snapshots.path_join(label+".png"))==OK, "capture "+label)

func place(index: int) -> Vector2i:
	clear()
	var row: Dictionary=entrances[index]
	var m:=map_for({"map":row.map,"era":"b2"})
	var a: Array=m.unova_hollows[str(index)]
	var root_cell:=Vector2i(int(a[0]),int(a[1]))
	var dir:=Vector2i.RIGHT if index==14 else Vector2i.UP
	var spot:=root_cell-dir
	var fixture: Dictionary=g.world.object_at(root_cell)
	check(fixture.get("unova_grotto",-1)==index,"object at mouth "+str(index)+" "+str(fixture))
	check(g.world.is_blocked(root_cell) and not g.world.is_blocked(spot) and not g.world.is_water(spot),"shore and trunk "+str(index))
	g.world.surfing=false
	g.world.warp_to(spot)
	g.world.finish_walk()
	g._move("right" if index==14 else "up")
	check(not g.world.walking and g.world.player_pos==spot,"no walk into tree "+str(index))
	return spot

func walk(direction: String, count: int) -> void:
	for i in count:
		var was: Vector2i=g.world.player_pos
		g._move(direction)
		g.world.tick_walk(1.0)
		if was==g.world.player_pos:
			check(false,"blocked "+direction+" at "+str(was)+" in "+g.world.map_data.id)
			return
		steps+=1

func visit(index: int) -> void:
	var spot:=place(index)
	var row: Dictionary=entrances[index]
	await shot("door_%02d"%index)
	g._on_action()
	if g.world.map_data.id!=ROOM:
		check(false,"entrance "+str(index)+" at "+row.map+" "+str(spot)+" "+str(g.world.facing))
		return
	check(g.world.player_pos==Vector2i(15,23) and g.world.facing=="up","arrived "+str(index))
	var meta: Dictionary=g.save_data.unova_grotto_visit
	check(int(meta.index)==index and meta.map==row.map,"return memory "+str(index))
	var layer: String=g.world.map_data.hoenn_art.street_layer[0]
	var terrain: String=g.world.map_data.hoenn_art.shelter_types[index]
	views[terrain]=layer
	check(layer.ends_with("518.png" if terrain=="grove" else "-"+terrain+".png") and ResourceLoader.exists(layer),"route view "+str(index))
	check(str(db.load_map("unova",ROOM).hoenn_art.street_layer[0]).ends_with("518.png"),"shared cache is unchanged")
	walk("up",10)
	check(g.world.player_pos==Vector2i(15,13),"reached encounter "+str(index))
	if index==1:
		var slot: Dictionary=grottos.table(g).get("1",{})
		check(slot.has("mon") and slot.mon.species_id==572 and slot.mon.ability==92,"first encounter")
	if index in [2,3]:
		var before: int=g._bag_count(side.item_name("SUPER_REPEL"))
		g._on_action()
		check(g._bag_count(side.item_name("SUPER_REPEL"))==before+1 and not grottos.table(g).has(str(index)),"claim item "+str(index))
		clear()
		g._on_action()
		check(g._bag_count(side.item_name("SUPER_REPEL"))==before+1,"no duplicate "+str(index))
		clear()
	await shot("room_%02d"%index)
	check(g._persist(),"save in encounter "+str(index))
	g._restore_from_save()
	g.set_process(false)
	check(g.world.map_data.id==ROOM and g.world.player_pos==Vector2i(15,13) and g.world.map_data.hoenn_art.street_layer[0]==layer,"restored view "+str(index))
	saved+=1
	walk("down",12)
	if index%2==0:g._on_action()
	else:walk("down",1)
	if g.world.map_data.id!=row.map:
		check(false,"wrong return map "+str(index)+" "+str(g.world.map_data.id))
		return
	returned+=1
	check(g.world.player_pos==spot and g.world.facing==("left" if index==14 else "down"),"exact return "+str(index)+" "+str(g.world.player_pos))
	check(not g.world.surfing and not g.world.is_blocked(spot),"valid return "+str(index))
	check(g._persist(),"save outside "+str(index))
	g._restore_from_save()
	g.set_process(false)
	check(g.world.map_data.id==row.map and g.world.player_pos==spot,"shore reload "+str(index)+" "+str(g.world.player_pos))
	saved+=1

func run() -> void:
	if OS.get_cmdline_user_args().size()>0:snapshots=OS.get_cmdline_user_args()[0]
	Save.use_test_slot()
	g=load("res://scenes/boot.tscn").instantiate()
	root.add_child(g)
	await process_frame
	await preload("regional_start.gd").enter(g,"unova")
	g.set_process(false)
	db=root.get_node("Data")
	side=load("res://core/unova_side.gd")
	grottos=load("res://core/unova_side_grotto.gd")
	campaign=load("res://core/unova_campaign.gd")
	g.save_data.party=[load("res://core/party.gd").make(9,90,[57,58])]
	g._flags().u2_started=true
	db.set_unova_era("b2")
	for mid in db.load_region("unova").map_ids:
		var info: Dictionary=db.load_map("unova",mid)
		for key in info.get("unova_hollows",{}):
			check(not entrances.has(int(key)),"one entrance "+key)
			entrances[int(key)]={"map":mid}
	check(entrances.size()==20,"complete entry count")
	if entrances.size()==20:
		place(1)
		g._on_action()
		check(g.world.map_data.id=="unova_5" and not g._flags().get("us_grotto_unlocked",false),"fourth badge required")
		g._flags().u2_badge_4=true
		place(0)
		g._on_action()
		check(g.world.map_data.id!=ROOM and not g._flags().get("us_grotto_unlocked",false),"first branch on Route 5 required")
		for event in campaign.data().events:g._flags()[event.id]=true
		g._flags().erase("u1_memory")
		for rule in campaign.data().gates["2"].values():
			for key in rule.get("require",[]):g._flags()[key]=true
		await visit(1)
		for index in 20:
			if index==1:continue
			if index in [2,3]:grottos.table(g)[str(index)]={"item":"SUPER_REPEL","hidden":index==3}
			await visit(index)
		check(views.size()==5,"five different habitats")
		check(grottos.table(g).has("1"),"route 5 resident persists after all other visits")
	print("UNOVA GROTTOS ", "PASS" if failures.is_empty() else "FAIL"," mouths=",entrances.size()," returns=",returned," steps=",steps,
		" restores=",saved," habitats=",views.size()," checks=",checks," problems=",failures.size())
	g.queue_free()
	await process_frame
	await process_frame
	Save.clear_test_slot()
	quit(0 if failures.is_empty() else 1)
