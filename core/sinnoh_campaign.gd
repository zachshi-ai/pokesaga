extends RefCounted
## The field script anchors use Platinum's original x,z, including its outdoor matrix.
const BOOK := "res://content/sinnoh_campaign.json"
const INDEX := "res://content/platinum_native/index.json"
const Hoenn := preload("res://core/hoenn_campaign.gd")
const Party := preload("res://core/party.gd")
const Encounter := preload("res://core/encounter.gd")
const Side := preload("res://core/sinnoh_side.gd")
const Amity := preload("res://core/sinnoh_amity.gd")
const Villa := preload("res://core/sinnoh_villa.gd")
const STARTERS := [387,390,393]
const REMATCH := ["s_again_aaron","s_again_bertha","s_again_flint","s_again_lucian","s_again_cynthia","s_again_hall_walk","s_again_hall"]
const LEAGUE := ["s_aaron","s_bertha","s_flint","s_lucian","s_cynthia"]
static var _book: Dictionary
static var _events: Dictionary
static var _map_ids: Dictionary

static func data() -> Dictionary:
	if _book.is_empty():
		_book=JSON.parse_string(FileAccess.get_file_as_string(BOOK))
		_map_ids=JSON.parse_string(FileAccess.get_file_as_string(INDEX))
		for entry in _book.events+_book.get("postgame",[]):
			_events.get_or_add(entry.map,[]).append(entry)
	return _book

static func eligible(required: Array, flags: Dictionary) -> bool:
	for key in required:
		if not flags.get(key,false): return false
	return true

## Only the Giratina just caught here owes its form to the rift. Don't
## rewrite older specimens or a player's imported alternate forms.
static func leave_rift(save: Dictionary, previous: String, destination: String) -> void:
	const RIFT := "sinnoh_distortion_world_"
	if not previous.begins_with(RIFT) or destination.begins_with(RIFT):return
	var groups := [save.get("party",[]),save.get("box",[])]
	for box in save.get("boxes",[]):
		if box is Dictionary:groups.append(box.get("mons",[]))
	for group in groups:
		if not group is Array:continue
		for mon in group:
			if not mon is Dictionary or not mon.erase("s_rift_caught"):continue
			if int(mon.get("species_id",0))!=487 or mon.get("form","")!="GIRATINA_ORIGIN":continue
			if mon.get("held","")=="GRISEOUS_ORB":
				mon.before_held_form=""
				continue
			Party.set_form(mon,"")
			preload("res://core/dex_variants.gd").record(save,mon,true)

static func origin(map: Dictionary) -> Vector2i:
	var xy: Array=map.get("platinum_origin",[0,0])
	return Vector2i(int(xy[0]),int(xy[1]))

static func local_pos(map: Dictionary, at: Array) -> Array:
	var pos := Vector2i(int(at[0]),int(at[1]))-origin(map)
	return [pos.x,pos.y]

static func event(g, kind: String, ctx: Dictionary) -> Dictionary:
	var flags: Dictionary=g._flags()
	if not flags.get("s_started",false): return {}
	data()
	var map: Dictionary=g.world.map_data
	var original: Vector2i=g.world.player_pos+origin(map)
	if g.world is Node and map.get("source_id","") in [Villa.LODGE,Villa.RESORT]:
		var visit:=Villa.event(g,kind,ctx)
		if not visit.is_empty():return visit
	if map.get("source_id","")==Amity.PARK:
		var park:=Amity.step(g,kind,ctx)
		if not park.is_empty():return park
	elif g.world is Node and g.world.has_node("AmityCompanion"):
		Amity.stop(g)
	for entry in _events.get(map.get("source_id",""),[]):
		if flags.get(entry.id,false) or not eligible(entry.require,flags): continue
		if entry.get("until",[]).any(func(k):return flags.get(k,false)):continue
		var trigger: Dictionary=entry.trigger
		match trigger.kind:
			"talk":
				var actor: String=ctx.get("local_id",ctx.get("actor",""))
				if actor=="LOCALID_GALACTIC_HQ_DOOR_EAST":actor="LOCALID_GALACTIC_HQ_DOOR_WEST"
				if kind=="talk" and actor==trigger.actor:return entry
			"enter":
				if kind in ["step","map_enter"]: return entry
			"step","field":
				var coord := original
				if trigger.kind=="step":
					if kind not in ["step","map_enter"]: continue
				elif kind=="field":
					coord=Vector2i(ctx.at)+origin(map)
				else: continue
				for area in trigger.areas:
					if Rect2i(int(area[0]),int(area[1]),int(area[2]),int(area[3])).has_point(coord): return entry
	return {}

static func _overlay_row(id: String, stage: Dictionary) -> Dictionary:
	var sprite := "STRENGTH_BOULDER" if "BOULDER" in id else "CYRUS"
	if id.ends_with("_GIRATINA"): sprite="GIRATINA_ORIGIN"
	if stage.has("sprite"): sprite=stage.sprite
	if id.ends_with("_CYNTHIA"): sprite="CYNTHIA"
	if id.ends_with("_PORTAL"):
		return {"local_id":id,"source_id":id,"name":stage.name,"field_art":"sinnoh_rift","in_water_pose":true,"at":stage.at}
	var row:={"local_id":id,"source_id":id,"platinum_gfx":"OBJ_EVENT_GFX_"+sprite,"name":stage.name,"at":stage.at,"facing":"down"}
	if sprite=="GIRATINA_ORIGIN":
		row.field_zoom=1.25
		row.display_lift=6
	return row

static func roster(map: Dictionary, flags: Dictionary, rows: Array) -> Array:
	var header: String=map.get("source_id","")
	var arcs: Dictionary=data().actors.get(header,{})
	var hidden: Dictionary=data().initial_visibility.duplicate()
	for stage in data().changes:
		if flags.get(stage,false): hidden.merge(data().changes[stage],true)
	if flags.get("s_national_dex",false):
		hidden["FLAG_HIDE_VICTORY_ROAD_1F_COLLECTOR"]=true
		hidden["FLAG_HIDE_ROUTE_221_WORKER_WEST"]=true
		hidden["FLAG_HIDE_ROUTE_221_WORKER_EAST"]=true
	if flags.get("s_national_dex",false) and flags.get("s_fight_area_tag",false): hidden["FLAG_HIDE_FIGHT_AREA_BLOCKADE"]=true
	var departed: Dictionary={}
	var timings: Dictionary=data().get("departures",{}).get(header,{})
	for stage in timings:
		if flags.get(stage,false):departed.merge(timings[stage],true)
	# The first clear remains in the trainer card. It must not retire the
	# exit-door actor in all subsequent attempts. Both the actor and gate
	# now use the victories from the current League challenge.
	for leader in ["aaron","bertha","flint","lucian"]:
		if header=="MAP_HEADER_POKEMON_LEAGUE_"+leader.to_upper()+"_ROOM":
			var prefix: String="s_again_" if flags.get("s_champion",false) else "s_"
			departed.erase("LOCALID_EXIT_DOOR")
			hidden["FLAG_HIDE_POKEMON_LEAGUE_"+leader.to_upper()+"_ROOM_EXIT_DOOR"]=bool(flags.get(prefix+leader,false))
			break
	var originals := rows.duplicate()
	for local in arcs:
		if str(local).begins_with("DIST_WORLD_MAP_OBJECT_"):
			originals.append(_overlay_row(local,arcs[local][0]))
	var result := []
	for original in originals:
		var local := str(original.get("local_id",original.get("source_id","")))
		if header==Amity.PARK and local=="LOCALID_FOLLOWER_MON":continue
		if header=="MAP_HEADER_ROUTE_217" and local=="LOCALID_MAYLENE":continue
		if header=="MAP_HEADER_VEILSTONE_CITY_GYM" and local=="LOCALID_MAYLENE" and flags.get("s_snow_run",false) and not flags.get("s_badge_7",false):continue
		var visitor:=Villa.visibility(header,local,flags)
		if visitor==0:continue
		var row: Dictionary=original.duplicate()
		if row.get("source_script","")=="CanalaveCitySailorEldritchHouse_LittleBoy" and flags.get("s_national_dex",false) and not flags.get("s_son_cured",false):
			# Keep the bedside seat occupied throughout the quest. No one
			# materializes on top of the player when the child wakes up.
			row.cabin_rest=true
			row.display_lift=0
		if arcs.has(local):
			var active: Dictionary={}
			for stage in arcs[local]:
				if eligible(stage.require,flags) and not stage.until.any(func(k): return flags.get(k,false)):
					active=stage
					break
			if active.is_empty(): continue
			if active.has("at"):
				var native_at: Array=flags.get("s_push_"+local,active.at)
				row.at=local_pos(map,native_at)
			if not active.name.is_empty(): row.name=active.name
			row.role=local
			row.erase("battle")
			row.erase("source_trainer")
			row.erase("platinum_trainer")
			if local=="LOCALID_COUNTERPART": row.platinum_gfx="OBJ_EVENT_GFX_DAWN"
			if local=="LOCALID_SNOWPOINT_MAYLENE":row.lines=["总算暖和过来了。小菘在道馆等你呢，踩上冰面前先看好停脚的地方。"]
		elif visitor!=1 and (departed.get(local,false) or hidden.get(row.get("source_flag",""),false)) and Side.visibility(row,flags)!=1:
			continue
		result.append(row)
	if header=="MAP_HEADER_SPEAR_PILLAR_DISTORTED" and flags.get("s_distortion",false) and not flags.get("s_giratina",false):
		# Cynthia has gone ahead. A trainer who walked all the way back
		# still needs a usable entrance after the first conversation.
		var door:=_overlay_row("DIST_WORLD_MAP_OBJECT_PILLAR_PORTAL",{"name":"时空裂缝","at":[31,30]})
		door.source_script="SpearPillarDistorted_Return"
		result.append(door)
	return result

static func team(cfg: Dictionary, flags: Dictionary) -> Dictionary:
	var keys: Array=cfg.get("s_teams",[])
	var choice := STARTERS.find(int(flags.get("s_starter",0)))
	if cfg.has("s_starter_teams") and choice>=0: keys=[cfg.s_starter_teams[choice]]
	if flags.get("s_charon_arrested",false) and cfg.has("s_strong_team"):keys=[cfg.s_strong_team]
	if keys.is_empty(): return cfg
	var party := []
	for i in keys.size():
		for mon in data().teams[keys[i]]:
			var row: Dictionary=mon.duplicate()
			if keys.size()>1: row.trainer_group="first" if i==0 else "second"
			party.append(row)
	var resolved := cfg.merged({"team":party},true)
	if cfg.has("s_ally") and choice>=0: resolved.ally_team=data().teams[cfg.s_ally[choice]]
	return resolved

static func destination(target: Dictionary, flags: Dictionary, current: Dictionary) -> Dictionary:
	var header: String=current.get("source_id","")
	var mid: String=target.get("map","")
	var actual := ""
	if header=="MAP_HEADER_MT_CORONET_6F" and mid in ["sinnoh_spear","sinnoh_spear_pillar_distorted","sinnoh_spear_pillar_dialga","sinnoh_spear_pillar_palkia"]:
		actual="sinnoh_spear_pillar_distorted" if flags.get("s_spear_tag",false) and not flags.get("s_giratina",false) else "sinnoh_spear"
		if flags.get("s_champion",false) and flags.get("s_spear_history",false):
			if flags.get("s_pick_VisibleItems_MtCoronet4FRooms1And2_AdamantOrb",false) and not flags.get("s_caught_483",false): actual="sinnoh_spear_pillar_dialga"
			elif flags.get("s_pick_VisibleItems_MtCoronet4FRooms1And2_LustrousOrb",false) and not flags.get("s_caught_484",false): actual="sinnoh_spear_pillar_palkia"
	elif header=="MAP_HEADER_VERITY_LAKEFRONT" and mid in ["sinnoh_verity","sinnoh_lake_verity_low_water"]:
		actual="sinnoh_verity" if flags.get("s_valor_saturn",false) else "sinnoh_lake_verity_low_water"
	elif header=="MAP_HEADER_VALOR_LAKEFRONT" and mid in ["sinnoh_valor","sinnoh_lake_valor_drained"]:
		actual="sinnoh_lake_valor_drained" if flags.get("s_library",false) and not flags.get("s_giratina",false) else "sinnoh_valor"
	elif header=="MAP_HEADER_ACUITY_LAKEFRONT" and mid in ["sinnoh_acuity","sinnoh_lake_acuity_low_water"]:
		actual="sinnoh_acuity" if flags.get("s_verity_mars",false) else "sinnoh_lake_acuity_low_water"
	if actual.is_empty(): return target
	var variants: Dictionary=target.get("platinum_alternates",{})
	if variants.has(actual): return target.merged(variants[actual],true)
	if actual==mid: return target
	return target.merged({"map":actual},true)

static func gate(target: Dictionary, flags: Dictionary, current: Dictionary={}) -> String:
	if target.get("region","")!="sinnoh" or not flags.get("s_started",false): return ""
	var mid: String=target.get("map","")
	if mid in ["sinnoh_jubilife_city_pokecenter_b1f","sinnoh_sandgem_town_pokecenter_b1f"] and not flags.get("s_badge_1",false):
		return "地下层还没开放。拿到黑金道馆的煤炭徽章后再来吧。"
	if not flags.get("s_verity_mars",false):
		# A transferred party, or just the badge in an edited save, cannot
		# substitute for the lake event. An old save inside can still exit.
		var origin:=str(current.get("id",""))
		if mid=="sinnoh_acuity_lakefront" and origin in ["sinnoh_acuity","sinnoh_lake_acuity_low_water"]:return ""
		if mid in ["sinnoh_acuity","sinnoh_lake_acuity_low_water"] or (origin=="sinnoh_acuity_lakefront" and mid in ["sinnoh_217","sinnoh_snowpoint"]):
			return "心齐湖的博士和小光还需要帮助。可用背包里的地区转移器返回双叶镇。"
	if mid=="sinnoh_villa" and not flags.get("s_villa_deed",false):return "先在名胜区的别墅门前和原屋主见面。"
	# The hall's stage lift and east staircase are return shortcuts.
	# Test the origin too so a player who saved beyond a lock can walk out.
	if mid=="sinnoh_galactic_hq_4f" and current.get("id","")=="sinnoh_galactic_hq_hall" and not flags.get("s_hq_office",false):
		return "台上的传送装置要从办公室开启。走礼堂西边的传送台，穿过休息室再上楼。"
	if mid=="sinnoh_galactic_hq_laboratory" and current.get("id","")=="sinnoh_galactic_hq_4f" and not flags.get("s_hq_cyrus",false):
		return "实验室的传送装置还没有启动。先找赤日。"
	var rule: Dictionary=data().gates.get(mid,{})
	if not rule.is_empty() and not eligible(rule.require,flags): return rule.message
	if flags.get("s_champion",false):
		var rooms := ["aaron","bertha","flint","lucian","champion"]
		for i in range(1,rooms.size()):
			if mid in ["sinnoh_pokemon_league_"+rooms[i]+"_room","sinnoh_pokemon_league_elevator_to_"+rooms[i]+"_room"] and not flags.get(REMATCH[i-1],false):return "请先战胜上一位四天王。"
		if mid in ["sinnoh_pokemon_league_hallway_to_hall_of_fame","sinnoh_pokemon_league_hall_of_fame"] and not flags.get("s_again_cynthia",false):return "请先完成本次联盟挑战。"
		if mid.begins_with("sinnoh_battle_frontier") and not flags.get("s_fight_area_tag",false):return "先在对战区门前与阿驯组队挑战电次和大叶。"
	if current.get("region","")=="sinnoh":
		var rooms := ["aaron","bertha","flint","lucian","champion"]
		for i in rooms.size():
			if current.get("id","")=="sinnoh_pokemon_league_"+rooms[i]+"_room" and mid=="sinnoh_pokemon_league_elevator_to_"+rooms[i]+"_room":
				return "身后的门已关闭，请继续向前挑战神奥联盟。"
	return ""

static func lost_league(g, id: String) -> void:
	if id not in LEAGUE and id not in REMATCH:return
	_reset_league(g._flags())

static func _reset_league(flags: Dictionary) -> void:
	var active: Array=REMATCH if flags.get("s_champion",false) else LEAGUE
	for key in active:
		flags.erase(key)
		flags.erase("story_"+key)

static func leave_league(current: Dictionary, next: Dictionary, flags: Dictionary) -> void:
	var header: String=current.get("source_id","")
	if header==Amity.PARK and next.get("source_id","")!=Amity.PARK:flags.erase(Amity.WALKER)
	if not header.begins_with("MAP_HEADER_POKEMON_LEAGUE_") or "POKECENTER" in header: return
	var dest: String=next.get("source_id","")
	if dest.begins_with("MAP_HEADER_POKEMON_LEAGUE_") and not "POKECENTER" in dest: return
	_reset_league(flags)

static func prompt(g, act: Dictionary) -> bool:
	if act.has("sinnoh_villa_offer"):
		g._pick("接下名胜区的别墅？",["收下别墅","以后再说"],func(i):
			if i==0:g._story_step()
			else:Hoenn.abort_event(g),func():Hoenn.abort_event(g))
		return true
	if act.has("sinnoh_villa"):
		Villa.handle(g,act.sinnoh_villa,act.get("value",""))
		return true
	if act.has("sinnoh_amity"):
		Amity.handle(g,act.sinnoh_amity)
		return true
	if act.has("sinnoh_strength_pass"):
		if not g._flags().get("s_hm_4",false):
			Hoenn.abort_event(g)
			g._dialog(["你还没拿到怪力吧？去码头坐船，到钢铁岛找亚玄。"],"阿驯")
		else:g._story_step()
		return true
	if act.has("sinnoh_starter"):
		if int(g._flags().get("s_starter",0)) in STARTERS: return false
		if not Hoenn.has_room(g.save_data):
			Hoenn.abort_event(g)
			g._dialog(["先在队伍或电脑里留出一个位置，再来挑选你的伙伴。"],"山梨博士")
			return true
		g._pick("选择神奥的初始伙伴",["草苗龟","小火焰猴","波加曼"],func(i):
			var id: int=STARTERS[i]
			var mon := Party.make(id,5,Side.moves_for(id,5))
			mon.sinnoh_partner=true
			var dest: String=g._store_mon(mon)
			g._flags().s_starter=id
			g._persist()
			var message := "队伍已满，它将先在初战中与你并肩战斗，随后回到电脑箱。" if dest=="box" else "它加入了你的队伍！"
			var dlg=g._dialog([str(g.get_node("/root/Data").species_of(id).name)+"回应了你。"+message])
			dlg.closed.connect(g._story_step,CONNECT_ONE_SHOT),func():Hoenn.abort_event(g))
		return true
	if act.has("sinnoh_track"):
		_snow_track(g,act.sinnoh_track=="arrive")
		return true
	if act.has("sinnoh_pair"):
		_street_meeting(g,act.sinnoh_pair=="arrive")
		return true
	if act.has("sinnoh_walk"):
		_walk(g,act.sinnoh_walk)
		return true
	if act.has("sinnoh_quiz"):
		g._pick("你的回答",["是","否"],func(i):
			if i==0: g._story_step()
			else:
				Hoenn.abort_event(g)
				g._dialog(["再想一想，下次可以重新回答。"],"促销小丑"),func():Hoenn.abort_event(g))
		return true
	if act.has("sinnoh_egg"):
		if not Side.give_egg(g,int(act.sinnoh_egg),"s_togepi"):
			Hoenn.abort_event(g)
			return true
		return false
	if act.has("sinnoh_boulder"):
		_push_boulder(g,act.sinnoh_boulder)
		return true
	if act.has("sinnoh_repeat_hall"):
		var team_record := {"party":g.save_data.party,"flags":{}}
		g.johto_league.register_team(team_record,"sinnoh")
		var history: Array=g.save_data.get_or_add("sinnoh_hall_history",[])
		if history.is_empty():history.append(g.save_data.hall_of_fame.sinnoh.duplicate(true))
		g.save_data.s_hall_entries=int(g.save_data.get("s_hall_entries",1))+1
		history.append(team_record.hall_of_fame.sinnoh)
		if history.size()>30:history.pop_front()
		g._persist()
		var lines: Array=["神奥名人堂 · 本次优胜队伍"]
		for m in team_record.hall_of_fame.sinnoh:lines.append("%s　Lv.%d"%[m.name,m.level])
		var awards=g._dialog(lines,"神奥名人堂")
		awards.closed.connect(g._story_step,CONNECT_ONE_SHOT)
		return true
	if act.has("sinnoh_hall_team"):
		var dlg=g._dialog(g.johto_league.record_lines(g.save_data,"sinnoh"),"神奥名人堂")
		dlg.closed.connect(g._story_step,CONNECT_ONE_SHOT)
		return true
	return false

# Keep both performers two columns apart. Follow the chosen crossing
# row, then turn into the eastbound lane beyond the fountain fence.
static func _street_meeting(g,arrive:bool) -> void:
	var y:int=g.world.player_pos.y
	var path:="L".repeat(7)+"D".repeat(clampi(y-53,0,4))+"L"
	if arrive:
		g.world.facing="right"
	else:
		var turn:="U" if y>54 else "D"
		path=turn.repeat(absi(54-y))+"R".repeat(12)
	g._escort_active=true
	g.panel_open+=1
	g.held_dir=""
	g.run_held=false
	g._set_hud_visible(false)
	# Both start in this frame and use the same tween duration. Wait on
	# the trailing call before dialogue or removing them from the roster.
	g.world.play_actor_paths("LOCALID_KEIRA",path,"")
	await g.world.play_actor_paths("LOCALID_BUNEARY",path,"")
	g.panel_open-=1
	g._escort_active=false
	g._set_hud_visible(true)
	g._story_step()

# Run up the opposite track. The source position belongs to the exit
# so the actor must not exist until both of the player's feet are clear.
static func _snow_track(g,arrive:bool) -> void:
	var w=g.world
	var id:="LOCALID_MAYLENE"
	var other:int=15 if w.player_pos.x==14 else 14
	var path:="UU"+"R".repeat(17-other)+"U".repeat(8)
	if arrive:
		for person in w.map_data.npcs:
			if person.get("local_id","")==id:
				w.npcs.append(person.merged({"name":"阿李","role":id},true))
				break
		w._draw_npcs()
		path="UUUU"+"L".repeat(17-other)+"UUU"
	g._escort_active=true
	g.panel_open+=1
	g.held_dir=""
	g.run_held=false
	g._set_hud_visible(false)
	await w.play_actor_paths(id,path,"")
	if arrive:
		w.facing="right" if other==15 else "left"
		w._sync_player()
		for actor in w.npcs:
			if actor.get("role","")==id:actor.facing="left" if other==15 else "right"
		w._draw_npcs()
	g.panel_open-=1
	g._escort_active=false
	g._set_hud_visible(true)
	g._story_step()

static func _walk(g, move: Dictionary) -> void:
	g._escort_active=true
	g.panel_open+=1
	g.held_dir=""
	g.run_held=false
	g._set_hud_visible(false)
	if move.has("demonstrate"):
		# Roark breaks the stone himself. No HM use or badge credit for
		# the player. Persist exactly the obstacle that left the field.
		var at:Array=move.demonstrate
		var rock:Dictionary=g.world.object_at(Vector2i(int(at[0]),int(at[1])))
		if rock.get("kind","")=="rock":
			g.snd.play_sfx("hit")
			g.world.mark_taken(rock)
			await g.get_tree().create_timer(0.22).timeout
	var player_path := ""
	if move.has("make_room"):
		var lane:Array=move.make_room
		if g.world.player_pos==Vector2i(int(lane[0]),int(lane[1])):
			var direction:Vector2i={"U":Vector2i.UP,"D":Vector2i.DOWN}[str(lane[2])]
			if g.world.can_step(direction):player_path=str(lane[2])
	if move.has("player_lane"):
		var lane: Array=move.player_lane
		var y: int=g.world.player_pos.y
		# A continued save may already be on the conversation tile.
		if y<=int(lane[0]) and y>int(lane[1]):
			player_path="U".repeat(y-int(lane[1]))
	await g.world.play_actor_paths(move.actor,move.path,player_path)
	g.panel_open-=1
	g._escort_active=false
	g._set_hud_visible(true)
	g._story_step()

static func _push_boulder(g, puzzle: Dictionary) -> void:
	if not Side.field_unlocked(g,"STRENGTH"):
		Hoenn.abort_event(g)
		g._dialog(["这块巨石需要用怪力推动。到钢铁岛向亚玄取得学习器，再让同行的伙伴学会怪力。"])
		return
	var local: String=g.cur_story.trigger.actor
	var map: Dictionary=g.world.map_data
	var pos: Vector2i=g.world.player_pos+g.world._dir_vec()
	var ahead: Vector2i=pos+g.world._dir_vec()
	var native := ahead+origin(map)
	var pit := Vector2i(int(puzzle.pit[0]),int(puzzle.pit[1]))
	if native==pit:
		g._flags().erase("s_push_"+local)
		g._story_step()
		return
	if "B6F" in local and native in [Vector2i(75,67),Vector2i(79,67),Vector2i(100,68),Vector2i(105,68),Vector2i(85,56),Vector2i(85,57),Vector2i(85,52),Vector2i(85,53)]:
		g._flags().erase("s_drop_"+str(puzzle.spirit))
		g._flags().erase("s_push_"+local)
		Hoenn.abort_event(g)
		g.world.refresh_story_actors(g._flags())
		g._persist()
		g._dialog(["岩石滚进了另一处深渊。在上一层可以重新找到它。"])
		return
	if g.world.is_blocked(ahead):
		Hoenn.abort_event(g)
		g._pick("前面推不动了。",["换个方向","让这块石头回到起点"],func(i):
			if i==1:
				g._flags().erase("s_push_"+local)
				g.world.refresh_story_actors(g._flags())
				g._persist())
		return
	g._flags()["s_push_"+local]=[native.x,native.y]
	Hoenn.abort_event(g)
	g.world.refresh_story_actors(g._flags())
	g.world.warp_to(pos)
	g._persist()

static func action(g, act: Dictionary) -> void:
	if act.has("sinnoh_seen"):
		for id in act.sinnoh_seen: preload("res://core/dex_variants.gd").record(g.save_data,{"species_id":id},false)
	if act.has("sinnoh_badge"): g._grant_badge(act.sinnoh_badge)
	if act.has("sinnoh_hm"): Side.give_machine(g,int(act.sinnoh_hm))
	if act.has("sinnoh_tm"): Side.give(g,"TM%02d"%int(act.sinnoh_tm))
	if act.has("sinnoh_warp"):
		data()
		var target: Dictionary=act.sinnoh_warp
		var map_id: String=_map_ids["MAP_HEADER_"+str(target.header).to_upper()]
		var map: Dictionary=g.get_node("/root/Data").load_map("sinnoh",map_id)
		g._do_warp({"map":map_id,"region":"sinnoh","at":local_pos(map,target.at),"platinum_native":true})
