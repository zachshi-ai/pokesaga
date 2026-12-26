extends "res://tools/galar_visit.gd"
## Visit both sides of each foyer via its street and staff counter. Test the
## shortcut with Boot's own route logic, including the old Turffield landing.
const League=preload("res://core/galar_league_gyms.gd")
const HALLS={1:"turffield_pitch_room",2:"hulbury_hall_room",4:"stow_hall_room",
		5:"ballonlea_fairy_room",6:"circhester_hall_room",7:"spikemuth_club_room"}
var blocked:=0
var readings:=0
var returns:=0
var previous:=0
var editions:=0

func flags(n:int,ver:String)->Dictionary:
	var f={"g_version":ver,"g_started":true,"g_starter":813,"g_band":true,"g_milo":true,
		"g_bridge_hop":true,"g_silicobra":true,"g_mural":true,"g_hop_seven":true,"g_gym_ready":true}
	for i in range(1,n):f["g_badge_"+str(i)]=true
	return f

func cross_gate(at:Vector2i,d:Vector2i,expected:String,where:Vector2i)->bool:
	if not walk(at-d):return false
	passage={}
	if not world.step(d):issue("cannot reach "+str(at));return false
	world.tick_walk(1.)
	steps+=1
	if passage.is_empty():issue("no warp "+str(at));return false
	game._do_warp(passage)
	world.finish_walk()
	if world.map_data.id!=expected or world.player_pos!=where or world.is_blocked(where):
		issue("destination "+str([expected,world.map_data.id,world.player_pos,game._last_dialog_lines()]));return false
	passage={}
	current=expected
	transitions+=1
	return true

func visit(n:int,ver:String)->void:
	var id:String="galar_"+HALLS[n]
	var map:Dictionary=db.load_map("galar",id)
	var street:String=map.warps[0].to.map
	var hall:Vector2i=vec(map.spawn)
	var pitch:String="galar_turffield_pitch" if n==1 else League.id(n,"pitch")
	var top:Dictionary=map.warps[-1]
	var ready:String="g_gym_registered" if n==1 else League.key(n,"ready")
	var cleared:String="g_gym_mission" if n==1 else League.key(n,"mission")
	game._flags().clear()
	enter(street,flags(n,ver))
	if not door(id,Vector2i.UP):return
	if world.player_pos!=hall or world.bike or world.surfing:issue("entry")
	if n in [1,5,7]:
		if world.street_landing(Vector2i(6,8),false)!=hall:issue("south mat")
		if world.street_landing(Vector2i(6,1 if n==1 else 4),false)!=Vector2i(11,4):issue("old return")
		previous+=2
	if n in [4,6]:
		var graphic:String=world.map_data.hoenn_art.scene[0]
		if graphic.ends_with("_shield.png")!=(ver=="shield") or not ResourceLoader.exists(graphic):issue("wrong team "+graphic)
		editions+=1
	if not walk(Vector2i(11,8)):return
	await photo(str(n)+ver)
	if not store_here():return
	if not walk(vec(top.at)+Vector2i.DOWN):return
	game.held_dir="up"
	game.run_held=true
	game._do_warp(top.to)
	if world.map_data.id!=id or game._dialogs.is_empty() or game.run_held or game.held_dir!="":
		issue("admitted before ready "+str(n));return
	game._close_all_dialogs()
	blocked+=1
	if n>1:scene({ready:true})
	var desk:=vec(map.arena_desk)
	var leader:String=League.section(n,game._flags()).leader if n>1 else "登记"
	if not read_at(desk.x,desk.y+2,leader):return
	if not game._flags().get(ready,false):issue("registration");return
	if n==1 and not read_at(17,4,"0 / 4"):return
	readings+=1
	# A won challenge should now go straight to the pitch and back to
	# the north end of this foyer, including in a restored save.
	scene({cleared:true,"g_badge_%d"%n:true})
	if not read_at(desk.x,desk.y+2,"已经" if n>1 else "徽章"):return
	if not cross_gate(vec(top.at),Vector2i.UP,pitch,Vector2i(14,24)):return
	var south:=vec(world.map_data.warps[0].at)
	if not cross_gate(south,Vector2i.DOWN,id,Vector2i(11,4)):return
	if not door(street,Vector2i.DOWN):return
	if world.player_pos!=vec(map.warps[0].to.at):issue("wrong block")
	returns+=1

func run()->void:
	await begin("galar")
	for n in HALLS:
		for v in (["sword","shield"] if n in [4,6] else ["sword"]):
			await visit(n,v)
			if problems:break
		if problems:break
	if returns!=8 or saved!=8 or readings!=8 or blocked!=8 or editions!=4 or previous!=6:issue("coverage")
	print("ARENA HALLS ","PASS" if not problems else "FAIL"," steps=",steps," transfers=",transitions,
		" desks=",readings," blocked=",blocked," shortcuts=",returns," editions=",editions," old=",previous," saves=",saved," problems=",problems)
	await done()
