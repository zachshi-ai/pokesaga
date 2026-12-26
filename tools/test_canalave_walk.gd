extends "res://tools/test_world_walks.gd"
## Cross the drawbridge, use both landings on every floor, browse a shelf,
## and return to the same bank. No player repositioning between doors.

var shelves:=0
var volumes:={}

func read_stack(left:int,right:int,y:int,above:=false)->void:
	for x in range(left,right+1):
		var obj:Dictionary=world.object_at(Vector2i(x,y))
		if not obj.has("source_script"):
			fail("empty shelf "+str(Vector2i(x,y)))
			return
		var script:String=obj.source_script
		read_at(Vector2i(x,y-1 if above else y+1),"down" if above else "up",script)
		if not failed and vec(world.last_obj.at)!=Vector2i(x,y):fail("wrong section "+str(world.last_obj.at)+" expected "+str(Vector2i(x,y)))
		if script.begins_with("CanalaveLibrary3F_"):volumes[script]=true
		shelves+=1

func read_at(stand:Vector2i, facing:String, script:String, npc:=false)->void:
	if failed or not walk(stand):return
	world.facing=facing
	world.last_npc={}
	world.last_obj={}
	world.step_interact()
	var target:Dictionary=world.last_npc if npc else world.last_obj
	if target.get("source_script","")!=script:
		fail("interaction at %s %s expected %s got %s"%[current,stand,script,target.get("source_script","—")])

func enter(here:Vector2i, target:String, there:Vector2i)->void:
	if failed or not walk(here):return
	if current!="sinnoh/sinnoh_"+target or world.player_pos!=there or world.is_blocked(there):
		fail("arrival at %s %s, wanted %s %s"%[current,world.player_pos,target,there])

func run()->void:
	db=root.get_node("Data")
	world=Walker.new()
	root.add_child(world)
	world.warp_ready.connect(load_at)
	for mid in ["canalave","library","canalave_library_2f","canalave_library_3f","twinleaf"]:
		places["sinnoh/sinnoh_"+mid]=db.load_map("sinnoh","sinnoh_"+mid)
	for running in [false,true]:
		world.taken={"s_library":running,"s_library_entry":true}
		current="sinnoh/sinnoh_canalave"
		world.load_map(places[current])
		world.finish_walk()
		world.running=running
		enter(Vector2i(5,14),"library",Vector2i(11,11))
		read_at(Vector2i(12,9),"right","CanalaveLibrary1F_Receptionist",true)
		read_stack(1,6,4)
		read_stack(1,4,7,true)
		read_stack(1,4,9)
		read_at(Vector2i(5,8),"left","CanalaveLibrary1F_Shelves")
		read_stack(15,20,4)
		enter(Vector2i(11,4),"canalave_library_2f",Vector2i(4,4))
		read_stack(1,2,4)
		read_stack(1,4,7,true)
		read_stack(1,4,9)
		read_at(Vector2i(5,8),"left","CanalaveLibrary2F_Shelves")
		read_stack(13,20,7,true)
		read_stack(13,20,9)
		read_at(Vector2i(12,8),"right","CanalaveLibrary2F_Shelves")
		read_stack(15,20,4)
		enter(Vector2i(11,4),"canalave_library_3f",Vector2i(4,3))
		read_stack(9,12,3)
		read_stack(17,20,3)
		read_stack(15,20,7,true)
		read_stack(15,20,9)
		read_at(Vector2i(14,8),"right","CanalaveLibrary3F_TheOriginalStory")
		enter(Vector2i(4,3),"canalave_library_2f",Vector2i(11,4))
		enter(Vector2i(4,4),"library",Vector2i(11,4))
		enter(Vector2i(11,11),"canalave",Vector2i(5,15))
		if not failed:walk(Vector2i(26,19))
		if failed:break
	current="sinnoh/sinnoh_twinleaf"
	world.load_map(places[current])
	world.finish_walk()
	read_at(Vector2i(18,22),"up","TwinleafTown_MailboxPlayer",true)
	if world.last_npc.get("field_prop","")!="field_mailbox":fail("wrong mailbox")
	read_at(Vector2i(16,15),"up","TwinleafTown_MapSignpost",true)
	if transitions!=12:fail("wrong door count")
	if not failed and (shelves!=144 or volumes.size()!=7):fail("incomplete library "+str(shelves))
	print("CANALAVE ", "FAIL" if failed else "PASS"," transitions=",transitions," steps=",steps," shelves=",shelves," volumes=",volumes.size())
	quit(int(failed))
