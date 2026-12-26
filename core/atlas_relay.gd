extends RefCounted
## Independent of the Alola campaign, including the light at the story tower.
const SITES:=["沙漠","峡谷","森林"]
const TITLE:="观测塔调度台"

static func inspect(g,o:Dictionary)->void:
	var flags:Dictionary=g._flags()
	var seen:Dictionary=flags.get("atlas_relay_readings",{})
	var site:String=o.relay
	if site in SITES:
		var count:=int(o.pulses)
		if not seen.has(site):
			seen[site]=count
			flags.atlas_relay_readings=seen
			g._persist()
		var response:="电路已经接通。远处的观测塔也亮了。" if flags.get("atlas_relay_online",false) else "调查进度　%d／3。回到发电厂可以查看读数。"%seen.size()
		g._dialog(["灯连续闪了%d次，停了一会儿，又闪了%d次。"%[count,count],response],o.text)
		return
	if flags.get("atlas_relay_online",false):
		g._dialog(["三条电路都在正常工作。从塔上到观测站的地灯已经亮起来了。"],TITLE)
		return
	var missing:PackedStringArray=[]
	var readings:PackedStringArray=[]
	for label in SITES:
		if not seen.has(label):missing.append(label)
		else:readings.append("%s　%d次"%[label,int(seen[label])])
	if site=="guide" or not missing.is_empty():
		var lines:Array=["接收器在沙漠东南的石柱旁、峡谷西侧的蒸汽口和森林的木台上。"]
		if readings:lines.append("观测记录　"+"　".join(readings))
		if missing:lines.append("还要调查"+"、".join(missing)+"。")
		else:lines.append("请到观测塔北面的发电厂，按闪灯次数从少到多送电。")
		g._dialog(lines,TITLE)
		return
	route(g,seen,[])

static func route(g,seen:Dictionary,order:Array)->void:
	var options:Array=SITES.filter(func(label):return not label in order)
	var entries:=options.map(func(site):return "%s　·　闪灯%d次"%[site,int(seen[site])])
	var prompt:="第%d路　按闪灯次数从少到多送电"%[order.size()+1]
	g._pick(prompt,entries,func(i):
		var site:String=options[i]
		if int(seen[site])!=order.size()+1:
			g._dialog(["读数不匹配，开关弹回了原位。下次先接闪灯次数最少的那条线。"],TITLE)
			return
		if options.size()>1:
			route(g,seen,order+[site])
			return
		var flags:Dictionary=g._flags()
		if flags.get("atlas_relay_online",false):return
		flags.atlas_relay_online=true
		g.world.taken.atlas_relay_online=true
		g._give_item("雷之石",1)
		g._persist()
		g.snd.play_sfx("item")
		g._dialog(["灯光顺着地面一路跑向观测站。调度台下的小抽屉打开了。","获得了雷之石！"],TITLE))
