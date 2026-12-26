extends "res://tools/test_marsh_boardwalk.gd"
## Directed circuit, all six platforms. Use the ticket office and A
## action. No placement between rides, even across the same bank.
const ROUTE:=[6,3,1,3,4,3,5,3,2,3,6,1,4,1,5,1,2,1,6,4,5,4,2,4,6,5,2,5,6,2,6]
const CELLS:=[Vector2i(30,7),Vector2i(5,7),Vector2i(30,17),Vector2i(5,17),Vector2i(30,11),Vector2i(5,11)]
var views:=""
var rides:=0
var skips:=0
var checks:=0
var stops:={}
var frames:=0
var sight:=0
var observed:=""

func shot(key:String)->void:
	if views.is_empty() or not issues.is_empty():return
	await process_frame
	await RenderingServer.frame_post_draw
	if root.get_texture().get_image().save_png(views+"/"+key+".png")!=OK:report("image "+key)

func kiosk():
	world.facing="up"
	game._on_action()
	var ui=game.menu_layer.get_node_or_null("WetlandLine")
	if ui==null or game.panel_open!=1:
		report("no tram at "+str(world.player_pos))
	return ui

func allowance(a:Dictionary,b:Dictionary)->bool:
	return int(a.get("balls",-1))==int(b.balls) and int(a.get("steps",-1))==int(b.steps)

func ride(n:int)->void:
	if not issues.is_empty():return
	var start:Vector2i=world.player_pos
	var platform:int=world.map_data.hoenn_art.wetland_stop.platform
	var ui=kiosk()
	if not issues.is_empty():return
	if not stops.has(platform):
		for i in range(1,7):
			var card=ui.find_child("Stop%d"%i,true,false)
			var note:String=card.get_child(-1).text
			if (observed in note)!=(i==sight) or (i!=sight and ("发现" in note or "本站 · " in note)):
				report("daily survey "+str(i)+" "+note);return
		await shot("menu%d"%platform)
		ui.handle_back()
		if game.panel_open or world.player_pos!=start:report("cancel");return
		stops[platform]=true
		await process_frame
		ui=kiosk()
		if not issues.is_empty():return
	var button=ui.find_child("Stop%d"%n,true,false)
	if not button or not button.is_visible_in_tree():report("missing platform "+str(n));return
	var permit:Dictionary=game.save_data.s_marsh.duplicate()
	button.pressed.emit()
	ui.set_process(false)
	var early:=n==1 and platform!=3
	var late:=n==6 and platform!=3
	if early or late:
		ui._process(0.54 if early else 1.6)
		ui.handle_back()
		skips+=1
	else:
		for i in range(55):
			ui._process(.05)
			if ui.finished:break
			var leg:int=n if ui.transferred else platform
			if not is_instance_valid(ui.car):report("missing coach");return
			if ui.car.position.x!=(544 if leg%2 else 32):report("coach off track");return
			if leg<=2 and ui.car.position.y<66:report("north stop");return
			if leg>=5 and ui.car.position.y>254:report("south stop");return
			if not ui.transferred and world.player_pos!=start:report("moved early");return
			if int(world.map_data.hoenn_art.wetland_stop.platform)!=leg or world.walking:
				report("wrong phase");return
			if rides==0 and i in [9,12,17,38,41]:await shot("ride%d"%i)
			frames+=1
	if not ui.finished or game.panel_open or world.walking or not world._player_sprite.visible:
		report("controls not restored");return
	current=world.map_data.id
	if world.player_pos!=CELLS[n-1] or int(world.map_data.hoenn_art.wetland_stop.platform)!=n:
		report("wrong station "+str([platform,n,current,world.player_pos]));return
	if not world.object_at(world.player_pos).is_empty() or world.wild_tile_here() or world.is_blocked(world.player_pos):
		report("landing occupied");return
	if permit!=game.save_data.s_marsh:report("charged steps on ride");return
	var save:Dictionary=Save.load_game()
	if save.map!=current or vec(save.pos)!=world.player_pos or not allowance(save.get("s_marsh",{}),permit):
		report("wrong saved landing "+str([save.map,save.pos,current,world.player_pos,save.get("s_marsh"),permit]));return
	await process_frame
	rides+=1
	if rides%5==0:
		game._restore_from_save()
		world.finish_walk()
		if world.player_pos!=CELLS[n-1] or not allowance(game.save_data.get("s_marsh",{}),permit):report("lost visit");return
		checks+=1
		await process_frame

func binoculars()->void:
	begin("pastoria_city_observatory_gate_1f",Vector2i(5,10))
	game.save_data.money=900
	game.rng.seed=17541
	if not seek(10,8):return
	crossing(Vector2i.LEFT,"pastoria_city_observatory_gate_2f",7,8)
	if not seek(6,4):return
	world.facing="up"
	game._on_action()
	if not game.panel_open:report("binoculars missing");return
	var button:Button
	for child in game.menu_layer.get_child(-1).find_children("*","Button",true,false):
		if "观察" in child.text:button=child
	if button==null:report("no survey option");return
	button.pressed.emit()
	if game.save_data.money!=800 or game._dialogs.is_empty():report("no observation");return
	var log:Dictionary=game.save_data.get("s_marsh_daily",{})
	if log.get("seen",{}).size()!=1:report("absent observation");return
	sight=int(log.seen.keys()[0])
	observed=db.species_of(int(log[str(sight)])).name
	if not observed in str(game._dialogs.back().lines):report("lens mismatch");return
	var other:=sight%6+1
	Side.daily_marsh(game,other)
	if log.seen.size()!=1:report("exposed unseen species");return
	game._close_all_dialogs()
	if not seek(7,8):return
	crossing(Vector2i.RIGHT,"pastoria_city_observatory_gate_1f",10,8)
	if not seek(5,10):return
	permit_steps=0

func walk_park()->void:
	for opt in OS.get_cmdline_user_args():
		if opt.begins_with("--snap="):views=opt.trim_prefix("--snap=")
	binoculars()
	if not issues.is_empty():return
	purchase(false)
	if not issues.is_empty():return
	world.finish_walk()
	if not seek(5,11):return
	await shot("south")
	for n in ROUTE.slice(1):
		if not issues.is_empty():return
		await ride(n)
	if not issues.is_empty():return
	if rides!=30 or stops.size()!=6:report("circuit")
	if not seek(4,22):return
	if int(game.save_data.s_marsh.steps)!=500-permit_steps:report("fare")
	crossing(Vector2i.DOWN,"pastoria_city_observatory_gate_1f",5,2)
	if game.save_data.has("s_marsh"):report("retained permit")
	print("MARSH TRAM lens=",sight,"/",observed," rides=",rides," stops=",stops.size()," frames=",frames," skips=",skips," reloads=",checks)
