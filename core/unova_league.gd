extends Node2D
## Current-round seals on the arcade facades and on the lift console.
## Previous victories do not open the lift during a rematch.
const ROOMS := ["shauntal","grimsley","caitlin","marshal"]
const LIGHTS := [Color("da93ff"),Color("ff9388"),Color("64edf6"),Color("ffdf68")]
var sockets: Dictionary
var progress: String

static func seals(flags: Dictionary) -> String:
	var late:bool=flags.get("u2_started",false) and not flags.get("u1_memory",false)
	var prefix:="u2_" if late else "u1_"
	if flags.get("u2_champion" if late else "u1_ghetsis",false):prefix+="again_"
	var lamps:=""
	for key in ROOMS:
		lamps+="1" if flags.get(prefix+key,false) else "0"
	return lamps

static func guide(lamps:String) -> String:
	if lamps=="1111":return "四盏灯都亮了。踏上圆厅中央的蓝色圆台，前往冠军之阶。"
	var ways:=["西南 · 婉龙","西北 · 越橘","东北 · 嘉德丽雅","东南 · 连武"]
	var left:=PackedStringArray()
	for i in 4:
		if lamps[i]=="0":left.append(ways[i])
	return "这轮尚未挑战\n"+"\n".join(left)

func jewel(point:Vector2,lit:bool,color:Color)->void:
	draw_circle(point,5,Color("262039"))
	draw_circle(point,4,Color("efc376"))
	draw_circle(point,3,color if lit else Color("58516c"))
	if lit:
		draw_circle(point,2,Color("fffeeb"))
		for delta in [Vector2.RIGHT,Vector2.LEFT,Vector2.UP,Vector2.DOWN]:
			draw_line(point+delta*4,point+delta*7,color,1)

static func gallery(seal:int,lamps:String) -> String:
	var labels:=["婉龙　幽灵属性","越橘　恶属性","嘉德丽雅　超能力属性","连武　格斗属性"]
	var lit:=lamps.length()==4 and lamps[seal]=="1"
	return labels[seal]+"\n"+("本轮已获胜。水晶亮着光。" if lit else "本轮还没有取得这枚印记。")

static func archive(save:Dictionary,era:String)->Array:
	# The shared 'unova' slot records the first clear of either chapter.
	# Neither plaque should borrow a different chapter's team.
	var roster:Array=save.get("hall_of_fame",{}).get("unova_"+era,[])
	var label:="艾莉丝" if era=="b2" else "阿戴克"
	if roster.is_empty():return ["这里为战胜"+label+"的第一支队伍留了位置。"]
	var pages:Array=["首次战胜"+label+"时的队伍"]
	for member in roster:
		var prefix:=""
		if member.get("shiny",false):
			prefix="◇ " if member.get("shiny_kind","star")=="square" else "★ "
		pages.append(prefix+str(member.name)+"　Lv."+str(int(member.level)))
	return pages

func _draw()->void:
	for i in 4:
		var lit:=progress.length()==4 and progress[i]=="1"
		if sockets.has("gallery"):
			var pos:Array=sockets.gallery[i]
			jewel(Vector2(pos[0],pos[1]),lit,LIGHTS[i])
			continue
		var xy:Array=sockets[ROOMS[i]]
		jewel(Vector2(487+11*i,693),lit,LIGHTS[i])
		# Keep the crest clear. A small light glows over each open arch.
		jewel(Vector2(xy[0]*16+8,xy[1]*16-48),lit,LIGHTS[i])
