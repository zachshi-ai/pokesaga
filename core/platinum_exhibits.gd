extends RefCounted
## Labels for the walk-up exhibits, not remote multiplayer results.
const FR:=preload("res://core/frlg_sidequests.gd")
const COAL:={
	"HowCoalIsMade1":"很久以前，这里是一片湿地。倒下的树和蕨类被泥沙盖住，慢慢积成泥炭。",
	"HowCoalIsMade2":"新泥沙一层层压上去，水分渐渐挤了出来。看中间那道深色的薄层。",
	"HowCoalIsMade3":"埋得更深，温度和压力也更高。经过漫长的时间，植物的遗体变成了煤。",
	"DisplayCoalDifferentRegions":"不同矿坑送来的煤块。有些发暗，有些亮得能照出灯影。",
	"DisplayCategorizedSamples":"标本按采集的地层摆放。旁边的骨架是用化石翻模拼装的。",
	"DisplayLamps":"矿工的旧提灯。后来灯被装到帽子上，双手就能腾出来了。",
	"DisplayTools":"尖镐用来凿开岩面，小锤用来剥离化石周围的碎石。",
	"DisplayItems":"这里陈列着地下挖掘的发现。带上自己的化石，去入口北边找研究员复原吧。"
}

static func visit(g,side,s:String)->bool:
	var field:=s.get_slice("_",1)
	if s.begins_with("MiningMuseum_") and COAL.has(field):
		FR.say(g,COAL[field],"黑金炭坑博物馆")
		return true
	match s:
		"CommonScript_Geonet":g._open_world_atlas(false)
		"GlobalTerminal1F_BgSign":FR.say(g,"绿色的两道灯通往二楼，紫色的三道灯通往三楼。回到大厅请踩红色的传送台。","楼层图")
		"GlobalTerminal2F_BgSignWarp1F","GlobalTerminal3F_BgSignWarp1F":FR.say(g,"红灯亮着。踩上传送台，回一楼接待大厅。","传送台")
		"GlobalTerminal2F_BgSignWarp3F":FR.say(g,"紫灯亮着。踩上传送台，去三楼的对战记录室。","传送台")
		"GlobalTerminal3F_BgSignWarp2F":FR.say(g,"绿灯亮着。踩上传送台，去二楼的寄存箱和装扮资料室。","传送台")
		"GlobalTerminal1F_ReceptionistGTS":FR.say(g,"今天没有开放远程交换。北墙边的电脑可以整理自己的寄存箱。","接待员")
		"GlobalTerminal1F_TrainerRankingsMachine":side.field_item(g,"冒险笔记")
		"GlobalTerminal1F_BattleVideoRankingsMachine","GlobalTerminal3F_BattleVideosMachine":side.field_item(g,"对战记录器")
		"GlobalTerminal2F_BoxDataMachine":g._open_pc()
		"GlobalTerminal2F_DressUpDataMachine":preload("res://core/sinnoh_contests.gd").use_item(g,"饰品盒")
		"PokemonDayCare_BgSign":FR.say(g,preload("res://core/sinnoh_day_care.gd").report(g),"寄养记录")
		"PoketchCo3F_PCNorthWest","PoketchCo3F_PCSouthWest","PoketchCo3F_PCSouthMiddle","PoketchCo3F_PCSouthEast":
			var tags:=["数字时钟","计步器","队伍状态"]
			tags.append_array(g.save_data.get("s_apps",[]))
			FR.say(g,"已安装　"+"、".join(tags) if g._flags().get("s_poketch",false) else "请先在祝庆市领取宝可表。","宝可表检查台")
		"PoketchCo1F_Receptionist":FR.say(g,"社长在柜台右边。带着神奥的徽章来问问他有没有新的应用吧。","接待员")
		"CycleShop_Manual":FR.say(g,"在室外使用自行车就能骑上去，再用一次就能下车。要越过长跳台，先骑车按住 B 加速。","骑行手册")
		"CycleShop_Catalog":FR.say(g,"右边的车架上陈列着样车。要领车，请去左边柜台找老板。","自行车目录")
		"TrainersSchool_Blackboard":g._dialog(["灼伤用灼伤药，中毒用解毒药，麻痹用麻痹药。","睡着了用解眠药，结冰了用解冻药。","背包里备上万灵药，就不用每种药都带了。"],"课堂笔记")
		"TrainersSchool_Book":FR.say(g,"练习场在教室右边。两位同学都在等人切磋。","值日簿")
		"PastoriaCityObservatoryGate1F_CashierF":FR.say(g,"入园请到我旁边的窗口购票。右边上楼可以用望远镜看湿地。","向导")
		_:return false
	return true
