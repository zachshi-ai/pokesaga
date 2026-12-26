extends "res://tools/test_sinnoh_shores.gd"
## Compare the visible stones and their A action with the badge flags.
## Start at the landing and walk around both galleries in either direction.
var exhibits:=0
var cups:=0
var cycles:=0
var restorations:=0

func conversation(expected:String)->void:
	world.step_interact()
	if world.last_event.begins_with("obj:"):game._handle_object(world.last_obj)
	elif world.last_event.begins_with("talk:"):game._talk_to_npc(world.last_npc)
	else:
		report("empty A action "+str(world.player_pos));return
	if game._dialogs.is_empty() or not expected in str(game._dialogs.back().lines):
		report("sign did not say "+expected+" at "+str(world.player_pos))
	game._close_all_dialogs()

func display(x:int,y:int,facing:String,text:String)->void:
	if not seek(x,y):return
	world.facing=facing
	conversation(text)

func crest(x:int,y:int)->void:
	if not issues.is_empty():return
	var field=null
	for n in world.get_children():
		if n.get_script()==preload("res://core/emerald_field.gd") and not n.is_queued_for_deletion():field=n
	if field==null:report("no field");return
	field._process(0.)
	for prop in field.animated:
		if prop.position!=Vector2(x*16,(y-1)*16):continue
		var frames:={}
		for i in 6:
			field._process(.125)
			frames[prop.texture.resource_path]=true
			if prop.z_index>=world._player_sprite.z_index or not prop.visible:report("covered by spray")
			if prop.texture.get_height()!=48:report("misaligned waterfall")
		if frames.size()!=6:report("frozen waterfall")
		cycles+=1
		return
	report("missing cascade "+str(Vector2i(x,y)))

func gallery(earned:int,reverse:bool)->void:
	for n in range(1,9):game._flags()["s_badge_%d"%n]=n<=earned
	begin("league",Vector2i(15,19))
	if not game._persist():report("could not save");return
	var save:Dictionary=Save.load_game()
	world.taken=save.flags
	begin("league",Vector2i(15,19))
	var gems:={}
	for node in world._obj_nodes:
		if node.texture==null:continue
		var path:String=node.texture.resource_path
		if "summit_gem" in path:gems[Vector2i(node.position)/16]=path.get_file()
	if gems.size()!=earned:report("lit %d instead of %d"%[gems.size(),earned]);return
	restorations+=1
	var cells:=[[6,13],[6,11],[6,8],[6,6],[24,6],[24,8],[24,11],[24,13]]
	var names:=["石炭","森林","遗迹","圆石","沼泽","矿山","冰河","灯塔"]
	var walk:=[1,2,3,4,5,6,7,8]
	if reverse:walk.reverse()
	for n in walk:
		var west:bool=n<=4
		var sign:Vector2i=vec(cells[n-1])
		if gems.get(sign,"")!=("summit_gem%d.png"%n if n<=earned else ""):
			report("wrong seal "+str(n));return
		if n in [1,8]:
			display(6 if west else 24,18,"up","点亮了%d座"%earned)
			cups+=1
			seek(4 if west else 26,15)
		else:
			if n in [4,5]:
				seek(9 if west else 21,5)
				seek(5 if west else 25,5)
		var at:=sign+Vector2i(-1 if west else 1,0)
		display(at.x,at.y,"right" if west else "left",("第%d枚　"%n if n<=earned else "还没得到")+names[n-1]+"徽章")
		if not issues.is_empty():return
		exhibits+=1
		if n in [4,5]:seek(9 if west else 21,15)
	seek(14,16)
	seek(16,16)
	seek(15,15)
	if world.map_data.id!="sinnoh_league":report("bypassed door")
	world.taken=game._flags()

func run()->void:
	db=root.get_node("Data")
	Side=load("res://core/sinnoh_side.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"sinnoh")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57,127])]
	game._flags().merge({"s_started":true,"s_surf":true,"s_hm_3":true},true)
	world=game.world
	world.taken=game._flags()
	era="sinnoh"
	gallery(0,false)
	gallery(4,true)
	gallery(8,false)
	begin("league",Vector2i(19,54))
	display(16,55,"up","红顶")
	begin("league",Vector2i(21,38))
	display(17,37,"up","往北")
	display(10,34,"up","瀑布")
	display(20,34,"up","瀑布")
	for pos in [[10,25],[8,60]]:
		begin("league",Vector2i(pos[0]+3,pos[1]-1))
		crest(pos[0],pos[1])
	for row in [["208",27,7],["route_210_north",25,13],["route_210_north",36,13],["route_210_north",48,13]]:
		begin(row[0],Vector2i(row[1]+1,row[2]+1))
		crest(row[1],row[2])
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	print("SINNOH GALLERY ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," inscriptions=",exhibits," cups=",cups," waterfalls=",cycles," reloads=",restorations," ",issues)
	quit(int(not issues.is_empty()))
