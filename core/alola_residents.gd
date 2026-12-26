extends RefCounted
## Named story cast have precedence. Keep the same person in the same clothes
## across a quest chain and across editions which share the same trade.
const WORK={
	"神秘的大叔":"MAN_3","古董商":"GENTLEMAN","皮卡丘使者":"POKEFAN_F","海洋居民":"SAILOR",
	"神秘绅士":"GENTLEMAN","皮卡丘":"PIKACHU","超值超市收银员":"MART_EMPLOYEE","伊布使者景虎":"MART_EMPLOYEE",
	"水伊布使者":"OLD_WOMAN","雷伊布使者":"EXPERT_M","火伊布使者":"OLD_MAN","太阳伊布使者":"EXPERT_F",
	"月亮伊布使者":"GENTLEMAN","叶伊布使者":"WOMAN_4","冰伊布使者":"WOMAN_5","仙子伊布使者":"GIRL_2",
	"巨翅飞鱼指导员":"SAILOR","海洋协会会长":"MAN_5","寄放屋姐姐":"WOMAN_3",
	"强行采访的记者":"REPORTER_M","招式教练":"BLACK_BELT","对战树接待员":"LINK_RECEPTIONIST",
	"ＢＰ兑换员":"MART_EMPLOYEE","藏书人":"OLD_MAN","自动售货机旁的女孩":"GIRL_2",
	"喵喵的主人":"WOMAN_1","海滩上的少年":"BOY_1","带着飘飘球的女孩":"LITTLE_GIRL",
	"利利小镇的姐姐":"LASS","酒店里的舞者":"BEAUTY","海角的男士":"MAN_1",
	"怀念老朋友的爷爷":"OLD_MAN","冲浪柜台的老友":"SAILOR","服装店的老友":"EXPERT_F",
	"码头的老友":"EXPERT_M","团聚的老友":"OLD_MAN","举行婚礼的孩子":"LITTLE_BOY","老训练家的孙女":"GIRL_1",
	"迷路的背包客":"CAMPER","与伙伴重逢的背包客":"CAMPER","带着沙丘娃的孩子":"BOY_2",
	"寻找童偶熊的婆婆":"OLD_WOMAN","想采访的记者":"REPORTER_F","卖药草的商人":"ROOFTOP_SALE_WOMAN",
	"做饭的厨师":"COOK","按摩师":"WOMAN_2","表演主持人":"RICH_BOY","马拉萨达店员":"COOK",
	"极限特训爷爷":"OLD_MAN","照看六尾的居民":"WOMAN_1"
}
const TRADE={
	"Hila":"LASS","Kihei":"SCHOOL_KID_M","Yuichi":"YOUNGSTER","Miyo":"WOMAN_4","Sill":"HIKER",
	"Kumu":"SAILOR","Anga":"MANIAC","Laule'a":"PICNICKER","Momoe":"WOMAN_2"
}
const LOCAL={
	"青绿":"fr_blue","赤红":"crystal_red","交班的警察":"fr_policeman","调查中的警员":"fr_policeman","彩虹火箭队队员":"team_rocket_m",
}

static func dress(actor:Dictionary,row:Dictionary,flags:Dictionary)->void:
	if actor.has("field_prop") or actor.has("unova_prop"):return
	var who:String=row.name
	if who=="究极调查队":actor.alola_actor="达尔斯" if flags.get("a_version","")=="ultra_sun" else "米翎"
	elif who=="港边的丽姿":actor.alola_actor="丽姿"
	elif who=="时空裂隙":actor.field_prop="field_warp"
	elif who=="独自等待的童偶熊":actor.field_prop="alola_mon_759"
	elif who=="调查员":actor.field_role="SCIENTIST_2" if row.map in ["alola_heahea","alola_malie","alola_seafolk"] else "SCIENTIST_1"
	elif row.action=="trade":actor.field_role=TRADE.get(row.get("ot",""),"YOUNGSTER")
	elif who in WORK:actor.field_role=WORK[who]
	elif who in LOCAL:actor.gfx=LOCAL[who]
