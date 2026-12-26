extends RefCounted
## The judge uses stored natural values when available. Inspecting a
## veteran from an older game must never generate or replace its stats.
const Party:=preload("res://core/party.gd")
const FR:=preload("res://core/frlg_sidequests.gd")

static func appraisal(mon:Dictionary)->Array:
	var lines:=[]
	var best:=-1
	var total:=0
	var skills:=PackedStringArray()
	var low:=PackedStringArray()
	var raw:Dictionary=mon.get("ivs",{})
	for stat in Party.STAT_LABELS:
		var value:=clampi(int(raw.get(stat,Party.effective_iv(mon,stat))),0,31)
		total+=value
		if value>best:
			best=value
			skills.clear()
		if value==best:skills.append(Party.STAT_LABELS[stat])
		if value==0:low.append(Party.STAT_LABELS[stat])
	var h:="很有潜力" if total<91 else "相当出色" if total<121 else "十分优秀" if total<151 else "出类拔萃"
	lines.append("%s整体%s。六项合计 %d。"%[mon.name,h,total])
	lines.append("最擅长的是%s，个体值为 %d。"%["、".join(skills),best])
	if not low.is_empty():lines.append("也要留意%s。这几项都是零。"%["、".join(low)])
	if not mon.get("hyper_trained",{}).is_empty():
		lines.append("这里说的是它原来的资质，极限特训的效果另算。")
	return lines

static func present(g,npc:Dictionary,flag:String,key:String,words:String)->void:
	if not g._flags().get(flag,false):
		g._give_item(key,1,"heal")
		g._flags()[flag]=true
		g._persist()
		g._dialog([words,"收到了%s。"%key],npc.name)
	else:g._dialog([words],npc.name)

static func talk(g,npc:Dictionary)->void:
	var flags:Dictionary=g._flags()
	var team:Array=g.save_data.party.filter(func(m):return m is Dictionary and int(m.get("species_id",0))>0 and not m.get("egg",false))
	match npc.kiloude_duty:
		"referee":
			if g.save_data.get("kalos_maison",{}).is_empty():g._dialog(["请先在接待处的红毯前报名。登记好的队伍可以在这里继续挑战。"],npc.name)
			else:load("res://core/kalos_side_maison.gd").open(g)
		"judge":
			FR.pick_party(g,"想看看谁的潜力？",func(m):return int(m.get("species_id",0))>0 and not m.get("egg",false),
				func(slot):g._dialog(appraisal(g.save_data.party[slot]),npc.name))
		"petals":
			if flags.get("ks_petals",false) or team.any(func(m):return FR.knows(m,572)):
				present(g,npc,"ks_petals","活力碎片","花瓣像暴风一样卷起来！谢谢你们。")
			else:g._dialog(npc.lines,npc.name)
		"splicers":
			if g._bag_count("基因之楔")>0:
				g._dialog(["你已经有一件了。把酋雷姆和捷克罗姆或莱希拉姆带在身边，打开背包就能试试。"],npc.name)
			elif team.any(func(m):return int(m.species_id)==646):
				g._give_item("基因之楔",1,"key")
				g._persist()
				g._dialog(["真的是酋雷姆！这件基因之楔就交给你了。","把捷克罗姆或莱希拉姆也带在身边，从背包里就能使用。"],npc.name)
			else:g._dialog(npc.lines,npc.name)
		"platform":
			if flags.get("ks_platform",false):g._dialog(["下次见，祝你旅途顺利！"],npc.name)
			else:
				g._pick("从这里坐上ＴＭＶ，下一站是哪座城市？",["映雪市","密阿雷市","比翼市","先不答"],func(i):
					if i==1:present(g,npc,"ks_platform","活力块","对啦！和我的车票上写的一样。")
					elif i!=3:g._dialog(["听听站台广播再来猜吧。"],npc.name))
