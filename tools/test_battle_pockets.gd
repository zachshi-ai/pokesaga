extends "res://tools/test_menu_tour.gd"
## Drive field battles through their visible controls. Use a passive foe
## to separate healing animation from enemy damage and residual effects.
var v
var kit:=[["精灵球","ball",3],["伤药","heal",2],["力量强化","battle",1],["解毒药","heal",1],
	["活力碎片","heal",1],["PP 单项小补剂","heal",1],["橙橙果","berry",1],
	["圣灰","heal",1],["哞哞鲜奶","heal",3],["大师球","ball",1],["复活草","heal",1],
	["蓝色玻璃哨","key",1],["解眠药","heal",2],["全复药","heal",2]]

func screen():
	return v.sheet if is_instance_valid(v.sheet) else v

func wait_commands()->void:
	if failed:return
	v.fast=true
	for i in 250:
		if v.state=="menu":break
		await process_frame
	await frames()
	expect(v.state=="menu","await commands")

func seed_party()->void:
	varied_team()
	for m in game.save_data.party:
		m.held=""
		m.berry=""
	var lead:Dictionary=game.save_data.party[0]
	lead.hp=18
	lead.pp=[4,3,2,7]
	lead.pp_bonus={"52":5}
	game.save_data.party[1].status="psn"
	game.save_data.party[2].status="brn"
	game.save_data.party[3].hp=0
	game.save_data.party[3].friendship=50
	game.save_data.party[4].hp=0
	game.save_data.party[11].hp=5
	game.bag_items=[]
	for row in kit:
		var it={"name":row[0],"category":row[1],"count":row[2]}
		if row[1]=="berry":it.berry="oran"
		game.bag_items.append(it)
	game._persist()

func start_match(kind:String,allies:=false)->void:
	if failed:return
	if is_instance_valid(v):
		game.active_battle=null
		v.get_parent().queue_free()
		await frames()
	seed_party()
	if kind=="wild":
		game._start_wild_battle(129,5)
	else:
		var cfg:={"team":[]}
		for id in [129,349,187]:
			cfg.team.append({"species":id,"level":12,"moves":[150]})
		if kind=="double":cfg.double=true
		if kind in ["rotation","triple"]:cfg.battle_type=kind
		if allies:
			cfg.ally="sinnoh"
			cfg.ally_team=[{"species":25,"level":22,"moves":[33]}]
		game._start_battle({"name":"测试员","battle":cfg})
	v=game.active_battle
	await wait_commands()

func medicine(row:String,cat:="药品")->void:
	await press("背包")
	await press(cat)
	await press(row)

func who(i:int)->void:
	if failed:return
	await touch(screen().find_child("Slot%02d"%(i+1),true,false),"slot %d"%(i+1))

func bagcase()->void:
	await start_match("wild")
	if failed:return
	v.fast=false
	await photo("10-action")
	await press("背包")
	await photo("11-stock")
	if not expect(find_button(screen(),"圣灰")==null and find_button(screen(),"大师球")!=null,"wild stock"):return
	await press("伤药")
	await photo("12-target")
	var tiles:Array=screen().find_children("Slot*","Button",true,false)
	if not expect(tiles.size()==12 and tiles[3].disabled and not tiles[11].disabled,"all twelve"):return
	await back()
	await back()
	if not expect(v.battle.completed_turns==0 and game._bag_count("伤药")==2,"cancelled target spent turn"):return
	await press("背包")
	await press("伤药")
	await who(0)
	var seen:=false
	for i in 45:
		var hp:=int(v.player_hp.get_meta("shown_hp"))
		if hp>18 and hp<38:
			seen=true
			await photo("13-heal")
			break
		await process_frame
	if not expect(seen and v.battle.cur_a().hp==38 and game._bag_count("伤药")==1,"healing animation"):return
	await wait_commands()
	await medicine("解毒药")
	await who(1)
	await wait_commands()
	if not expect(v.player_team[1].status=="" and game._bag_count("解毒药")==0,"antidote"):return
	await medicine("活力碎片")
	await who(4)
	await wait_commands()
	if not expect(not v.player_team[4].fainted and int(v.player_team[4].hp)==int(v.player_team[4].max_hp)/2,"revive"):return
	await medicine("复活草")
	await who(3)
	await wait_commands()
	if not expect(v.player_team[3].friendship==35 and not v.player_team[3].fainted,"revival herb"):return
	await medicine("PP 单项小补剂")
	await who(0)
	await photo("14-pp")
	await back()
	if not expect(screen().name=="RemedyPanel","back one"):return
	await who(0)
	await press("火花")
	await wait_commands()
	if not expect(v.player_team[0].pp==[4,13,2,7] and game._bag_count("PP 单项小补剂")==0,"move PP"):return
	await medicine("橙橙果","树果")
	await who(11)
	await wait_commands()
	if not expect(v.player_team[11].hp==15,"twelfth target"):return
	v.battle.cur_a().status="slp"
	v.battle.cur_a().status_turns=4
	await medicine("蓝色玻璃哨","战斗")
	await wait_commands()
	if not expect(game._bag_count("蓝色玻璃哨")==1 and v.player_team[0].status=="","flute"):return
	var turns:=int(v.battle.completed_turns)
	await medicine("蓝色玻璃哨","战斗")
	if not expect(v.state=="menu" and v.battle.completed_turns==turns,"no effect costs nothing"):return
	v.battle.cur_a().status="par"
	v.battle.cur_a().status_turns=0
	v.player_team[5].status="cfu"
	v._refresh_hp()
	await photo("15-status")
	var lane=v.battle.field
	lane.set_weather("rain",4)
	lane.set_terrain("psychic",3)
	lane.set_screen("a","reflect",5)
	lane.add_hazard("b","toxic_spikes")
	v.battle.cur_a().stages.atk=3
	v.battle.cur_b().stages.def=-2
	await press("战斗")
	await photo("15a-tactics")
	await press("战况")
	await photo("15b-conditions")
	await press("招式详情")
	await photo("15c-details")
	await press("回合记录")
	await photo("15d-turns")
	await back()
	if not expect(v.move_menu.visible and v.battle.completed_turns==turns and not is_instance_valid(v.sheet),"report return"):return
	await back()
	await press("背包")
	await press("球 ")
	await photo("16-balls")
	await press("大师球")
	for i in 140:
		if game.active_battle==null:break
		await process_frame
	if not expect(game.active_battle==null and game._bag_count("大师球")==0,"capture"):return
	game._persist()
	var saved:=Save.load_game()
	if not expect(saved.party[0].status=="par" and not saved.party[1].has("status") and saved.party[2].status=="brn" and not saved.party[5].has("status") and int(saved.party[3].friendship)==35,"status and friendship persistence"):return
	game._heal_party()
	saved=Save.load_game()
	if not expect(not saved.party[0].has("status") and saved.party[0].pp[1]==30 and not saved.party[2].has("status"),"center"):return
	game._close_all_dialogs()
	await frames()

func multi()->void:
	await start_match("double")
	if failed:return
	await photo("20-double")
	await press("背包")
	await photo("21-trainer")
	if not expect(find_button(screen(),"精灵球")==null and find_button(screen(),"球 ")==null,"trainer catches"):return
	v._throw("大师球")
	if not expect(game._bag_count("大师球")==1,"trainer inventory"):return
	await press("伤药")
	await who(0)
	await photo("22-second")
	if not expect(v.orders.size()==1 and v.selection==1 and game._bag_count("伤药")==2 and v.player_team[0].hp==18,"reserve"):return
	await press("重选指令")
	if not expect(v.orders.is_empty() and v.selection==0 and game._bag_count("伤药")==2,"undo"):return
	await press("宝可梦")
	await who(11)
	await press("宝可梦")
	await photo("23-no-duplicate")
	if not expect(screen().find_child("Slot12",true,false).disabled,"duplicate switch"):return
	await back()
	await back()
	await press("背包")
	await press("伤药")
	await who(0)
	await press("背包")
	await press("力量强化")
	await wait_commands()
	await photo("24-result")
	if not expect(v.battle.completed_turns==1 and int(v.player_team[0].hp)==38 and game._bag_count("伤药")==1 and game._bag_count("力量强化")==0 and v.player_team[1].stages.atk==1,"double orders"):return
	await start_match("double",true)
	await press("宝可梦")
	await photo("25-guest")
	if not expect(screen().find_child("Slot04",true,false).disabled,"companion"):return
	await back()
	await press("背包")
	await press("伤药")
	if not expect(screen().find_child("Slot04",true,false).disabled,"companion medicine"):return
	await back()
	await back()
	await start_match("triple")
	await photo("26-triple")
	await touch(v.target_buttons[1],"target")
	await press("战斗")
	await photo("27-triple-moves")
	await press("撞击")
	await press("背包")
	await press("力量强化")
	await photo("28-third")
	await press("战斗")
	await press("撞击")
	await wait_commands()
	if not expect(v.battle.completed_turns==1 and v.orders.is_empty() and v.player_team[1].stages.atk==1,"triple orders"):return
	await start_match("rotation")
	await photo("29-wheel")
	await press("宝可梦")
	await photo("30-rotate")
	await who(1)
	if not expect(v.battle.active_a==1 and v.battle.completed_turns==0,"turn platform"):return
	await photo("31-rotated")

func run()->void:
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	game.snd.music_on=false
	game.snd.sfx_on=false
	await frames()
	await touch(game.title_screen.new_button,"new game")
	game.rng.seed=837
	await bagcase()
	if not failed:await multi()
	game.queue_free()
	for i in 6:await process_frame
	Save.clear_test_slot()
	print("BATTLE POCKETS ",("FAIL" if failed else "PASS")," screens=",stops," clicks=",touches)
	quit(1 if failed else 0)
