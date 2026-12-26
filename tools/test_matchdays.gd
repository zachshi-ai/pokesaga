extends "res://tools/galar_visit.gd"
## A walk from the reception mat up to the leader, out on the cleared
## course and back into each postgame rescue. Include both regional rosters.
const Gyms=preload("res://core/galar_league_gyms.gd")
const HALLS=["","turffield_pitch_room","hulbury_hall_room","motostoke_stadium","stow_hall_room",
	"ballonlea_fairy_room","circhester_hall_room","spikemuth_club_room","hammerlocke_castle_room"]
const RESCUE=["","grass","water","fire","stow","fairy","circhester","","hammer"]
var signs_seen:=0
var matches:=0
var raids:=0
var stages:=0
var returns:=0
var routes:=0

func links(source:String,dest:String)->Dictionary:
	var map:Dictionary=db.load_map("galar",source)
	for w in map.warps:
		if w.to.map==dest:return w
	issue("missing door "+source+" -> "+dest)
	return {}

func cross_aisle(dest:String,way:Vector2i,expect:String,at:Vector2i)->bool:
	var go:=links(current,dest)
	if go.is_empty() or not walk(vec(go.at)-way):return false
	passage={}
	if not world.step(way):issue("no step");return false
	world.tick_walk(1.)
	steps+=1
	if passage.get("map")!=dest:issue("wrong exit "+str(passage));return false
	game._do_warp(passage)
	passage={}
	world.finish_walk()
	if world.map_data.id!=expect or world.player_pos!=at or world.is_blocked(at):
		issue("landing "+str([expect,at,world.map_data.id,world.player_pos,game._last_dialog_lines()]))
		return false
	current=expect
	transitions+=1
	return true

func notice(value:String)->bool:
	var board:=Vector2i.ZERO
	for o in world.objects:
		if o.has("match_card"):board=vec(o.at)
	if board==Vector2i.ZERO:issue("no board");return false
	if not read_at(board.x,board.y+1,value):return false
	signs_seen+=1
	return true

func test(n:int,ver:String)->void:
	var hall:String="galar_"+HALLS[n]
	var pitch:="galar_turffield_pitch" if n==1 else Gyms.id(n,"pitch")
	var mission:="galar_turffield_mission" if n==1 else Gyms.id(n,"mission")
	var who:String=Gyms.section(n,{"g_version":ver}).leader if n>1 else "亚洛"
	var role:="g_fac_leader" if n>1 else "galar_milo"
	var badge:="g_badge_%d"%n
	var flags:={"g_started":true,"g_version":ver,"g_starter":813,"g_band":true,"g_milo":true,"g_leon_card":true,
			"g_ceremony":true,"g_registration":true,"g_bridge_hop":true,"g_silicobra":true,"g_mural":true,
			"g_hop_seven":true,"g_gym_ready":true,"g_gym_registered":true,"g_gym_mission":true,"g_north_bede":true}
	for i in range(1,n):flags["g_badge_%d"%i]=true
	flags[Gyms.key(n,"mission")]=true
	flags[Gyms.key(n,"ready")]=true
	game._flags().clear()
	enter(hall,flags)
	var back:=vec(links(mission,hall).to.at)
	for phase in 2:
		if not cross_aisle(mission,Vector2i.UP,pitch,Vector2i(14,24)):return
		if bool(world.map_data.galar_power_spot)!=(n!=7):issue("power spot")
		if phase==0:
			if not notice(who) or not notice("双打" if n==8 else "没有能量点" if n==7 else "极巨化"):return
			if not walk(Vector2i(14,12)):return
			world.facing="up"
			world.step_interact()
			var npc:Dictionary=world.last_npc
			if npc.get("name","")!=who or npc.get("role","")!=role:issue("wrong leader");return
			var view:Sprite2D=world._npc_nodes[world.npcs.find(npc)*2+1]
			if view.get_meta("atlas_identity","")!=who:issue("stand-in sprite");return
			if not store_here():return
			await photo(str(n)+ver)
			matches+=1
			scene({badge:true})
			clear_at(14,11)
			if not notice("已获得"):return
		else:
			if not notice("已获得"):return
			if n!=7:
				var key:String="g_raid_"+RESCUE[n]
				var row:=load("res://core/galar_later.gd").data().events.filter(func(e):return e.id==key)[0] as Dictionary
				var recent:={}
				for req in row.require:recent[req]=true
				scene(recent)
				if not notice("疏散"):return
				if not face(vec(row.at),"role",key):return
				for a in row.guests:
					var guest:=vec(a.at)
					var identity:String=world._npc_at(guest).get("role","")
					if not identity.begins_with(key+"_guest") or not face(guest,"role",identity):issue("absent guest");return
				if n in [1,2,5]:await photo("raid"+str(n))
				scene({key:true})
				for a in [row]+row.guests:clear_at(a.at[0],a.at[1])
				if not notice("已获得"):return
				raids+=1
			returns+=1
		if not cross_aisle(mission,Vector2i.DOWN,hall,back):return
		stages+=1
	routes+=1

func run()->void:
	await begin("galar")
	for n in range(1,9):
		for v in (["sword","shield"] if n in [4,6] else ["sword"]):
			await test(n,v)
			if problems:break
		if problems:break
	if stages!=20 or matches!=10 or raids!=9 or saved!=10 or returns!=10 or signs_seen!=58 or transitions!=40:issue("coverage")
	print("MATCH DAYS ","PASS" if not problems else "FAIL"," steps=",steps," gates=",transitions," signs=",signs_seen,
		" battles=",matches," rescues=",raids," cast=",casts," retired=",retired," saves=",saved," issues=",problems)
	await done()
