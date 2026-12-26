extends RefCounted
## Use the directional field sheets already shipped with the game. A
## resident has an idle pose (their job) and a temporary conversation
## pose. Never rotate the logical trainer sight line when the player talks.
const Hoenn=preload("res://core/hoenn_field.gd")
const ROLES={
	"clerk":"MART_EMPLOYEE","nurse":"NURSE","scientist":"SCIENTIST_1","navigator":"DEVON_EMPLOYEE",
	"man":"MAN_1","woman":"WOMAN_1","woman_1":"WOMAN_1","old_man":"OLD_MAN","old_woman":"OLD_WOMAN",
	"blackbelt":"BLACK_BELT","black_belt":"BLACK_BELT","hiker":"HIKER","sailor":"SAILOR","fisherman":"FISHERMAN",
	"youngster":"YOUNGSTER","tuber":"TUBER_M","camper":"CAMPER","schoolkid":"SCHOOL_KID_M","lass":"LASS",
	"aroma_lady":"WOMAN_4","pokefan_f":"POKEFAN_F","pokefan_m":"POKEFAN_M","pokemaniac":"MANIAC","picnicker":"PICNICKER",
	"gentleman":"GENTLEMAN","beauty":"BEAUTY","expert_m":"EXPERT_M","ruin_maniac":"HIKER",
	"ranger":"MAN_3","breeder":"WOMAN_3","bird_keeper":"MAN_4","kindler":"MAN_2","guitarist":"BARD",
	"swimmer_m":"SWIMMER_M","swimmer_f":"SWIMMER_F","psychic":"PSYCHIC_M","hex_maniac":"HEX_MANIAC",
	"cook":"COOK","artist":"ARTIST","running":"RUNNING_TRIATHLETE_M","runner_f":"RUNNING_TRIATHLETE_F",
	"cooltrainer_m":"fr_tower_cooltrainer_m","ace_trainer_m":"fr_tower_cooltrainer_m",
	"ace_trainer_f":"fr_tower_cooltrainer_f","battle_girl":"fr_tower_crush_girl","rocker":"fr_tower_rocker",
}
const WORK={
	"酒店经理":"GENTLEMAN","格雷派饼师傅":"COOK","点心店店员":"COOK","咖啡师":"COOK",
	"咖啡店员":"COOK","服务台":"LINK_RECEPTIONIST","门童":"RICH_BOY","车站职员":"DEVON_EMPLOYEE",
	"画家":"ARTIST","三色堇":"REPORTER_F","记者":"REPORTER_F","园丁":"MAN_3","出租车司机":"MAN_5","见习生":"SCHOOL_KID_M",
	"滑轮手":"RUNNING_TRIATHLETE_M","轮滑手":"RUNNING_TRIATHLETE_F","小朋友":"LITTLE_BOY",
	"幼儿园小朋友":"LITTLE_GIRL","男学生":"SCHOOL_KID_M","女学生":"GIRL_2",
	"可疑的女人":"WOMAN_5","可疑的孩子":"LITTLE_BOY","可疑的女士":"BEAUTY",
	"收银员":"MART_EMPLOYEE","厨师":"COOK","摄影师":"CAMERAMAN","摄影助理":"REPORTER_M",
	"售票员":"LINK_RECEPTIONIST","站务员":"DEVON_EMPLOYEE","客房服务":"WOMAN_2",
}

# The desk and field workers in these regions used to share a forward-facing
# fallback. Named leads and field_art are resolved separately by World.
const GALAR_JOBS={
	"旅客的朋友":"BOY_2","侦探":"GENTLEMAN","音乐家":"BARD","森本":"MAN_4","游戏总监":"SCIENTIST_1",
	"护林员":"MAN_3","湿地观察员":"WOMAN_3","登山员":"HIKER","守港人":"SAILOR","园丁":"WOMAN_4",
	"遗迹研究员":"SCIENTIST_1","草地调查员":"WOMAN_2","雪线向导":"HIKER","养蜂人":"WOMAN_4",
	"旅店前台":"LINK_RECEPTIONIST","站务员":"DEVON_EMPLOYEE","咖啡店长":"COOK","烤肉师傅":"COOK",
	"古物商":"OLD_MAN","五金匠":"MAN_2","鱼市掌柜":"FISHERMAN","冲印师":"CAMERAMAN",
	"唱片店主":"BARD","摊主":"WOMAN_4","赫普的妈妈":"WOMAN_1","造型师":"WOMAN_3",
	"租借队管理员":"DEVON_EMPLOYEE","对战裁判":"CONTEST_JUDGE","旅客":"WOMAN_1",
}

static func job(row: Dictionary,region: String) -> String:
	if region not in ["kalos","alola","galar","armor","crown","sinnoh","unova"]:return ""
	if row.has("in_water_pose") or row.has("field_pose") or row.has("field_shiny_species"):return ""
	var person:String=row.get("name","")
	if row.get("kalos_side","")=="galette":return "COOK"
	if row.has("field_art"):return ""
	if row.has("field_role"):return row.field_role
	var role:String=row.get("gfx","")
	if region in ["galar","armor","crown"] and not row.has("galar_actor"):
		return GALAR_JOBS.get(person,WORK.get(person,ROLES.get(role,"")))
	if row.has("alola_trainer") or row.has("kalos_trainer"):
		return ROLES.get(role,"")
	if row.has("neighbour") or row.has("street_resident") or row.has("kalos_service"):
		return WORK.get(person,ROLES.get(role,""))
	if row.has("kalos_side") and (WORK.has(person) or role in ["ace_trainer_m","hex_maniac","psychic","woman_1"]):
		return WORK.get(person,ROLES.get(role,""))
	return ""

static func face(sprite: Sprite2D,code: String,direction: String) -> void:
	if code.begins_with("fr_tower_"):
		sprite.texture=preload("res://core/npc_appearance.gd").texture_for({"field_art":code,"facing":direction})
		sprite.flip_h=direction=="right"
	else:
		Hoenn.draw(sprite,{"source_gfx":"OBJ_EVENT_GFX_"+code},direction)
