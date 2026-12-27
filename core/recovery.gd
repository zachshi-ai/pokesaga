extends RefCounted

# Match the effect across regional translations. Keep the original inventory
# label to charge exactly the stack that was selected.
static func key_for(nm: String) -> String:
	var key := nm.replace("ＰＰ", "PP").replace("ＨＰ", "HP")
	if key == "HP增强剂": return "HP 增强剂"
	if key == "PP提升剂": return "PP 提升剂"
	if key == "PP 极限提升剂": return "PP极限提升剂"
	if key.begins_with("PP单项") or key.begins_with("PP多项"): return "PP " + key.substr(2)
	if key == "解麻药": return "麻痹药"
	if key == "果汁牛奶": return "柠檬汁"
	return key

## 常用回复道具：名字 → 效果（hp 回血、hp_mode 按上限比例、cure 解状态、pp 回 PP、revive 复活）
const HEAL_TABLE := {
	"密阿雷格雷派饼":{"cure":true},"元气粉":{"hp":50,"bitter":5},"元气根":{"hp":200,"bitter":10},"万能粉":{"cure":true,"bitter":5},"复活草":{"revive":99,"bitter":15},
	"哞哞鲜奶": {"hp": 100}, "美味之水": {"hp": 50}, "劲爽汽水": {"hp": 60}, "柠檬汁": {"hp": 80}, "伤药": {"hp": 20}, "好伤药": {"hp": 50}, "厉害伤药": {"hp": 200},
	"全满药": {"hp": 9999}, "全复药": {"hp": 9999, "cure": true},
	"活力碎片": {"revive": 1}, "活力块": {"revive": 99}, "圣灰": {"revive": 99, "all": true},
	"解毒药": {"cure": true, "only":["psn","tox","poison","toxic"]},
	"麻痹药": {"cure": true, "only":["par","paralysis"]}, "解眠药": {"cure": true, "only":["slp","sleep"]},
	"灼伤药": {"cure": true, "only":["brn","burn"]}, "解冻药": {"cure": true, "only":["frz","freeze"]}, "万灵药": {"cure": true},
	"树果汁":{"hp":20},"心形甜点":{"hp":20},"森之羊羹":{"cure":true},"愤怒馒头":{"cure":true},"飞云冰淇淋":{"cure":true},"娑罗沙布蕾":{"cure":true},"深灰米果":{"cure":true},
	"熔岩饼干": {"cure": true}, "釜炎仙贝": {"cure": true}, "大马拉萨达": {"cure": true},
	"PP 单项小补剂": {"pp": 10}, "PP 单项全补剂": {"pp": 9999},
	"PP 多项小补剂": {"pp": 10, "multi": true}, "PP 多项全补剂": {"pp": 9999, "multi": true},
	"PP 单项": {"pp": 10}, "PP 多项": {"pp": 10, "multi": true}, "PP 全满": {"pp": 9999, "multi": true},
}

const SIGN:={"psn":"中毒","tox":"剧毒","par":"麻痹","brn":"灼伤","frz":"冰冻","slp":"睡眠","cfu":"混乱","inf":"着迷"}
const SHORT:={"poison":"psn","toxic":"tox","burn":"brn","paralysis":"par","freeze":"frz","sleep":"slp"}

static func ailment(m:Dictionary)->String:
	var value:=str(m.get("status",""))
	return "" if value=="none" else str(SHORT.get(value,value))

static func for_berry(berry:Dictionary)->Dictionary:
	match str(berry.get("kind","")):
		"heal":return {"hp_mode":str(berry.get("mode","flat")),"hp":int(berry.get("value",10))}
		"cure":return {"cure":true,"only":berry.get("status",[])}
		"cure_all":return {"cure":true}
		"pp":return {"pp":int(berry.get("value",10))}
	return {}

static func pp_limit(m:Dictionary,mid:int)->int:
	if mid<=0:return 0
	var extra=m.get("pp_bonus",{})
	return int(Data.move_of(mid).get("pp",10))+(int(extra.get(str(mid),0)) if extra is Dictionary else 0)

static func depleted(m:Dictionary)->Array:
	var out:=[]
	var values:Array=m.get("pp",[])
	var moves:Array=m.get("moves",[])
	for i in mini(moves.size(),values.size()):
		if int(values[i])<pp_limit(m,int(moves[i])):out.append(i)
	return out

static func pp_caption(m:Dictionary,i:int)->String:
	var mid:=int(m.moves[i])
	return "%s    PP %d / %d"%[str(Data.move_of(mid).get("name","")),int(m.pp[i]),pp_limit(m,mid)]

static func describe(eff:Dictionary)->String:
	if eff.has("revive"):
		if eff.get("all",false):return "让全队濒死的伙伴恢复全部体力"
		return "濒死时恢复"+("一半" if int(eff.revive)==1 else "全部")+"体力"
	if eff.has("pp"):
		var who:="全部招式" if eff.get("multi",false) else "单个招式"
		return who+"恢复"+("全部" if int(eff.pp)>=9999 else " %d "%int(eff.pp))+"PP"
	var text:PackedStringArray=[]
	if eff.has("hp"):
		var amount:="全部" if int(eff.hp)>=9999 else " %d 点"%int(eff.hp)
		if eff.get("hp_mode","")=="half":amount="一半"
		if eff.get("hp_mode","")=="third":amount="三分之一"
		text.append("回复"+amount+"体力")
	if eff.get("cure",false):
		var states:PackedStringArray=[]
		for k in eff.get("only",[]):
			if SIGN.has(k):states.append(SIGN[k])
		text.append("解除"+("或".join(states) if states else "异常状态"))
	if eff.has("bitter"):text.append("降低亲密度")
	return " · ".join(text)

static func reason(m:Dictionary,eff:Dictionary)->String:
	if m.is_empty() or eff.is_empty():return "没有可用的效果"
	var hp:=int(m.get("hp",0))
	var mx:=int(m.get("max_hp",1))
	if eff.has("revive"):return "仅在濒死时有效" if hp>0 else ""
	if eff.has("pp"):return "招式 PP 已满" if depleted(m).is_empty() else ""
	if hp<=0:return "需要先恢复战斗能力"
	var status:=ailment(m)
	if eff.has("only") and status not in eff.only:return "对当前状态无效"
	if eff.get("cure",false) and status!="":return ""
	if not eff.has("hp") and not eff.has("hp_mode"):return "没有异常状态"
	return "体力已满" if hp>=mx else ""

static func clear_status(m:Dictionary,in_battle:bool)->void:
	if in_battle:
		m.status=""
		m.status_turns=0
	else:
		m.erase("status")
		m.erase("status_turns")
	m.erase("toxic_counter")

## The caller owns the bag, turn and HUD. Invalid targets make no changes.
static func treat(m:Dictionary,eff:Dictionary,move_slot:=-1,in_battle:=false)->String:
	if reason(m,eff)!="":return ""
	var before:=int(m.get("hp",0))
	var mx:=maxi(1,int(m.get("max_hp",1)))
	var hp:=before
	var label:=str(m.get("name","伙伴"))
	var status:=ailment(m)
	if eff.has("revive"):
		hp=maxi(1,floori(mx/2.0)) if int(eff.revive)<=1 else mx
		if m.has("fainted"):m.fainted=false
		clear_status(m,in_battle)
	elif eff.has("pp"):
		var indices:=depleted(m)
		if move_slot>=0 and not indices.has(move_slot):return ""
		if not eff.get("multi",false):indices=[move_slot if move_slot>=0 else indices[0]]
		for k in indices:
			m.pp[k]=mini(pp_limit(m,int(m.moves[k])),int(m.pp[k])+int(eff.pp))
		var which:="招式" if indices.size()!=1 else str(Data.move_of(m.moves[indices[0]]).get("name","招式"))
		return "%s的%s恢复了 PP。"%[label,which]
	else:
		var add:=int(eff.get("hp",0))
		match str(eff.get("hp_mode","")):
			"half":add=maxi(1,floori(mx/2.0))
			"third":add=maxi(1,floori(mx/3.0))
		hp=mini(mx,hp+maxi(0,add))
		if bool(eff.get("cure",false)):clear_status(m,in_battle)
	m.hp=hp
	if not in_battle:m.hp_text="%d/%d"%[hp,mx]
	if eff.has("bitter"):m.friendship=maxi(0,int(m.get("friendship",70))-int(eff.bitter))
	if hp!=before:
		return "%s回复了 %d 点体力（%d/%d）。"%[label,hp-before,hp,mx]
	return "%s解除了%s。"%[label,SIGN.get(status,"异常状态")]
