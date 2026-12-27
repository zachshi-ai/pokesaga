extends "res://tools/test_unova_districts.gd"
## Exercise gates at each progress state, then physically cross them.
## Combat results here are fixtures. test_unova_journey.py plays the battles.
const STEPS={
	"marshal":[42,42,Vector2i.RIGHT,17,8],
	"grimsley":[24,34,Vector2i.UP,18,8],
	"caitlin":[38,34,Vector2i.UP,18,9],
	"shauntal":[20,42,Vector2i.LEFT,18,8]
}
var seen:=0
var restores:=0
var notices:=0
var victories:=0
var prefix:=""
var readings:=0
var marks:=0
var rosters:=0

func cabinet(x:int,y:int)->Array:
	if not seek(x,y):return []
	world.facing="up"
	game._on_action()
	if game._dialogs.is_empty():
		report("no cabinet at "+str(world.player_pos))
		return []
	var pages:Array=game._dialogs[-1].lines.duplicate()
	game._close_all_dialogs()
	readings+=1
	return pages

func record(label:String,number:int,x:int,y:int,complete:bool)->void:
	var pages:=cabinet(x,y)
	if not str(pages).contains(label):report("wrong archive "+str(pages));return
	if not complete:
		if pages.size()!=1 or not str(pages[0]).contains("留了位置"):report("used unrelated record")
		return
	if pages.size()!=13:report("truncated party "+str(pages));return
	for i in 12:
		var name:=("◇ " if i==0 else "★ " if i==11 else "")+"伙伴%d"%int(number+i)
		if not str(pages[i+1]).begins_with(name+"　Lv."):report("party order "+str(pages));return
	rosters+=1

func champions(late:bool,rematch:bool)->void:
	var y:=59 if late else 26
	for i in 4:
		var page:=cabinet([7,11,21,25][i],y)
		if not str(page).contains(["婉龙","越橘","嘉德丽雅","连武"][i]) or not str(page).contains("本轮已获胜"):
			report("wrong medal "+str(page));return
		marks+=1
	record("阿戴克",10,4,y,rematch or late)
	if late:record("艾莉丝",30,28,y,rematch)
	elif not str(cabinet(28,y)).contains("中央的红毯"):report("guide")
	if not rematch:
		# Register through the same path as the real end-of-chapter award.
		# Keep the shared Unova slot deliberately different from either party.
		var old:Array=game.save_data.party
		game.save_data.party=[]
		for i in 12:
			var mon:Dictionary=load("res://core/party.gd").make(i+1,50+i,[33])
			mon.name="伙伴%d"%int(i+(30 if late else 10))
			mon.shiny=i==0 or i==11
			mon.shiny_kind="square" if i==0 else "star"
			game.save_data.party.append(mon)
		game.johto_league.register_team(game.save_data,"unova_"+era)
		game.save_data.party=old
		reload_here()
		if late:record("艾莉丝",30,28,y,true)
		else:record("阿戴克",10,4,y,true)

func reload_here()->void:
	if not issues.is_empty():return
	var point:Vector2i=world.player_pos
	var lamps:String=world.terrain_phase
	if not game._manual_save():report("save")
	game._restore_from_save()
	if world.map_data.id!=current or world.player_pos!=point or world.terrain_phase!=lamps:
		report("bad restore "+str(point)+" -> "+str(world.player_pos))
	else:restores+=1

func barred(x:int,y:int)->void:
	if not seek(x,y):return
	if not world.step(Vector2i.UP):report("no passage "+str(world.player_pos))
	world.tick_walk(1.)
	game._close_all_dialogs()
	if world.map_data.id!=current:report("premature passage")
	else:denied+=1
	seek(x,y)

func board(count:int)->void:
	if not seek(30,46):return
	world.facing="left"
	world._check_talk()
	var words:String=world.last_obj.get("text","")
	if world.terrain_phase.count("1")!=count or words.is_empty() or ("冠军之阶" in words)!=(count==4):
		report("lamps "+world.terrain_phase+" "+words)
	else:notices+=1

func room(key:String,rematch:bool)->void:
	var row:Array=STEPS[key]
	if not seek(row[0],row[1]):return
	leave(row[2],"e4_"+key,15,29)
	await preload("walk_photo.gd").save(self,era+"-"+key+"-in")
	if era=="bw":
		seek(15,26)
		leave(Vector2i.UP,"e4_"+key,row[3]-1,row[4]+1)
		if key=="grimsley":reload_here()
	var contact:=Vector2i(15,9)
	if era=="bw" and key=="marshal":contact=Vector2i(15,11)
	if era=="bw" and key=="caitlin":contact=Vector2i(13,7)
	if not seek(contact.x,contact.y):return
	await preload("walk_photo.gd").save(self,era+"-"+key+"-stage")
	var flag:=prefix+("again_" if rematch else "")+key
	if not world.npcs.any(func(n):return n.get("role","")==flag):report("missing actor "+flag)
	game._flags()[flag]=true
	world.refresh_story_actors(game._flags())
	victories+=1
	if era=="bw":
		seek(row[3],row[4]+1)
		leave(Vector2i.UP,"e4_"+key,15,26)
	seek(15,29)
	leave(Vector2i.DOWN,era+"_zone_137",row[0],row[1])

func challenge_round(period:String,rematch:bool)->void:
	if not issues.is_empty():return
	era=period
	var late:=era=="b2"
	prefix="u2_" if late else "u1_"
	game._flags().merge({"u1_started":true,"u1_last_rival":true,"u1_ghetsis":late or rematch,"u1_memory":false,
		"u2_started":late,"u2_ghetsis":late,"u2_rival_road":late,"u2_champion":rematch and late},true)
	for n in range(1,9):game._flags()[prefix+"badge_"+str(n)]=true
	for key in STEPS:
		game._flags()[prefix+key]=rematch
		game._flags()[prefix+"again_"+key]=false
	game._flags()[prefix+"league"]=rematch
	db.set_unova_era(era)
	world.taken=game._flags()
	current="unova_league"
	world.load_map(db.load_map("unova",current))
	world.refresh_story_actors(game._flags())
	world.warp_to(Vector2i(28,57))
	world.finish_walk()
	world.running=true
	await preload("walk_photo.gd").save(self,era+"-plaza-south")
	seek(18,48)
	leave(Vector2i.UP,era+"_zone_146",6,18)
	leave(Vector2i.DOWN,"league",18,48)
	if not rematch:
		barred(31,46)
		if not seek(30,48):return
		await preload("walk_photo.gd").save(self,era+"-checkin")
		world.facing="up"
		game._on_action()
		game._close_all_dialogs()
		if not game._flags().get(prefix+"league",false):report("checker")
	seek(31,46)
	leave(Vector2i.UP,era+"_zone_137",30,49)
	var turn:=0
	var order:=STEPS.keys()
	if rematch:order.reverse()
	for k in order:
		board(turn)
		barred(31,46)
		await room(k,rematch)
		turn+=1
		if turn==2:reload_here()
	board(4)
	seek(31,46)
	leave(Vector2i.UP,era+"_zone_138",30,80)
	seek(30,94)
	for x in [28,35]:
		if not seek(x,91):return
		world.facing="up"
		game._on_action()
		if game._dialogs.is_empty():report("no terrace sign")
		game._close_all_dialogs()
	seek(31,3)
	leave(Vector2i.UP,"champion_room",16,60 if late else 28)
	await preload("walk_photo.gd").save(self,era+"-entry")
	champions(late,rematch)
	if late:
		seek(16,35)
		await preload("walk_photo.gd").save(self,era+"-champion")
		seek(16,60)
	else:
		seek(16,9)
		await preload("walk_photo.gd").save(self,era+"-champion")
		if not rematch:
			barred(15,2)
			game._flags().u1_castle_rises=true
			world.refresh_story_actors(game._flags())
			seek(15,2)
			leave(Vector2i.UP,"bw_zone_139",30,32)
			seek(30,12)
			leave(Vector2i.UP,"ns_castle_entry",25,19)
			seek(42,4)
			seek(25,19)
			leave(Vector2i.DOWN,"bw_zone_139",30,12)
			seek(30,32)
			leave(Vector2i.DOWN,"champion_room",15,2)
		seek(16,28)
	if rematch:
		# This also runs when the hall-of-fame award is granted.
		load("res://core/unova_campaign.gd")._clear_league(game._flags(),2 if late else 1,true)
		world.refresh_story_actors(game._flags())
		reload_here()
		var y:=59 if late else 26
		if not str(cabinet(7,y)).contains("还没有取得"):report("stale medal")
		else:marks+=1
		record("阿戴克",10,4,y,true)
		seek(16,60 if late else 28)
	leave(Vector2i.DOWN,era+"_zone_138",31,3)
	seek(30,80)
	leave(Vector2i.DOWN,era+"_zone_137",31,46)
	if rematch:
		board(0)
		barred(31,46)
	seek(30,49)
	leave(Vector2i.DOWN,"league",31,46)
	seek(28,57)
	seen+=1

func run()->void:
	db=root.get_node("Data")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57,127])]
	world=game.world
	game.save_data.hall_of_fame={"unova":[{"name":"不应出现","level":1}]}
	for period in ["bw","b2"]:
		await challenge_round(period,false)
		await challenge_round(period,true)
	Save.clear_test_slot()
	if seen!=4 or denied!=21 or notices!=22 or victories!=16 or restores!=10 or readings!=30 or rosters!=8 or marks!=18:report("incomplete circuit")
	print("UNOVA LEAGUE ", "PASS" if issues.is_empty() else "FAIL", " steps=",steps,
		" crossings=",transitions," doors=",victories," board=",notices," locked=",denied," saves=",restores," readings=",readings," rosters=",rosters," marks=",marks)
	quit(0 if issues.is_empty() else 1)
