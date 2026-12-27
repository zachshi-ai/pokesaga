extends RefCounted

const ART := "res://assets/unova/"
const DIRECTIONS := {"down":[0,3,4],"up":[1,5,6],"left":[2,7,8],"right":[9,10,11]}
# The named GBA portraits are arranged by idle / walk. Numeric field
# sheets have a different order. The compact strips only have two
# directions in the shipped atlas. Hold the front pose on side contact
# instead of flashing the back, an unrelated character or a blank frame.
const WALK := {"down":[9,3,5],"up":[0,1,2],"left":[7,10,4],"right":[6,8,11]}
const PAIR := {"down":[2,9,2],"up":[0,1,0],"left":[2,9,2],"right":[2,9,2]}
const STILL := {"down":[1,1,1],"up":[0,0,0],"left":[2,2,2],"right":[9,9,9]}
const COMPACT := [8,9,10,11,12,14,15,16,21,22,23,24,25,26,27,28,29,30,32,33,35,
	36,37,38,39,42,43,44,47,48,49,51,55,57,60,62,63,64,65,66,67,68,69,71,72,73,
	75,76,77,78,83,85,101,147,153,154,155,184,187,188,189,190,191,193,251,327,345,
	346,359,361,362,370]
# Some ambient entries are partners in the room, not human speakers.
# Keep the model and the original local id (used for scripted encounters).
const COMPANIONS := {
	111:["皮卡丘","皮卡、皮卡！"],
	126:["食梦梦","呼噜……呼噜……"],
	127:["梦梦蚀","咕呜……"],
	128:["探探鼠","吱！它竖起尾巴，警觉地望着四周。"],
	129:["百合根娃娃","它头顶的叶子轻轻晃了晃。"],
	130:["泡沫栗鼠","它正用尾巴把脚边的灰尘掸干净。"],
	131:["步哨鼠","它挺直身子，向远处张望。"]
}

# Most optional events are bound by name, without a specific event-bank
# model. Use the local strips here too, instead of a generic male bystander.
const VISITORS := {
	"培育屋婆婆":29,"对战地铁站务员":68,"化石研究员":73,"背包客":48,"音乐剧团长":44,
	"研究员":73,"吉他手":55,"卖鲤鱼王的男人":24,"竹兰":215,"工人":67,"宝可梦巡护员":36,
	"神秘礼物配送员":21,"自由庭园号水手":107,"老婆婆":29,"帅哥":106,
	"斯姆拉":188,"罗德":191,"维奥":192,"约格斯":190,"龙穆":187,"阿苏拉":189,
	"红豆杉博士":105,"红豆杉博士的爸爸":104,"送信少女":15,"阳伞姐姐":84,"海边的老人":28,
	"透明的女孩":9,"老人":28,"黑色摩天楼管理员":76,"白色树洞管理员":155,
	"世界锦标赛接待员":361,"制片人":46,"大道经理":52,"奖章大叔":360,"交换训练家":15,
	"咖啡馆店员":53,"带着探探鼠的客人":19,"卖花的女士":22,"招式教学者":28,"绅士":44,
	"钥匙共享研究员":74,"蕃石郎":304,"搬运工":67
}
const GUEST_MODELS := {"b2_trade_26":64,"b2_trade_27":61,"b2_trade_28":74,
	"bw_trade_basculin":76,"bw_trade_rotom":74,"b2_gracidea":22}

static func resident(row:Dictionary)->Dictionary:
	var key:=int(row.get("unova_gfx",-1))
	if row.get("name","")!="居民" or not COMPANIONS.has(key):return row
	var result:=row.duplicate()
	result.name=COMPANIONS[key][0]
	result.lines=[COMPANIONS[key][1]]
	return result

# The script-only graphic slots 162–164 are reused for *different*
# characters. Resolve by speaker, never by that temporary graphics slot.
const STORY_POSES := {
	"捷克罗姆":"res://assets/npc/unova_pokemon_644.png",
	"酋雷姆":"res://assets/npc/unova_pokemon_646.png",
	"雷希拉姆":"res://assets/party/643.png",
	"暗黑酋雷姆":"res://assets/mon/forms/646_black.png"
}
static var records: Dictionary = {}
static var atlas: Texture2D
static var frames: Dictionary = {}

static func character(row: Dictionary) -> String:
	if row.has("field_prop") or row.has("field_art"):return ""
	if records.is_empty():
		records=JSON.parse_string(FileAccess.get_file_as_string(ART+"cast.json"))
		# Keep the local id for events and collision. The hand-drawn walking
		# strip uses the same directional order as the named field sprites.
		records["31"]=[0,0,16]
	for value in [row.get("unova_actor",""), row.get("unova_gfx",""), row.get("unova_model",""), row.get("name","")]:
		var key:=str(int(value)) if value is float and is_equal_approx(value,int(value)) else str(value)
		if STORY_POSES.has(key):return key
		if key=="鸣依":key="240"
		if key=="阿修":key="hugh"
		if records.has(key):return key
	if row.has("unova_side"):
		var model:=int(GUEST_MODELS.get(row.unova_side,VISITORS.get(row.get("name",""),0)))
		if records.has(str(model)):return str(model)
	return ""

static func pose_index(identity:String,face:String,stride:int)->int:
	var data:=DIRECTIONS
	if identity.is_valid_int():
		var model:=int(identity)
		if model in COMPACT:data=PAIR
		elif model in [3,6,233]:data=STILL
		elif model in [132,149,150,151,152,204,205,323,324]:return clampi(stride,0,2)
		elif model==31:data=DIRECTIONS
		elif model==102:return WALK.get(face,WALK.down)[0]
		elif model in [113,114,120,124]:return 9
		else:data=WALK
	return data.get(face,data.down)[clampi(stride,0,2)]

static func draw(sprite: Sprite2D, identity: String, face: String, stride := 0) -> void:
	if STORY_POSES.has(identity):
		if not frames.has(identity):
			var source:Texture2D=load(STORY_POSES[identity])
			if source.get_width()<=32:frames[identity]=source
			else:
				# Fit the two party portraits to a foot-anchored map cell.
				var im:=source.get_image()
				im=im.get_region(im.get_used_rect())
				var scale_factor:=minf(28.0/im.get_width(),30.0/im.get_height())
				im.resize(roundi(im.get_width()*scale_factor),roundi(im.get_height()*scale_factor),Image.INTERPOLATE_NEAREST)
				var pose:=Image.create(32,32,false,im.get_format())
				pose.blit_rect(im,im.get_used_rect(),Vector2i((32-im.get_width())/2,31-im.get_height()))
				frames[identity]=ImageTexture.create_from_image(pose)
		sprite.texture=frames[identity]
		return
	var idx:=pose_index(identity,face,stride)
	var pose := identity+"/"+str(idx)
	if not frames.has(pose):
		if not atlas: atlas=load(ART+"cast.png")
		var rect: Array = records[identity]
		var frame := AtlasTexture.new()
		frame.atlas=preload("res://assets/unova/trail_31.png") if identity=="31" else atlas
		frame.region=Rect2(int(rect[0])+idx*int(rect[2]),int(rect[1]),int(rect[2]),32)
		frame.filter_clip=true
		frames[pose]=frame
	sprite.texture=frames[pose]
