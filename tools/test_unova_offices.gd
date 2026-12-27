extends "res://tools/test_unova_stations.gd"
## Board from the street and take the doors in both directions. On a
## middle floor the outgoing and incoming lift pads must be distinct.
const ADDRESSES=[[44,0,41,68,R],[47,34,24,46,R],[49,32,11,42,L],[53,35,19,46,R],
	[54,34,8,32,L],[56,31,7,32,L],[58,32,20,36,R],[60,32,20,43,R]]
var elevators:=0
var classes_given:=0
var calls:=0
var rendezvous:=0
var receptions:=0

func floor_name(n:int)->String:
	return "castelia_plasma" if era=="bw" and n==48 else zone(n)

func ride(x:int,target:int,pad:int)->void:
	if not seek(x,3):return
	var edge:Dictionary=world.warp_at(Vector2i(x,2))
	if edge.get("source_warp","")!="elevator":report("unmarked lift");return
	leave(U,floor_name(target),pad,3)
	if world.facing!="down":report("not facing the room");return
	if world.walking or not world._npc_at(Vector2i(pad,3)).is_empty():report("unclear lift")
	elevators+=1

func cafe()->void:
	if not present(5,4,era+"_meloetta"):return
	if not seek(5,5):return
	act("up")
	if game.save_data.party[0].moves.has(547):report("wrong pupil")
	var member=load("res://core/party.gd").make(648,55,[33])
	game.save_data.party=load("res://core/party.gd").compact([game.save_data.party[0],member])
	world.facing="up"
	game._on_action()
	press(member.name+"  Lv.55","传授")
	game._close_all_dialogs()
	resume()
	if not game.save_data.party[1].moves.any(func(m):return int(m)==547):report("no lesson "+str(game.save_data.party[1].moves));return
	world.facing="up"
	game._on_action()
	if game._dialogs.is_empty():report("taught partner offered again after reload");return
	game._close_all_dialogs()
	classes_given+=1
	game.save_data.party=[game.save_data.party[0]]

func open_house(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_starter":495,"u1_badge_1":true,
		"u1_skull_back":true,"u1_port":true,"u1_munna_back":late,"u1_ghetsis":late,
		"u2_started":late,"u2_starter":501,"u2_badge_1":late,"u2_badge_2":late,"u2_ferry":late,
		"u2_badge_3":late,"u2_badge_4":late,"u2_charles":late,"u2_rood":late,"u2_champion":late},true)
	for address in ADDRESSES:
		if not issues.is_empty():return
		var n:int=address[0]
		var outer:String=zone(address[1]) if address[1] else "castelia"
		var x:int=address[2]
		var y:int=address[3]
		load_walk(outer,Vector2i(x,y))
		var mat:=4 if n==53 else 6
		var landing:=9 if n==53 else 11
		leave(address[4],zone(n),mat,landing)
		if n==53:
			await cafe_photo()
			cafe()
		else:
			if n==56 and not late:
				person(6,9,"u1_munna_back")
				seek(6,10)
				await photo("hideout")
				if world._npc_at(Vector2i(8,9)).get("name")!="艾莉丝":report("wrong guide")
				progress("u1_munna_back")
				for tile in [[6,9],[8,9],[5,5],[9,5],[9,9],[7,5]]:
					if not world._npc_at(vec(tile)).is_empty():report("crowd remained")
				rendezvous+=1
			ride(6,n+1,6)
			if n==44 or (late and n==56):
				seek(6,4)
				await photo("lifts"+str(n))
				resume()
				var upper:=5 if n==44 else 7
				ride(upper,46 if n==44 else 494,6)
				seek(7,11)
				ride(6,n+1,upper)
			ride(6,n,6)
		pass_at(mat,landing,D,outer,x,y)
		calls+=1
	if late:
		for i in 4:
			if not issues.is_empty():return
			var point:=vec([[15,29],[29,45],[11,54],[41,30]][i])
			load_walk("driftveil",point)
			leave(U,zone(100+i),6,12)
			if not world.is_desk(Vector2i(7,4)):report("missing desk");return
			if not seek(7,5):return
			world.facing="up"
			world._sync_player()
			world.step_interact()
			if world.last_npc.get("name","")!="前台" or not str(world.last_npc.get("lines",[])).contains("电梯"):
				report("wrong receptionist "+str(i)+" "+str(world.last_npc));return
			world.last_npc={}
			world.last_event=""
			game._on_action()
			if game._dialogs.is_empty():report("silent desk");return
			if snapshots!="":
				for tick in 67:await process_frame
			await photo("reception"+str(i))
			game._close_all_dialogs()
			receptions+=1
			if not i:
				if not present(5,8,"b2_tutor_red"):return
				seek(5,9)
				await photo("hotel")
			ride(2,543+2*i,2)
			read_at([10,7,10,6][i],3,"up")
			if i==0:read_at(4,10,"up")
			await photo("middle"+str(i))
			ride(1,544+2*i,2)
			read_at([10,10,5,9][i],3,"up")
			if i==1:read_at(6,10,"up")
			if i==2:read_at(9,5,"up")
			await photo("upper"+str(i))
			seek(4,8)
			resume()
			ride(2,543+2*i,1)
			ride(2,100+i,2)
			pass_at(6,12,D,"driftveil",point.x,point.y)
			calls+=1

func cafe_photo()->void:
	if seek(5,5):await photo("cafe")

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
	await open_house(false)
	if issues.is_empty():await open_house(true)
	Save.clear_test_slot()
	if receptions!=4 or elevators!=50 or classes_given!=2 or calls!=20 or rendezvous!=1 or transitions!=90:report("incomplete")
	print("UNOVA OFFICES ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" addresses=",calls," desks=",receptions," lifts=",elevators," classes_given=",classes_given," hideout=",rendezvous," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
