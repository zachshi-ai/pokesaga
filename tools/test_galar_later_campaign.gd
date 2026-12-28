extends SceneTree

var failures:=PackedStringArray()
var campaign
var later
var db

class Probe:
	var world: Dictionary
	var flags: Dictionary
	func _flags() -> Dictionary:return flags

func _initialize() -> void:
	call_deferred("run")

func check(ok: bool, why: String) -> void:
	if not ok:failures.append(why)

func check_member(mon: Dictionary, context: String) -> void:
	var sid:=int(mon.species)
	check(db.species_of(sid).get("id",0)==sid,context+" species "+str(sid))
	var form:=str(mon.get("form",""))
	check(form=="" or not db.form_of(sid,form).is_empty(),context+" "+str(sid)+" has missing form "+form)
	for mv in mon.get("moves",[]):
		check(not db.move_of(int(mv)).is_empty(),context+" move "+str(mv))

func story(version: String, starter: int) -> void:
	var p:=Probe.new()
	p.flags={"g_started":true,"g_version":version,"g_starter":starter,"g_badge_1":true,"g_partner":true,"a_champion":true,"h_champion":true}
	for e in campaign.data().events:p.flags[e.id]=true
	check(campaign.gate({"region":"armor","map":"armor_dojo"},p.flags)=="","expansion blocked by mainland")
	check(campaign.gate({"map":"galar_5"},p.flags)=="","v4.64 save cannot continue")
	check(campaign.gate({"map":"galar_stadium"},p.flags)!="","foreign champions skipped cup")
	check(campaign.gate({"map":"galar_tower_summit"},p.flags)!="","early summit unlocked")
	var n:=1
	for e in later.data().events:
		if e.get("version",version)!=version:continue
		for req in e.require:
			if str(req).begins_with("g_badge_") and not p.flags.has(req):
				n+=1
				check(req=="g_badge_"+str(n) and p.flags.has("g_gym_%d_ready"%n),e.id+" gym bypass")
				p.flags[req]=true
		var m: Dictionary=db.load_map("galar",e.map)
		p.world={"map_data":m}
		check(not m.is_empty(),e.id+" map")
		check(campaign.gate({"map":e.map},p.flags)=="",e.id+" current map gated")
		var scene: Dictionary=campaign.event(p,"talk",{"actor":e.id})
		check(scene.get("id","")==e.id,e.id+" trigger")
		if scene.is_empty():continue
		var visible: Array=campaign.roster(m,p.flags,m.npcs)
		if e.map=="galar_tower_summit":
			var sky:=visible.filter(func(a):return Vector2i(a.at[0],a.at[1])==Vector2i(14,7))
			match e.id:
				"g_eternatus","g_eternamax","g_eternatus_caught":
					check(sky.size()==1 and sky[0].name=="无极汰那",e.id+" missing Eternatus")
					if sky.size()==1:
						var who:=preload("res://core/galar_cast.gd").character(sky[0])
						check(who==("eternamax" if e.id=="g_eternamax" else "无极汰那"),e.id+" wrong field form")
				"g_wolf_rage":
					check(sky.size()==1 and sky[0].name==("藏玛然特" if version=="sword" else "苍响"),version+" rampaging wolf")
				"g_wolf_caught":
					check(sky.is_empty() and scene.who==("苍响" if version=="sword" else "藏玛然特"),version+" second wolf")
		var speaker: Array=visible.filter(func(a):return a.get("role","")==e.id)
		check(speaker.size()==1,e.id+" speaker count")
		if speaker.size():
			check(speaker[0].name==scene.who and "@" not in scene.who,e.id+" identity")
			var blocked:=visible.map(func(a):return Vector2i(a.at[0],a.at[1]))
			var at:=Vector2i(e.at[0],e.at[1])
			var choices: Array=[Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]
			check(choices.any(func(v):
				var c:Vector2i=at+v
				return c not in blocked and c.x>=0 and c.y>=0 and c.y<m.tiles.size() and c.x<m.tiles[c.y].size() and int(m.tiles[c.y][c.x]) not in [1,2,6,7]),e.id+" has no approach")
		for step in scene.steps:
			if not step.has("battle"):continue
			var team: Dictionary=campaign.team(step.battle,p.flags)
			for mon in team.team+team.get("ally_team",[]):check_member(mon,e.id)
			if e.id=="g_champion":
				check(int(team.team[-1].species)==6 and team.galar_gmax and team.team.size()==6,"Leon Charizard")
			if e.id in ["g_eternatus","g_eternamax"]:
				check(str(db.move_of(int(team.team[0].moves[0])).key)=="DYNAMAX_CANNON","Eternatus move")
			if e.id=="g_hop_final":
				check(int(team.team[-1].species)==(888 if version=="shield" else 889),"Hop has wrong wolf "+version)
		if e.id in ["g_eternatus_caught","g_wolf_caught"]:
			var dragon:bool=e.id=="g_eternatus_caught"
			var receipt:="g_eternatus_received" if dragon else "g_wolf_received"
			var prompt:="galar_eternatus_ball" if dragon else "galar_wolf_catch"
			var partner:String="无极汰那" if dragon else scene.who
			var speaker_name:="赫普" if dragon else "索妮亚"
			p.flags[receipt]=true
			var resumed:Dictionary=campaign.event(p,"talk",{"actor":e.id})
			var present:Array=campaign.roster(m,p.flags,m.npcs)
			check(not present.any(func(a):return a.name==partner),e.id+" already in party")
			check(present.filter(func(a):return a.name==speaker_name and a.at==scene.at).size()==1,e.id+" missing follow-up speaker")
			check(present.filter(func(a):return a.name==speaker_name).size()==1,e.id+" duplicate speaker")
			check(resumed.who==speaker_name and resumed.steps[0].say!=scene.steps[0].say,e.id+" stale catch instructions")
			check(not resumed.steps.any(func(step):return step.has(prompt)) and resumed.steps.back().get("flag","")==e.id,e.id+" repeated prompt or dropped story flag")
			check(scene.steps[1].has(prompt),e.id+" changed original event")
		p.flags[e.id]=true
		check(campaign.event(p,"talk",{"actor":e.id}).is_empty(),e.id+" repeat")
		if e.id in ["g_eternatus_caught","g_wolf_caught"]:
			check(campaign.roster(m,p.flags,m.npcs).is_empty(),e.id+" guest remained after capture")
	check(n==8 and p.flags.has("g_champion") and p.flags.has("g_hop_final"),"unfinished story")

func field() -> void:
	var f: Dictionary=later.field_data()
	var total:=0
	for mid in f.trainers:
		var m: Dictionary=db.load_map("galar",mid)
		for n in f.trainers[mid]:
			total+=1
			var y:=int(n.at[1]);var x:=int(n.at[0])
			check(int(m.tiles[y][x]) not in [1,2,6,7],"trainer on solid "+n.name)
			for member in n.battle.team:check_member(member,n.name)
	check(total==45,"trainer count "+str(total))
	for version in ["sword","shield"]:
		var flags={"g_version":version,"g_partner":true,"g_champion":true}
		for mid in f.encounters:
			var table: Dictionary=campaign.encounters(mid,flags)
			check(not table.pool.is_empty() and table.rate>0,"empty habitat "+mid)
			for m in table.pool:
				check_member(m,mid)
				if mid in ["galar_wild_north","galar_lake_out"]:check(int(m.min)==60 and int(m.max)==60,"champion wild levels")
		var row: Dictionary=campaign.encounters("galar_5",flags)
		check(row.pool.any(func(m):return int(m.species)==(684 if version=="sword" else 682)),"missing Route 5 exclusive")
	for mid in ["galar_6","galar_8","galar_9","galar_10","galar_slope","galar_tangle","galar_lake_out"]:
		var m: Dictionary=db.load_map("galar",mid)
		for leaf in m.hoenn_art.p:
			if "/galar/habitats/" not in str(leaf[0]):continue
			check(int(m.tiles[int(leaf[2])][int(leaf[1])])==11,"visual patch lacks encounters "+mid)
	check(later.retaliate_compatible({"species_id":145,"form":"ZAPDOS_GALAR"},f),"Galarian Zapdos TM79")
	check(not later.retaliate_compatible({"species_id":145},f),"Kanto Zapdos TM79")
	check(not later.retaliate_compatible({"species_id":129},f),"Magikarp TM79")

func summit()->void:
	var world=load("res://core/world.gd").new()
	root.add_child(world)
	var m:Dictionary=db.load_map("galar","galar_tower_summit")
	world.taken={"g_started":true,"g_rose":true,"g_eternatus":true,"g_version":"sword"}
	world.load_map(m)
	var guest:=Vector2i(14,7)
	var neighbor:=Vector2i(13,7)
	check(world._npc_at(guest).get("name","")=="无极汰那","new summit guest")
	check(world.resume_footing(guest,false,1)==neighbor and not world.is_blocked(neighbor),"old occupied summit save")
	check(world.resume_footing(neighbor,false,1)==neighbor,"summit save moved twice")
	world.taken.merge({"g_eternamax":true,"g_eternatus_caught":true})
	world.refresh_story_actors(world.taken)
	check(world.resume_footing(guest,false,1)==guest and not world.is_blocked(guest),"empty summit should keep the player's location")
	world.free()
	var raid=load("res://scenes/galar_raid_ui.gd").new()
	var engine=load("res://core/battle.gd")
	raid.raid_config={"galar_raid":"eternamax"}
	root.add_child(raid)
	raid.setup([engine.make_combatant(818,65,[57])],[engine.make_combatant(890,60,[690],"ETERNATUS_ETERNAMAX")],10,[],"无极巨化无极汰那")
	check(raid.msg.text.contains("无极巨化") and not raid.msg.text.contains("派出"),"raid opponent is not a trainer")
	raid._process(2.0)
	check(raid.menu.has_node("report") and not raid.menu.has_node("flee"),"report replaces flee in raids")
	raid._on_command_kind("report")
	check(raid.report_members("a").size()==4 and raid.report.content.get_child_count()==6,"all four allies plus boss and weather")
	raid.handle_back()
	check(raid.menu.visible and raid.battle.completed_turns==0,"close report without acting")
	var header:Label=raid.enemy_hp.get_node("Name")
	var level:Label=raid.enemy_hp.get_node("Lv")
	check(header.position.x+header.size.x+4<=level.position.x and level.position.x+level.size.x<=raid.enemy_hp.get_node("Track").position.x+160,"name and level separation")
	check(raid.helper_bar.get_child_count()==3,"helper count")
	for i in raid.helper_bar.get_child_count():
		var image:Texture2D=raid.helper_bar.get_child(i).texture
		var ally:Dictionary=raid.battle.allies[i]
		var expected:=preload("res://core/dex_art.gd").texture(int(ally.species_id),str(ally.form),false)
		check(image is AtlasTexture and image.atlas==expected.atlas and image.region==expected.region,"helper transparent pose "+str(i))
	raid.free()

func run() -> void:
	campaign=load("res://core/galar_campaign.gd")
	later=load("res://core/galar_later.gd")
	db=root.get_node("Data")
	check(db.load_core_tables(),"database")
	for version in ["sword","shield"]:
		for starter in [810,813,816]:story(version,starter)
	field()
	summit()
	for error in failures:push_error(error)
	print("GALAR LATER CAMPAIGN ", "PASS" if failures.is_empty() else "FAIL", " | 6 version/partner routes, 45 trainers, 13 habitats, errors=",failures.size())
	quit(0 if failures.is_empty() else 1)
