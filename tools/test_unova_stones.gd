extends "res://tools/test_unova_tides.gd"
## Isolated puzzle tests. Each starts one step behind the next boulder.
## All shoves, turning around it, save/reload and crossing the new floor
## go through the live field controls. Each room keeps previous solutions.
const VECTORS={"r":Vector2i.RIGHT,"l":Vector2i.LEFT,"u":Vector2i.UP,"d":Vector2i.DOWN}
const RUNS={
	"b2/unova_13":[[48,15,"l",46,14],[48,94,"uu",48,91]],
	"b2/unova_15":[[44,21,"ulu",42,18],[52,24,"drddr",54,27]],
	"b2/unova_16":[[34,23,"uu",34,20]],
	"b2/unova_18":[[24,48,"d",24,49],[16,42,"rr",18,41]],
	"b2/unova_2":[[14,45,"d",14,46]],
	"b2/unova_22":[[43,23,"rr",45,22]],
	"b2/unova_23":[[43,19,"d",43,20],[34,29,"rr",36,28],[36,20,"dll",33,20],[43,24,"lluu",41,21],[46,31,"rrrrrrrr",54,30],[32,24,"rrrrrrrrrrrrdddd",44,28]],
	"b2/unova_b2_zone_208":[[10,12,"l",8,11]],
	"b2/unova_b2_zone_231":[[12,4,"d",12,5],[57,53,"l",55,52],[39,4,"d",39,5],[5,56,"rr",7,55]],
	"b2/unova_b2_zone_333":[[9,8,"l",7,7],[15,26,"rr",17,25],[3,15,"urrdd",5,16]],
	"b2/unova_b2_zone_334":[[14,17,"l",12,16],[25,15,"l",23,14],[9,24,"rr",11,23]],
	"b2/unova_b2_zone_335":[[12,20,"d",12,21],[15,15,"d",15,16]],
	"b2/unova_b2_zone_346":[[16,37,"l",14,36]],
	"b2/unova_b2_zone_485":[[8,8,"d",8,9],[5,10,"l",3,9],[6,5,"ll",3,4],[3,7,"rrrrruu",8,4]],
	"b2/unova_b2_zone_503":[[20,47,"rrrrr",25,46]],
	"b2/unova_b2_zone_504":[[88,9,"uu",88,6],[66,15,"rrrr",70,14]],
	"b2/unova_b2_zone_505":[[43,24,"lllllll",35,23]],
	"b2/unova_b2_zone_506":[[17,24,"dd",17,26],[20,13,"rr",22,12]],
	"b2/unova_b2_zone_507":[[7,51,"d",7,52],[23,22,"l",21,21]],
	"b2/unova_b2_zone_508":[[18,48,"l",16,47],[40,88,"rr",42,87]],
	"b2/unova_b2_zone_509":[[15,20,"uu",14,17],[23,18,"uuuullllllll",14,13],[8,21,"uruurrrrrrdddd",15,22]],
	"b2/unova_b2_zone_516":[[22,21,"l",20,20],[22,17,"d",22,18],[25,14,"d",25,15],[10,24,"rr",12,23],[19,19,"ruu",19,16],[18,14,"rur",20,12],[24,18,"ruruuuuu",26,11]],
	"b2/unova_b2_zone_587":[[53,22,"uuu",52,18],[13,36,"rrrrd",17,37]],
	"b2/unova_b2_zone_590":[[31,9,"uu",31,6],[25,8,"rr",27,7]],
	"b2/unova_b2_zone_594":[[19,40,"luu",17,37],[50,15,"uurrrddddd",52,18]],
	"b2/unova_dreamyard":[[20,35,"uu",20,32]],
	"bw/unova_13":[[48,15,"l",46,14],[48,94,"uu",48,91]],
	"bw/unova_15":[[44,21,"ulu",42,18],[52,24,"drddr",54,27]],
	"bw/unova_16":[[34,23,"uu",34,20]],
	"bw/unova_18":[[24,48,"d",24,49],[16,42,"rr",18,41]],
	"bw/unova_2":[[14,45,"d",14,46]],
	"bw/unova_bw_zone_208":[[10,12,"l",8,11]],
	"bw/unova_bw_zone_216":[[16,8,"l",14,7]],
	"bw/unova_bw_zone_224":[[11,10,"d",11,11]],
	"bw/unova_bw_zone_226":[[15,12,"d",15,13]],
	"bw/unova_bw_zone_231":[[12,4,"d",12,5],[57,53,"l",55,52],[39,4,"d",39,5],[5,56,"rr",7,55]],
	"bw/unova_bw_zone_333":[[9,8,"l",7,7],[15,26,"rr",17,25],[3,15,"urrdd",5,16]],
	"bw/unova_bw_zone_334":[[14,17,"l",12,16],[25,15,"l",23,14],[9,24,"rr",11,23]],
	"bw/unova_bw_zone_335":[[12,20,"d",12,21],[15,15,"d",15,16]],
	"bw/unova_bw_zone_346":[[16,37,"l",14,36]],
	"bw/unova_dreamyard":[[20,35,"uu",20,32]]
}
var shifts:=0
var placed:=0
var rooms:=0
var forbidden:=0
var stepped:=0

func marker(kind:String,at:Vector2i,asset:String="")->bool:
	for node in world._obj_nodes:
		if node.has_meta(kind) and node.get_meta(kind)==at and node.visible and not node.is_queued_for_deletion():
			if asset!="" and not node.texture.resource_path.ends_with(asset):continue
			return true
	return false

func shove(row:Array)->void:
	var b:=Vector2i(row[0],row[1])
	var target:=Vector2i(row[3],row[4])
	var start:Vector2i=b-VECTORS[row[2][0]]
	if world.is_blocked(start) or world._blocked_by_object(start) or world.is_water(start):
		report("no standing space "+str(start));return
	world.warp_to(start)
	world.finish_walk()
	world.surfing=false
	var licence:String=Field.flag_prefix(game._flags())+"hm_4"
	game._flags()[licence]=false
	if not marker("movable_rock",b,"round.png") or not marker("pit",target,"socket.png"):
		report("missing field art "+str(row));return
	if world.can_step(b-start) or world.can_enter(target,Vector2i.ZERO):
		report("walked over a rock or unfilled pit");return
	act(DIR[b-start])
	if not marker("movable_rock",b) or world.object_at(b).get("kind")!="boulder":
		report("moved without permission");return
	forbidden+=1
	game._flags()[licence]=true
	for i in len(row[2]):
		var d:Vector2i=VECTORS[row[2][i]]
		var stand:=b-d
		if not seek(stand.x,stand.y):return
		if world.can_step(d) or not marker("movable_rock",b):
			report("invisible stone "+str(b));return
		act(DIR[d])
		shifts+=1
		if not world.step(d):report("stone stuck "+str(row)+" at "+str(b));return
		world.tick_walk(1.)
		if world.player_pos!=b or marker("movable_rock",b):
			report("ghost stone "+str(b));return
		b+=d
		if i+1<len(row[2]):
			if i==0:resume()
			if not marker("movable_rock",b) or world.object_at(b).get("kind")!="boulder":
				report("mid-push lost "+str(b));return
		else:
			if not marker("pit",target,"set.png") or not world.hole_filled(b):
				report("hole not filled "+str(target));return
			if not world.step(d):report("no crossing "+str(b));return
			world.tick_walk(1.)
			resume()
			if game.save_data.has("unova_pushes"):report("stale rock save")
			if not marker("pit",target,"set.png"):report("visual reverted")
			for offset in [Vector2i.ZERO,Vector2i.RIGHT,Vector2i.ONE,Vector2i.DOWN]:
				var cell:Vector2i=target+offset
				if not world.hole_filled(cell) or not seek(cell.x,cell.y):report("incomplete pit "+str(cell));return
				stepped+=1
			placed+=1

func group(key:String)->void:
	era=key.get_slice("/",0)
	db.set_unova_era(era)
	var late:=era=="b2"
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u2_started":late,"u2_champion":late,
		"u2_ghetsis":late,"u1_hm_4":not late,"u2_hm_4":late},true)
	current=key.get_slice("/",1)
	var map:Dictionary=db.load_map("unova",current)
	if map.is_empty():report("unknown room "+key);return
	# Do not clear anything here. Completed puzzles in one era must
	# stay complete without authorizing a crossing in the other era.
	for points in map.physics.strength_pits:
		if points.size()!=4:report("bad pit shape");return
	load_walk(current.trim_prefix("unova_"),vec(map.spawn))
	if RUNS[key].size()!=map.physics.strength_pits.size():report("missing coverage")
	for row in RUNS[key]:
		if issues.is_empty():shove(row)
	rooms+=1

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57,70])]
	world=game.world
	var broken:=[]
	var all_issues:=[]
	var order:=RUNS.keys()
	order.reverse()
	for key in order:
		group(key)
		if not issues.is_empty():
			broken.append(key)
			all_issues.append_array(issues)
			issues.clear()
		game._close_all_dialogs()
		await process_frame
	Save.clear_test_slot()
	issues.append_array(all_issues)
	if placed!=86 or forbidden!=86 or stepped!=344 or rooms!=41:report("missing coverage")
	print("UNOVA STONES ","PASS" if issues.is_empty() else "FAIL"," rooms=",rooms," pushes=",shifts,
		" placements=",placed," unauthorized=",forbidden," walked=",steps," filled=",stepped," saves=",restores," broken=",broken)
	quit(0 if issues.is_empty() else 1)
