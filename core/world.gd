extends Node2D
const REGIONAL_CASTS := {
	"alola": preload("res://core/alola_cast.gd"), "kalos": preload("res://core/kalos_cast.gd"),
	"galar": preload("res://core/galar_cast.gd"),
	"armor": preload("res://core/galar_cast.gd"), "crown": preload("res://core/galar_cast.gd")
}

## 地图渲染与移动。
## 瓦片图集：assets/tiles.png（4 列 × 12 行，16×16）
##   0-15 独立瓦片；16-31 土路 autotile；32-47 水域 autotile
## 地图数据只用地形编号：0 草 1 树 2 水 3 路 4 花 5 石 6 墙 7 屋顶 8 门 9 栅栏 10 沙

const HoennMechanisms := preload("res://core/hoenn_mechanisms.gd")
var hoenn_local := {}

const EmeraldField := preload("res://core/emerald_field.gd")
const SinnohCast := preload("res://core/sinnoh_cast.gd")
const JohtoCast := preload("res://core/johto_gba_cast.gd")
const TILE := 16
const ATLAS_PATH := "res://assets/tiles_emerald.png"
const PLAYER_PATH := "res://assets/player_emerald.png"
const PLAYER_WALK := preload(PLAYER_PATH)
const PLAYER_SURF := preload("res://assets/player_surf.png")
const SHADOW_PATH := "res://assets/shadow.png"

const PATH_BASE := 32
const WATER_BASE := 16

# 地形编号 -> 图集里的独立瓦片索引（可给多个，渲染时按坐标挑一个，消除网格感）
const SOLO := {
	0: [0],    # 草
	1: [1],    # 树
	2: [2],    # 水
	3: [3],    # 路
	4: [4],    # 花
	5: [5],    # 石头
	6: [6],    # 墙
	7: [7],    # 屋顶
	8: [8],    # 门
	9: [9],    # 栅栏
	10: [10],  # 沙
	11: [11], # 高草
	12: [12], # 路牌
	13: [13], # 室内地板
	14: [14], # 室内地毯
	15: [15], # 室内墙
}

var map_data: Dictionary = {}
var tile_size := Vector2i(20, 15)
var tiles: Array = []
var player_pos := Vector2i(0, 0)
var facing := "down"
var npcs: Array = []
## 地图上的可交互物件：告示牌、道具球、树果树、翻过的土、隐藏道具
var objects: Array = []
var taken: Dictionary = {}          # 已拿走的物件（存档里记的 flag）
var _hoenn_storm_phase := -1
var weather := ""                   # rain / snow / sandstorm / fog / ash ...
var night := 0.0                    # 0 白天 1 深夜，只影响画面染色与遇敌
# Sample B at launch only. Bike movement also sets running in low gear.
var high_gear:=false
var bike := false                   # 骑车时走路速度翻倍
var last_event := ""
## 上一条 talk 事件对应的是哪个 NPC（按坐标存的，同名 NPC 不会串）
var last_npc: Dictionary = {}
var walking := false
var walk_timer := 0.0
var frame_col := 0
# 走路是插值出来的：逻辑位置 player_pos 立刻变，渲染位置 render_pos 在两格之间滑过去。
# 之前直接把 sprite 移到新格中心，看着就是一格一格地闪。
# 原版一张图 16 帧走一格 = 1 像素/帧。速度和步幅必须挂在同一个节拍上，
# 否则脚在原地倒腾、人整体平移，就是"滑雪"。
const WALK_FRAMES := 16
const RUN_FRAMES := 8
var walk_dur := 16.0 / 60.0
var run_dur := 8.0 / 60.0
## 从矮台阶跳下来：滞空比走路久一点，图上再抬几像素，看着才是「跳」不是「滑」
var jump_dur := 0.30
var jumping := false
var scree_slide := false
var spin_vector:=Vector2i.ZERO
var spin_phase:=-1
var riding_current := false
var lift_pad: Sprite2D
var jump_lift := 0.0
var running := false
var render_pos := Vector2.ZERO
var anim_from := Vector2.ZERO
var backdrop_only := false
var backdrop_row := 0
var seam
var boundary_stride := Vector2.ZERO
# 上一格没走完的时间余量：不留着的话，每格的节拍会一点点往后漂，
# 走起来像踩在棉花上
var walk_carry := 0.0
# Warp events are keyed by their exact source tile in the current map.
const WARP_DIR := {"up":Vector2i.UP, "down":Vector2i.DOWN, "left":Vector2i.LEFT, "right":Vector2i.RIGHT}
var _passages: Dictionary = {}
var _directional_passages: Dictionary = {}
var _step_duration := 16.0 / 60.0
var pending_warp: Dictionary = {}
var _transferring := false
var _surf_before_step := false
signal warp_ready(to: Dictionary)

var _atlas: Texture2D
var _frames: Array = []          # 瓦片切片
var _npc_textures: Array = []    # 六套 NPC 角色
var _decal_trees: Array = []     # 跨格树冠贴花
var _decal_bushes: Array = []
var _decal_grass: Array = []
var _decor_nodes: Array = []
var _decal_shade: Texture2D
var _tile_nodes: Array = []
var ranch_layer: Node2D
var track_layer: Node2D
var _player_sprite: Sprite2D
var _ride_stone: Sprite2D
var _player_shadow: Sprite2D
var _shadow_tex: Texture2D
var _npc_nodes: Array = []
const Neighbour=preload("res://core/field_neighbours.gd")
var _turned_neighbour: Sprite2D
var _obj_nodes: Array = []
var _night_tint: CanvasModulate
var _weather_fx: CPUParticles2D
var _weather_rect: ColorRect
var dark := false                    # 需要闪光的洞窟
var _dark_rect: ColorRect
var cam: Camera2D
var hud: Label
var hint: Label

func _ready() -> void:
	if backdrop_only:return
	_atlas = load(ATLAS_PATH)
	var cols: int = int(_atlas.get_width() / TILE)
	var total: int = int(_atlas.get_height() / TILE) * cols
	for i in total:
		var at := AtlasTexture.new()
		at.atlas = _atlas
		at.region = Rect2((i % cols) * TILE, (i / cols) * TILE, TILE, TILE)
		_frames.append(at)

	for i in 6:
		var path := "res://assets/npc_%d.png" % i
		if ResourceLoader.exists(path):
			_npc_textures.append(load(path))
	for i in 6:
		var p2 := "res://assets/decal_tree_%d.png" % i
		if ResourceLoader.exists(p2):
			_decal_trees.append(load(p2))
	for i in 3:
		var pb := "res://assets/decal_bush_%d.png" % i
		if ResourceLoader.exists(pb):
			_decal_bushes.append(load(pb))
		var pg := "res://assets/decal_grass_%d.png" % i
		if ResourceLoader.exists(pg):
			_decal_grass.append(load(pg))
	if ResourceLoader.exists("res://assets/decal_shade.png"):
		_decal_shade = load("res://assets/decal_shade.png")
	_shadow_tex = load(SHADOW_PATH)
	_player_shadow = Sprite2D.new()
	_player_shadow.texture = _shadow_tex
	_player_shadow.z_index = 8
	add_child(_player_shadow)
	_player_sprite = Sprite2D.new()
	_player_sprite.texture = PLAYER_WALK
	_player_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_player_sprite.hframes = 9
	_player_sprite.vframes = 1
	_player_sprite.frame = 0
	add_child(_player_sprite)

	cam = Camera2D.new()
	# 原版视野是 15x10 格，之前 zoom=1 会显示 30x20 格，看着就是"一切都小了一半"
	cam.zoom = Vector2(2, 2)
	add_child(cam)
	cam.make_current()

## 原版地图：由 tools/render_emerald_maps.py 从 rom 数据整张渲染好，
## 这里只贴图 + 读碰撞表，不再按 16 类地形去拼，房子和道路就是原版的样子。
var terrain_phase := ""
var sanctum_lights: Node2D
var emerald_png_path := ""
var emerald_collision: Array = []
var emerald_counter: Array = []
var service_cells: Dictionary = {}
var emerald_ledge: Array = []
var emerald_slide: Array = []      # 冰面：踩上去会被推着走的方向
var emerald_current: Array = []    # 水流方向
var emerald_waterfall: Array = []  # 瀑布格
var emerald_button: Array = []
var _warp_cells: Dictionary = {}   # 有传送的门格：坑洞/楼梯落点不该挡人
var emerald_hole: Array = []       # 坑洞：石头推进去会填平
var emerald_deep: Array = []       # 深水：要潜水才能进
var emerald_whirl: Array = []      # 漩涡：要漩涡招式清掉
var emerald_climb: Array = []      # 岩壁：要攀岩翻过去
# 渲染层级：人物按 y 排（100 + y*2），前景/图层压到 3000 以上
const Z_ACTOR := 100
const Z_FG := 1500
const Z_DARK := 1600
const Z_FX := 1700
var emerald_elevation: Array = []  # Native FRLG height: 1 water, 3 land, 15 layered crossing.
var last_elevation := 0
var stone_start:=Vector2i(-1,-1)
var overpass: Dictionary = {}
var channel_columns := PackedInt32Array()
var channel_cells := {}
var emerald_water: Array = []
## 冲浪：站在水上时才算
var surfing := false
var diving := false            # 潜水状态：深水格只有潜下去才进得去
var last_dir := Vector2i(0, 1) # 上一步的方向，冰面要顺着它滑
var emerald_dir: Array = []
var emerald_grass: Array = []
## 洞里、塔里这种整片地面都可能出野怪的原版地图（GSC 的 encounter 是"走到哪都可能"）
var emerald_wild_any := false
var emerald_chunks: Array = []

## 换图时朝向要跟着人走：原版进门是朝上走进来的，进屋后还是朝上；
## 出门是朝下走出去的，落地也是朝下。以前这里一律重置成 down，进屋会莫名转身。
var _prev_facing := ""

var seat:=preload("res://core/field_seat.gd").new()

func load_map(data: Dictionary) -> void:
	seat.offset=Vector2i.ZERO
	service_cells.clear()
	for at in data.get("service_counters",[]):
		service_cells[Vector2i(int(at[0]),int(at[1]))]=true
	if has_meta("lookout_cell"):remove_meta("lookout_cell")
	boundary_stride=Vector2.ZERO
	_dock_lift()
	stone_start=Vector2i(-1,-1)
	spin_vector=Vector2i.ZERO
	spin_phase=-1
	high_gear=false
	preload("res://core/platinum_chateau.gd").enter(self,data)
	preload("res://core/island_lap.gd").cancel(self)
	preload("res://core/kalos_wheels.gd").cancel(self)
	if data.get("region","")=="kalos":
		bike=bike and map_data.get("region","")=="kalos" and preload("res://core/kalos_wheels.gd").allowed(data,taken)
	elif map_data.get("region","")=="kalos":bike=false
	if map_data.has("reversal_branch"):preload("res://core/unova_reversal.gd").clear(self)
	if data.has("hgss"):data=preload("res://core/johto_safari.gd").field(data,taken)
	if int(data.get("galar_facility",{}).get("number",data.get("arena_lobby",0))) in [4,6] and taken.get("g_version","sword")=="shield":
		data=data.duplicate(true)
		var layer:Array=data.hoenn_art.scene
		layer[0]=str(layer[0]).trim_suffix(".png").trim_suffix("_shield")+"_shield.png"
	# The variant belongs to this save, not to the shared cached city.
	var elevations:Dictionary=data.get("hoenn_art",{})
	var alternate:=""
	if elevations.has("shield_front") and taken.get("g_version","sword")=="shield":
		alternate="shield_front"
	elif elevations.has("champion_front") and taken.get("g_champion",false):
		alternate="champion_front"
	if alternate!="":
		data=data.duplicate(true)
		var pair:Array=elevations[alternate]
		for row in data.hoenn_art.p:
			if row[0]==pair[0]:row[0]=pair[1]
	if data.has("ultra_image") and str(taken.get("a_version","sun")).begins_with("ultra"):
		# Both editions share the doorway and story flags, but the opening challenger changes.
		data=data.duplicate(true)
		data.alola_image=data.ultra_image
		data.hoenn_art.scene[0]="res://assets/alola/maps/%s.png" % data.alola_image
		if data.id=="alola_e4_fighting":data.name="联盟・钢之间"
		for w in data.warps:
			if w.to.map=="alola_e4_fighting":w.alola_label="联盟・钢之间"
	if data.has("unova_drifts") or data.has("unova_foliage") or data.has("unova_runoff"):
		data=preload("res://core/unova_seasons.gd").apply(data,int(Time.get_date_dict_from_system().month))
	if data.get("unova_dynamic_exits",false):data=preload("res://core/unova_ship.gd").active_map(data,taken)
	if data.get("platinum_flower","")=="closed" and taken.get("s_flower_path",false):
		data=JSON.parse_string(FileAccess.get_file_as_string("res://content/platinum_native/flower/%s.json" % data.id))
		preload("res://core/sinnoh_field.gd").populate(data)
	if data.get("id","")==preload("res://core/emerald_lilycove_lady.gd").MAP and get_parent() and get_parent().has_method("_flags"):
		data=data.duplicate()
		data.npcs=data.npcs.duplicate(true)
		preload("res://core/emerald_lilycove_lady.gd").prepare(get_parent(),data)
	if data.get("id","")==preload("res://core/frontier_maze.gd").FLOOR:
		data=preload("res://core/frontier_maze.gd").apply(data,taken.get("h_frontier_run",{}))
	_prev_facing = facing
	var puzzle: Dictionary=data.get("mechanisms",{})
	var local_save: Dictionary=taken.get("hoenn_room_state",{})
	if puzzle.has("gates") or puzzle.has("switches") or puzzle.has("stairs") or puzzle.has("power_switches"):
		if local_save.get("map","")!=data.id:
			local_save={"map":data.id,"state":{}}
		hoenn_local=local_save.state
		taken.hoenn_room_state=local_save
	else:
		hoenn_local={}
		taken.erase("hoenn_room_state")
	map_data = data
	_passages.clear()
	_directional_passages.clear()
	for w in preload("res://core/world_passages.gd").active(data):
		if w.has("unova_until") and taken.get(w.unova_until,false):continue
		var p := Vector2i(int(w.at[0]), int(w.at[1]))
		if (data.has("emerald_original") or data.has("platinum_native") or data.has("unova_native") or data.has("kalos_native") or data.has("alola_native")) and WARP_DIR.has(w.get("trigger","")):
			_directional_passages[[p,WARP_DIR[w.trigger]]]=w
		if not _passages.has(p):
			_passages[p] = w
	pending_warp = {}
	last_event = ""
	jumping = false
	scree_slide = false
	riding_current = false
	jump_lift = 0.0
	walk_carry = 0.0
	walk_timer = 0.0
	frame_col = 0
	var em: String = String(data.get("emerald", ""))
	if em != "" or data.has("platinum_native") or data.has("unova_native") or data.has("kalos_native") or data.has("alola_native"):
		_load_emerald_map(em)
		return
	# 切到自建图（开拓区这类）必须把原版地图的几张表清掉，
	# 否则 is_emerald() 还是 true，碰撞会去读上一张图的表
	emerald_collision = []
	emerald_elevation = []
	overpass = {}
	channel_columns.clear()
	channel_cells.clear()
	last_elevation = 0
	emerald_grass = []
	emerald_counter = []
	emerald_ledge = []
	emerald_water = []
	emerald_slide = []
	emerald_current = []
	emerald_waterfall = []
	emerald_button = []
	emerald_hole = []
	emerald_deep = []
	emerald_whirl = []
	emerald_climb = []
	surfing = false
	emerald_dir = []
	emerald_chunks = []
	emerald_wild_any = false
	diving = false
	dark = bool(data.get("dark", false))
	var size_arr: Array = data.get("size", [20, 15])
	tile_size = Vector2i(int(size_arr[0]), int(size_arr[1]))
	tiles = data.get("tiles", [])
	npcs = preload("res://core/frlg_actors.gd").roster(data, taken)
	objects = (data.get("objects", []) as Array).duplicate(true)
	if data.get("alola_native",false):objects=load("res://core/alola_routes.gd").edition_objects(data,taken,objects)
	weather = String(data.get("weather", ""))
	var sp: Array = data.get("spawn", [1, 1])
	player_pos = Vector2i(int(sp[0]), int(sp[1]))
	facing = _prev_facing if _prev_facing != "" else "down"
	render_pos = Vector2(player_pos)
	walking = false
	_rebuild()
	_apply_cam_limits()
	_sync_player()

func _load_emerald_map(name: String) -> void:
	var meta_path := "res://content/emerald_maps/%s.json" % name
	var meta: Dictionary = {}
	if map_data.has("emerald_original") or map_data.has("platinum_native") or map_data.has("unova_native") or map_data.has("kalos_native") or map_data.has("alola_native"):
		meta=map_data.physics
	elif map_data.has("hgss"):
		meta = preload("res://core/hgss_field.gd").grids(map_data.hgss)
	elif FileAccess.file_exists(meta_path):
		meta = JSON.parse_string(FileAccess.get_file_as_string(meta_path))
	emerald_collision = meta.get("collision", [])
	if map_data.has("platinum_cycling"):emerald_collision=map_data.platinum_cycling["deck" if taken.get("platinum_cycling_deck",false) else "ground"]
	emerald_elevation = meta.get("elevation", [])
	overpass = map_data.get("hoenn_art",{}).get("overpass",{})
	# JSON coordinates can be floats. Integer membership must work on
	# both editor-loaded and Android-packed maps.
	channel_columns = PackedInt32Array(overpass.get("wet_columns",[]))
	channel_cells.clear()
	# A long span can cross a river and a different dry valley.
	for q in overpass.get("channel_cells",[]):channel_cells[Vector2i(q[0],q[1])]=true
	last_elevation = 0
	emerald_grass = meta.get("grass", [])
	emerald_wild_any = bool(meta.get("wild_any", false))
	emerald_counter = meta.get("counter", [])
	emerald_ledge = meta.get("ledge", [])
	emerald_water = meta.get("water", [])
	emerald_slide = meta.get("slide", [])
	emerald_current = meta.get("current", [])
	emerald_waterfall = meta.get("waterfall", [])
	_warp_cells = {}
	for w in map_data.get("warps", []):
		var wa: Array = w.get("at", [0, 0])
		_warp_cells[Vector2i(int(wa[0]), int(wa[1]))] = true
	emerald_button = meta.get("button", [])
	emerald_hole = meta.get("hole", [])
	emerald_deep = meta.get("deep", [])
	emerald_whirl = meta.get("whirl", [])
	emerald_climb = meta.get("climb", [])
	emerald_dir = meta.get("dirblock", [])
	emerald_chunks = meta.get("chunks", [])
	var sz: Array = meta.get("size", [20, 20])
	tile_size = Vector2i(int(sz[0]), int(sz[1]))
	tiles = []
	emerald_png_path = "res://content/emerald_maps/%s.png" % name
	if map_data.has("alola_image"):
		emerald_png_path="res://assets/alola/maps/%s.png" % map_data.alola_image
	if map_data.has("kalos_image"):
		emerald_png_path="res://assets/kalos/maps/%s.png" % map_data.kalos_image
	var sp: Array = map_data.get("spawn", [1, 1])
	player_pos = Vector2i(int(sp[0]), int(sp[1]))
	facing = _prev_facing if _prev_facing != "" else "down"
	# 渲染位置必须跟上，否则相机停在原点，画面会偏到角落
	render_pos = Vector2(player_pos)
	walking = false
	npcs = preload("res://core/frlg_actors.gd").roster(map_data, taken)
	if map_data.has("mechanisms"):HoennMechanisms.adjust_actors(self,npcs)
	objects = (map_data.get("objects", []) as Array).duplicate(true)
	if map_data.has("platinum_cycling") and taken.get("platinum_cycling_deck",false):objects=[]
	if map_data.has("unova_native"):preload("res://core/unova_strength.gd").project(map_data,objects,taken)
	if map_data.get("alola_native",false):objects=load("res://core/alola_routes.gd").edition_objects(map_data,taken,objects)
	if map_data.id=="hoenn_130" and not taken.get("h_mirage_today",false):objects=objects.filter(func(o):return o.get("kind","")!="berry_tree")
	if map_data.has("hgss") and map_data.hgss.header in ["MAP_ICE_PATH_B1F","MAP_ICE_PATH_B2F"]:
		objects=objects.filter(func(o):return (not o.has("ice_rock") or not taken.get("ice:rock:"+str(o.ice_rock),false)) and (not o.has("ice_rest") or taken.get("ice:pit:%d"%int(o.ice_rest),false)))
	if map_data.get("region","")=="kanto":
		objects=preload("res://core/kanto_campaign.gd").victory_rocks(map_data.id,objects,taken)
	weather = String(map_data.get("weather", ""))
	dark = bool(map_data.get("dark", false))
	_rebuild()
	_apply_cam_limits()
	_sync_player()

func field_biome() -> String:
	return str(EmeraldField.plan_for(map_data).get("biome", map_data.get("biome", "")))

func is_emerald() -> bool:
	return emerald_collision.size() > 0

## 这一步算不算"踩在有野怪的地方"
func wild_tile_here() -> bool:
	if tile_at(player_pos) == 11:
		return true
	if emerald_wild_any and is_emerald():
		return not is_blocked(player_pos) and not is_water(player_pos)
	return false

func tile_at(p: Vector2i) -> int:
	# 原版地图：草地/高草从预渲染时导出的 grass 网格取，其余当作普通地面
	if is_emerald():
		if p.y < 0 or p.y >= emerald_grass.size():
			return 1
		var grow: Array = emerald_grass[p.y]
		if p.x < 0 or p.x >= grow.size():
			return 1
		return 11 if int(grow[p.x]) == 1 else 0
	if p.y < 0 or p.y >= tiles.size():
		return 1
	var row: Array = tiles[p.y]
	if p.x < 0 or p.x >= row.size():
		return 1
	return int(row[p.x])

## 只看地形/碰撞，不看 NPC 站立
func blocked_by_terrain(p: Vector2i) -> bool:
	if is_emerald():
		if p.y < 0 or p.y >= emerald_collision.size():
			return true
		var row: Array = emerald_collision[p.y]
		if p.x < 0 or p.x >= row.size():
			return true
		return int(row[p.x]) != 0
	var t := tile_at(p)
	return t == 1 or t == 2 or t == 6 or t == 7

func is_blocked(p: Vector2i) -> bool:
	if is_emerald():
		if p.y < 0 or p.y >= emerald_collision.size():
			return true
		var row: Array = emerald_collision[p.y]
		if p.x < 0 or p.x >= row.size():
			return true
		if int(row[p.x]) != 0:
			return true
		for n in npcs:
			var at: Array = n.get("at", [0, 0])
			if Vector2i(int(at[0]), int(at[1])) == p and actor_level(p):
				return true
		return false
	var t := tile_at(p)
	if t == 1 or t == 2 or t == 6 or t == 7:
		return true
	for n in npcs:
		if n.get("pass_through",false):continue
		var at: Array = n.get("at", [0, 0])
		if Vector2i(int(at[0]), int(at[1])) == p:
			return true
	return false

## A street retrofit may replace a few occupied cells without moving
## any entrance. Each fallback belongs to the same side of the obstacle.
## Never move a still-usable save, or cross from a path into a pool.
func nearby_refuge(previous: Vector2i, was_surfing: bool) -> Vector2i:
	if not is_blocked(previous) and is_water(previous)==was_surfing:
		return previous
	for entry in map_data.get("street_refuges",[]):
		if previous!=Vector2i(int(entry[0]),int(entry[1])):continue
		var q:=Vector2i(int(entry[2]),int(entry[3]))
		if was_surfing!=is_water(q) or not warp_at(q).is_empty():continue
		if not _npc_at(q).is_empty() or _blocked_by_object(q):continue
		if not was_surfing and blocked_by_terrain(q):continue
		if was_surfing and is_waterfall(q):continue
		return q
	return previous

# One path for resume and the migration test. Local corrections take
# precedence over a whole-field rebuild, e.g. returning beside a moored ship.
func resume_footing(spot: Vector2i, afloat: bool, revision: int) -> Vector2i:
	var adjacent := spot
	# A directional stair inserted in the original matrix also covers
	# pre-4.69 saves. A full street redraw retains its own relocation table.
	if revision >= 1 or (not map_data.has("street_plan") and not warp_at(spot).is_empty()):
		adjacent = preload("res://core/field_returns.gd").landing(self, spot, afloat)
	if adjacent == spot and map_data.has("street_refuges"):
		adjacent = nearby_refuge(spot, afloat)
	if map_data.has("unova_native"):
		adjacent = load("res://core/unova_trainers.gd").clear_spot(self, adjacent, afloat)
	if adjacent != spot:
		return adjacent
	if revision < int(map_data.get("street_plan", 0)):
		return street_landing(spot, afloat)
	if revision < 1 and (map_data.has("unova_native") or map_data.has("platinum_native")):
		if afloat and not is_water(spot) and not taken.get("platinum_cycling_deck",false):
			for row in map_data.get("street_beached", []):
				if spot != Vector2i(int(row[0]),int(row[1])):continue
				var bank := Vector2i(int(row[2]),int(row[3]))
				if not is_blocked(bank) and warp_at(bank).is_empty() and not is_water(bank):
					return bank
		# Small changes such as a new conductor or the end of a jetty should
		# not send the player to the beginning of an otherwise unchanged map.
		if not afloat and (is_blocked(spot) or warp_at(spot).get("trigger","") == "step"):
			for d in [-_dir_vec(),Vector2i.DOWN,Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP]:
				var q: Vector2i = spot + d
				if is_water(q) or is_ice(q) or ledge_bits(q) or not warp_at(q).is_empty(): continue
				if can_enter(q,d) and _dry_exit(q): return q
	return spot

# A new sandbar may have water on all four sides. The water-bike unlock
# allows searching beyond it, but a dismounted player needs a walking exit.
func _dry_exit(at: Vector2i) -> bool:
	for d in [Vector2i.UP,Vector2i.DOWN,Vector2i.LEFT,Vector2i.RIGHT]:
		var q: Vector2i = at + d
		if not is_water(q) and not ledge_bits(q) and can_enter(q,d): return true
	return false

func street_landing(previous: Vector2i, was_surfing: bool) -> Vector2i:
	if map_data.get("hoenn_art",{}).get("rift",{}).get("folded",false):
		# A lift pad is a normal floor until A is pressed. Keep valid
		# ledges and Surf positions, even on disconnected upper planes.
		if (not is_blocked(previous) or (was_surfing and is_water(previous))) and _npc_at(previous).is_empty():
			return previous
		return Vector2i(int(map_data.spawn[0]),int(map_data.spawn[1]))
	# Pre-redraw exits have a corresponding door in the new plan. Use the
	# same rule for the player's current location and saved return tickets.
	for pair in map_data.get("street_relocations", []):
		if previous == Vector2i(int(pair[0][0]),int(pair[0][1])):
			previous = Vector2i(int(pair[1][0]),int(pair[1][1]))
			break
	return restored_field_position(previous, was_surfing)

## Use the nearest tile in the spawn's connected walking area when a field is redrawn.
## A previous surf save can stay on water. Doors and occupied tiles are never fallback landings.
func restored_field_position(previous: Vector2i, was_surfing: bool) -> Vector2i:
	var size_cells := Vector2i(int(map_data.size[0]), int(map_data.size[1]))
	var bounds := Rect2i(Vector2i.ZERO, size_cells)
	var replanned := map_data.has("street_plan")
	# On a new coastline a previously wet cell can be a disconnected pool.
	# Search from the shore, with the water upgrade earned in this save.
	var regional_bike: bool = map_data.get("region","") in ["galar","armor","crown"]
	var cross_water := replanned and (bool(taken.get("g_water_bike",false)) if regional_bike else was_surfing)
	var avoid := {}
	for at in map_data.get("street_actors",[]):
		avoid[Vector2i(int(at[0]),int(at[1]))]=true
	if not replanned and was_surfing and bounds.has_point(previous) and is_water(previous) and _npc_at(previous).is_empty() and warp_at(previous).is_empty():
		return previous
	# Some Kalos rooms have separate floors joined by a lift or a puzzle teleport.
	# Only move an old save on an actual new obstruction in those rooms.
	if (map_data.has("kalos_furniture_feet") or map_data.get("street_disjoint",false)) and bounds.has_point(previous) and not is_blocked(previous) and not is_water(previous) and warp_at(previous).is_empty():
		return previous
	var start := Vector2i(int(map_data.spawn[0]), int(map_data.spawn[1]))
	var pending: Array[Vector2i] = [start]
	var seen := {start: true}
	if replanned and not cross_water and not map_data.get("street_shores",[]).is_empty():
		pending.clear()
		seen.clear()
		for dock in map_data.street_shores:
			var shore := Vector2i(int(dock[0]),int(dock[1]))
			if bounds.has_point(shore) and not is_blocked(shore) and warp_at(shore).is_empty():
				pending.append(shore)
				seen[shore] = true
	var best := start
	var best_distance := 2147483647
	var index := 0
	while index < pending.size():
		var cell := pending[index]
		index += 1
		if cross_water and was_surfing and cell==previous and is_water(cell) and not avoid.has(cell):
			if not is_waterfall(cell) and _npc_at(cell).is_empty() and warp_at(cell).is_empty():
				return cell
		if not avoid.has(cell) and not is_blocked(cell) and not is_water(cell) and warp_at(cell).is_empty():
			var distance := cell.distance_squared_to(previous)
			if distance < best_distance and not _blocked_by_object(cell) and (not cross_water or _dry_exit(cell)):
				best = cell
				best_distance = distance
				if distance == 0: break
		for direction in [Vector2i.UP, Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT]:
			var next: Vector2i = cell + direction
			if seen.has(next) or not bounds.has_point(next): continue
			if not warp_at(next).is_empty(): continue
			if is_water(next):
				if not cross_water or not _npc_at(next).is_empty() or is_waterfall(next): continue
			elif not can_enter(next, direction): continue
			# A one-way ledge rejected from the north may be legal from below.
			seen[next] = true
			pending.append(next)
	# A second entrance may lead to the opposite side of a Strength puzzle.
	# Keep the existing square only when that side has a walkable exit of
	# its own. Never use another section as a fallback for an invalid save.
	if best!=previous and map_data.has("footpaths") and not was_surfing and not avoid.has(previous):
		if bounds.has_point(previous) and _independent_exit(previous):
			return previous
	return best

func _independent_exit(origin:Vector2i)->bool:
	if is_water(origin) or is_ice(origin) or ledge_bits(origin) or not warp_at(origin).is_empty():
		return false
	if is_blocked(origin) or _blocked_by_object(origin) or not can_enter(origin,Vector2i.ZERO,true):
		return false
	var visited:={origin:true}
	var path:Array[Vector2i]=[origin]
	for at in path:
		for dir:Vector2i in [Vector2i.UP,Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT]:
			var outgoing:=_warp_from(at,dir)
			if not outgoing.is_empty() and outgoing.to.map!=map_data.id:
				return true
			var q:=at+dir
			if visited.has(q) or is_water(q) or is_ice(q) or ledge_bits(q) or not can_enter(q,dir):
				continue
			var gate:=warp_at(q)
			if not gate.is_empty():
				var trigger:String=gate.get("trigger","step")
				if gate.to.map!=map_data.id and (trigger=="step" or trigger in WARP_DIR):
					return true
				continue
			visited[q]=true
			path.append(q)
	return false

## 方向阻挡：1 北 / 2 南 / 4 东 / 8 西，表示"从这个方向进不来"
func dir_mask(p: Vector2i) -> int:
	if p.y < 0 or p.y >= emerald_dir.size():
		return 0
	var row: Array = emerald_dir[p.y]
	if p.x < 0 or p.x >= row.size():
		return 0
	return int(row[p.x])

## 方向阻挡：斜着走时两个分量任何一边被挡，都算进不去
func _mask_blocks(p: Vector2i, dir: Vector2i) -> bool:
	var m := dir_mask(p)
	if m == 0:
		return false
	if dir.x > 0 and m & 4 != 0:
		return true
	if dir.x < 0 and m & 8 != 0:
		return true
	if dir.y > 0 and m & 2 != 0:
		return true
	if dir.y < 0 and m & 1 != 0:
		return true
	return false


func _dir_bit(dir: Vector2i) -> int:
	if dir == Vector2i(0, -1):
		return 1
	if dir == Vector2i(0, 1):
		return 2
	if dir == Vector2i(1, 0):
		return 4
	return 8

## 从 dir 方向走进 p 这一格行不行（方向性阻挡只挡对应方向）
func can_enter(p: Vector2i, dir: Vector2i, ignore_mask: bool = false) -> bool:
	if map_data.has("platinum_lift") and not preload("res://core/platinum_lift.gd").allows(map_data.platinum_lift,p,dir,taken):return false
	if map_data.has("unova_panels") and not preload("res://core/unova_gyms.gd").open_gallery(map_data.unova_panels,p,dir,taken):return false
	if map_data.get("id","")=="unova_bw_gym_striaton" and not preload("res://core/unova_gyms.gd").open_curtain(p,dir,taken):return false
	if map_data.has("rollers") and not preload("res://core/kalos_conveyor.gd").board(map_data,p,dir,taken):return false
	if map_data.get("id","")=="kalos_gym_shalour" and not preload("res://core/kalos_gyms.gd").skate_gate(p,taken):return false
	if map_data.get("id","")=="kalos_gym_snowbelle" and not preload("res://core/kalos_gyms.gd").ice_gate(p,taken):return false
	if not preload("res://core/hoenn_base_effects.gd").allows(self,p,dir):return false
	if map_data.has("emerald_original") and not preload("res://core/hoenn_items.gd").can_enter(self,p,dir): return false
	if map_data.get("hgss",{}).get("header","")=="MAP_OLIVINE_LIGHTHOUSE_LIGHT_ROOM" and p==Vector2i(8,12) and not taken.get("j_sick_amphy",false): return false
	# 非原版地图（开拓区这类自建图）只有 tiles 网格，没有方向阻挡
	if not is_emerald():
		if p.y < 0 or p.y >= tiles.size():
			return false
		var trow: Array = tiles[p.y]
		if p.x < 0 or p.x >= trow.size():
			return false
		var tv := int(trow[p.x])
		if tv in [1, 6, 7]:return false
		if tv==2:
			if map_data.get("region","") in ["galar","armor","crown"]:
				if not water_bike_ready():return false
			elif not surfing:return false
		if map_data.get("id","")=="galar_gym_4_mission" and dir!=Vector2i.DOWN:
			for xy in map_data.galar_facility.get("returns",[]):
				var flight:=Vector2i(int(xy[0]),int(xy[1]))
				if p==flight or p-dir==flight:return false
		for n in npcs:
			if n.get("pass_through",false):continue
			var nat: Array = n.get("at", [0, 0])
			if Vector2i(int(nat[0]), int(nat[1])) == p:
				return false
		return true
	if p.y < 0 or p.y >= emerald_collision.size():
		return false
	var row: Array = emerald_collision[p.y]
	if p.x < 0 or p.x >= row.size():
		return false
	var has_cleared := _is_cleared(p)
	if not has_cleared:
		# 城都碰撞层把水面标为步行障碍；学会冲浪后只放行真正的水格。
		if int(row[p.x]) != 0 and not (emerald_elevation.is_empty() and surfing and is_water(p)):
			return false
		# 水面：只有冲浪时能进；上了岸就自动结束冲浪
		if is_water(p) and not surfing and map_data.get("map_type","")!="MAP_TYPE_UNDERWATER":
			return false
		# 深水只有潜下去才能进；漩涡没清掉过不去；岩壁和没填的坑洞一律挡
		if is_deep(p) and not diving and not map_data.has("emerald_original"):
			return false
		if is_whirl(p) and not whirl_cleared(p):
			return false
		if is_climb(p):
			return false
		# 坑洞挡人，但原版那种「跳下去到下一层」的坑本身就是传送门，不能挡
		if is_hole(p) and not hole_filled(p) and not _warp_cells.has(p):
			return false
		if not ignore_mask and (not emerald_elevation.is_empty() or map_data.get("platinum_gym",{}).get("kind","")=="snow"):
			var origin := p - dir
			if _mask_blocks(origin, -dir) or (not emerald_elevation.is_empty() and not _heights_connect(origin, p)):
				return false
		if map_data.has("mechanisms") and not HoennMechanisms.gate(self,p,dir,false): return false
		if not ignore_mask and _mask_blocks(p, dir):
			return false
	if _blocked_by_object(p):
		return false
	for n in npcs:
		if n.get("pass_through",false):continue
		var at: Array = n.get("at", [0, 0])
		if Vector2i(int(at[0]), int(at[1])) == p and actor_level(p):
			return false
	return true

## 这一格上的障碍物是否已经被清掉（砍了树、碎了岩、推走石头）
func _is_cleared(p: Vector2i) -> bool:
	for o in objects:
		var k := String(o.get("kind", ""))
		if k != "cut" and k != "rock" and k != "boulder":
			continue
		var at: Array = o.get("at", [0, 0])
		if Vector2i(int(at[0]), int(at[1])) != p:
			continue
		if taken.get(_object_key(o), false):
			return true
	return false


## 树、石头、可推的岩块在没处理掉之前是不能走上去的
func _blocked_by_object(p: Vector2i) -> bool:
	for o in objects:
		var k := String(o.get("kind", ""))
		# FRLG bg_events mark text on existing map blocks (even walk-through holes).
		# Solid signposts already have collision in their native layout.
		if k == "sign" and (map_data.has("platinum_native") or not emerald_elevation.is_empty() or (map_data.get("region", "") == "johto" and o.has("source_script"))):
			continue
		# 树果树 / 道具球 / 告示牌在原版里都占一格，人不该踩过去
		# 道具球不再挡路：踩上去就自动捡（以前把球也当墙，人永远走不到它那格，
		# 看着有球、碰不到，就是这个原因）
		if k != "cut" and k != "rock" and k != "boulder" and k != "sign" and k != "berry_tree":
			continue
		var at: Array = o.get("at", [0, 0])
		if Vector2i(int(at[0]), int(at[1])) != p:
			continue
		var key := _object_key(o)
		if taken.get(key, false):
			continue
		return true
	return false


func elevation_at(p: Vector2i) -> int:
	if p.y < 0 or p.y >= emerald_elevation.size():
		return 0
	var row: Array = emerald_elevation[p.y]
	return int(row[p.x]) if p.x >= 0 and p.x < row.size() else 0

func _heights_connect(origin: Vector2i, target: Vector2i) -> bool:
	var src := elevation_at(origin)
	var dest := elevation_at(target)
	if src == 15:
		src = last_elevation
	if src == 0 or dest in [0, 15] or src == dest:
		return true
	return surfing and ((src == 3 and dest == 1 and is_water(target)) or (src == 1 and dest == 3 and not is_water(target)))

## 土坡：位掩码 1 上 / 2 下 / 4 右 / 8 左 / 16 右上 / 32 左上 / 64 右下 / 128 左下
func ledge_bits(p: Vector2i) -> int:
	if p.y < 0 or p.y >= emerald_ledge.size():
		return 0
	var row: Array = emerald_ledge[p.y]
	if p.x < 0 or p.x >= row.size():
		return 0
	return int(row[p.x])

## 这一格是不是水面（没有 water 表就当作不是）
func is_water(p: Vector2i) -> bool:
	if not is_emerald():
		return tile_at(p) == 2
	if emerald_water.is_empty():
		return false
	if p.y < 0 or p.y >= emerald_water.size():
		return false
	var row: Array = emerald_water[p.y]
	if p.x < 0 or p.x >= row.size():
		return false
	# A suspended road can have a navigable channel under its dry deck.
	# On entry, use the level of the approach. During load the position
	# may still be the spawn, but the saved level has already been read.
	if channel_cells.has(p) or (not channel_columns.is_empty() and p.x in channel_columns and elevation_at(p)==15):
		if (p-player_pos).length_squared()==1:return below_deck()
		return last_elevation==int(overpass.lower)
	return int(row[p.x]) == 1

const LEDGE_BITS := {
	Vector2i(0, -1): 1, Vector2i(0, 1): 2, Vector2i(1, 0): 4, Vector2i(-1, 0): 8,
	Vector2i(1, -1): 16, Vector2i(-1, -1): 32, Vector2i(1, 1): 64, Vector2i(-1, 1): 128,
}

func _ledge_allows(p: Vector2i, dir: Vector2i) -> bool:
	var bits := ledge_bits(p)
	if bits == 0:
		return false
	var m: int = int(LEDGE_BITS.get(dir, 0))
	return m != 0 and bits & m != 0


## 冰面 / 水流：这一格会把站在上面的人推向哪个方向
func _push_dir_of(grid: Array, p: Vector2i) -> Vector2i:
	if grid.is_empty() or p.y < 0 or p.y >= grid.size():
		return Vector2i.ZERO
	var row: Array = grid[p.y]
	if p.x < 0 or p.x >= row.size():
		return Vector2i.ZERO
	var b: int = int(row[p.x])
	if b == 0:
		return Vector2i.ZERO
	for d in LEDGE_BITS:
		if b & int(LEDGE_BITS[d]) != 0:
			return d
	return Vector2i.ZERO


func waterfall_landing(origin: Vector2i) -> Vector2i:
	var top := origin
	while is_waterfall(top + Vector2i.UP):
		if not can_enter(top + Vector2i.UP,Vector2i.UP): return origin
		top += Vector2i.UP
	if top != origin and can_enter(top + Vector2i.UP,Vector2i.UP): top += Vector2i.UP
	return top

## 这一格是不是瀑布
func is_waterfall(p: Vector2i) -> bool:
	if emerald_waterfall.is_empty() or p.y < 0 or p.y >= emerald_waterfall.size():
		return false
	var row: Array = emerald_waterfall[p.y]
	if p.x < 0 or p.x >= row.size():
		return false
	return int(row[p.x]) == 1


## 这一格是不是「怪力开关」：原版把石头推上去机关就触发
func is_button(p: Vector2i) -> bool:
	if emerald_button.is_empty() or p.y < 0 or p.y >= emerald_button.size():
		return false
	var row: Array = emerald_button[p.y]
	if p.x < 0 or p.x >= row.size():
		return false
	return int(row[p.x]) == 1


## 通用地形查询：坑洞 / 深水 / 漩涡 / 岩壁 / 冰面
func _flag_at(grid: Array, p: Vector2i) -> bool:
	if grid.is_empty() or p.y < 0 or p.y >= grid.size():
		return false
	var row: Array = grid[p.y]
	if p.x < 0 or p.x >= row.size():
		return false
	return int(row[p.x]) == 1


func is_hole(p: Vector2i) -> bool:
	return _flag_at(emerald_hole, p)


func is_deep(p: Vector2i) -> bool:
	return _flag_at(emerald_deep, p)


func is_whirl(p: Vector2i) -> bool:
	return _flag_at(emerald_whirl, p)


func is_climb(p: Vector2i) -> bool:
	if map_data.has("platinum_native"):
		return p.y>=0 and p.y<emerald_climb.size() and p.x>=0 and p.x<emerald_climb[p.y].size() and int(emerald_climb[p.y][p.x]) in [75,76]
	return _flag_at(emerald_climb, p)


## 冰面：踩上去会顺着走的方向一直滑，直到撞墙或者离开冰面
func is_ice(p: Vector2i) -> bool:
	if emerald_slide.is_empty() or p.y < 0 or p.y >= emerald_slide.size():
		return false
	var row: Array = emerald_slide[p.y]
	if p.x < 0 or p.x >= row.size():
		return false
	return int(row[p.x]) == 255


## 坑洞填平之后就是普通地面
func _hole_key(p: Vector2i) -> String:
	return "hole:%s:%d,%d" % [preload("res://core/unova_strength.gd").board(map_data), p.x, p.y]


func hole_filled(p: Vector2i) -> bool:
	return taken.get(_hole_key(p), false)


func fill_hole(p: Vector2i) -> void:
	if map_data.has("unova_native"):
		for pit in map_data.physics.get("strength_pits",[]):
			if pit.any(func(cell):return p==Vector2i(int(cell[0]),int(cell[1]))):
				for cell in pit:
					taken[_hole_key(Vector2i(int(cell[0]),int(cell[1])))]=true
				return
	taken[_hole_key(p)] = true


## 漩涡清掉之后就是普通水面
func _whirl_key(p: Vector2i) -> String:
	return "whirl:%s:%d,%d" % [String(map_data.get("id", "")), p.x, p.y]


func whirl_cleared(p: Vector2i) -> bool:
	return taken.get(_whirl_key(p), false)


func clear_whirl(p: Vector2i) -> void:
	taken[_whirl_key(p)] = true
	if not map_data.has("hgss") or not is_whirl(p): return
	# A native current covers several adjacent cells. One use clears that current.
	var pending: Array[Vector2i] = [p]
	var checked := {p:true}
	while not pending.is_empty():
		var current: Vector2i = pending.pop_back()
		for delta: Vector2i in [Vector2i.UP, Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT]:
			var next := current+delta
			if is_whirl(next) and not checked.has(next):
				checked[next]=true
				taken[_whirl_key(next)]=true
				pending.append(next)


## 站定之后要不要被地形带着再走一步（冰面打滑 / 洋流）
func auto_step_dir() -> Vector2i:
	if spin_vector!=Vector2i.ZERO:return spin_vector
	if map_data.has("platinum_lift"):return preload("res://core/platinum_lift.gd").drive(self)
	if map_data.has("rollers"):
		var belt:=preload("res://core/kalos_conveyor.gd").direction(map_data,player_pos,taken)
		if belt!=Vector2i.ZERO and can_step(belt):return belt
	if map_data.get("mechanisms",{}).has("base") and preload("res://core/hoenn_base_effects.gd").at(self,player_pos).get("surface")==71 and can_step(Vector2i.DOWN):return Vector2i.DOWN
	if is_ice(player_pos):
		if map_data.has("platinum_gym"):preload("res://core/platinum_gym.gd").break_snow(self,last_dir)
		return last_dir if last_dir != Vector2i.ZERO and can_step(last_dir) else Vector2i.ZERO
	var d := _push_dir_of(emerald_slide, player_pos)
	if d != Vector2i.ZERO and can_step(d):
		return d
	d = _push_dir_of(emerald_current, player_pos)
	if d != Vector2i.ZERO and can_step(d):
		return d
	return Vector2i.ZERO

## Explicit cycle ramps bridge a gap wider than a normal jump. The ramp
## has only one approach, and a blocked landing must never extend the jump.
func ramp_landing(dir: Vector2i) -> Vector2i:
	for ramp in map_data.get("platinum_ramps",map_data.get("kalos_ramps",[])):
		if player_pos!=Vector2i(int(ramp[0]),int(ramp[1])):continue
		var landing:=Vector2i(int(ramp[2]),int(ramp[3]))
		if (landing-player_pos).sign()!=dir:continue
		if ramp.size()==6 and high_gear:return Vector2i(int(ramp[4]),int(ramp[5]))
		return landing
	return Vector2i(-1,-1)

func can_ride_ramp(landing:Vector2i,dir:Vector2i)->bool:
	var equipped:bool=(running and not bike and taken.get("k_skates",false)) if map_data.has("kalos_ramps") else (bike and taken.get("s_bike",false))
	if int(map_data.get("kalos_ride",0))==672:
		var rides=preload("res://core/kalos_rides.gd")
		equipped=running and not bike and rides.at(map_data,player_pos)==672 and rides.at(map_data,landing)==672
	return equipped and not surfing and not is_water(landing) and can_enter(landing,dir,true) and warp_at(landing).is_empty()

## 土坡落点：越过坡沿，落到前方最近的可行格（最多 3 格）
## 原版是固定跨两格；关都那批坡只有一格宽，按固定两格算会掉进墙里
func jump_landing(dir: Vector2i) -> Vector2i:
	if (map_data.has("platinum_ramps") or map_data.has("kalos_ramps")):
		var pad:=ramp_landing(dir)
		if pad.x>=0:return pad if can_ride_ramp(pad,dir) else Vector2i(-1,-1)
	var here := player_pos
	var target := here + dir
	if not emerald_elevation.is_empty():
		var land := here + dir * 2
		if _ledge_allows(target, dir) and can_enter(land, dir, true):
			return land
		return Vector2i(-1, -1)
	var ok := false
	# 坡有两种画法：坡沿在脚下（关都），或坡沿在前面一格（丰缘）
	if ledge_bits(target) != 0 and _ledge_allows(target, dir):
		ok = true
	if ledge_bits(here) != 0 and _ledge_allows(here, dir):
		ok = true
	if not ok:
		return Vector2i(-1, -1)
	# 斜向的坡是原版特有的一格斜跨，正视的坡要跨两格；
	# 坡下的第一格常常被坡本身的图块占着，再往前找，最多到 5 格
	var spans := [1, 2] if (dir.x != 0 and dir.y != 0) else [2, 3, 4, 5]
	for k in spans:
		var land: Vector2i = here + dir * k
		if land.x < 0 or land.y < 0 or land.x >= tile_size.x or land.y >= tile_size.y:
			continue
		if can_enter(land, dir, true):
			return land
	return Vector2i(-1, -1)


## 该不该跳：坡沿在前面一格（丰缘），或坡沿就在脚下（关都）
func hop_wanted(dir: Vector2i) -> bool:
	if (map_data.has("platinum_ramps") or map_data.has("kalos_ramps")) and ramp_landing(dir).x>=0:return jump_landing(dir).x>=0
	var target := player_pos + dir
	if ledge_bits(target) != 0 and _ledge_allows(target, dir):
		return true
	if emerald_elevation.is_empty() and ledge_bits(player_pos) != 0 and _ledge_allows(player_pos, dir):
		return not can_enter(target, dir)
	return false


func water_bike_ready() -> bool:
	return bike and map_data.get("region","") in ["galar","armor","crown"] and taken.get("g_water_bike",false) and map_data.get("biome","")!="interior"

const FLOATING_MOVES := ["distortion_jump","floating_jump","floating_ride"]

func _clear_plate(row:Dictionary,dir:Vector2i)->bool:
	var at:Array=row.to.at
	var tile:=Vector2i(int(at[0]),int(at[1]))
	return not is_water(tile) and can_enter(tile,dir,true)

func can_step(dir: Vector2i) -> bool:
	if dir != Vector2i.DOWN and (is_waterfall(player_pos + dir) or is_waterfall(player_pos)):
		return false
	if (map_data.has("platinum_ramps") or map_data.has("kalos_ramps")):
		var pad:=ramp_landing(dir)
		if pad.x>=0:return can_ride_ramp(pad,dir)
	var crossing:=_warp_from(player_pos,dir)
	if not crossing.is_empty():
		if crossing.get("mechanism","") in FLOATING_MOVES:return _clear_plate(crossing,dir)
		if crossing.get("water_current",false):
			return surfing and is_water(player_pos) and can_enter(Vector2i(int(crossing.to.at[0]),int(crossing.to.at[1])),dir,true)
		return true
	var target := player_pos + dir
	if target.x < 0 or target.y < 0 or target.x >= tile_size.x or target.y >= tile_size.y:
		return false
	# 坡沿是单行道：只准顺着坡的方向过去，反着走一律不行
	var ledge := ledge_bits(target)
	if ledge != 0 and not _ledge_allows(target, dir):
		# Crystal 的单向坡唇是 LAND_TILE，玩家可以沿坡唇横走（26 号道路的通路）。
		# 仍然禁止从坡底逆向上坡，其他地区保留原来的阻挡规则。
		var along_lip := (dir.x != 0 and ledge in [1, 2]) or (dir.y != 0 and ledge in [4, 8])
		if map_data.get("region", "") != "johto" or not along_lip:
			return false
	if ledge_bits(target) != 0 and _ledge_allows(target, dir):
		return jump_landing(dir).x >= 0
	if can_enter(target, dir):
		return true
	return jump_landing(dir).x >= 0


func warp_at(cell: Vector2i) -> Dictionary:
	var row:Dictionary=_passages.get(cell,{})
	if not row.is_empty() and row.to.has("unova_phase_exit"):
		# Resolve when the player reaches the threshold. Both catching
		# the guardian and leaving the hall can happen on the same visit.
		var stage:Dictionary=row.to.unova_phase_exit
		if taken.get(stage.flag,false) and not taken.get(stage.get("until",""),false):
			return row.merged({"to":row.to.merged(stage.target,true)},true)
	return row

# FRLG checks arrows and lateral stairs underfoot on a direction press,
# animated house doors ahead when facing north, and other warps on arrival.
func _warp_from(cell: Vector2i, dir: Vector2i) -> Dictionary:
	var here: Dictionary = _directional_passages.get([cell,dir],_passages.get(cell, {}))
	if map_data.has("platinum_cycling") and taken.get("platinum_cycling_deck",false) and str(here.get("source_warp","")).begins_with("WARP_WAYWARD_CAVE"): return {}
	if here.get("mechanism","")=="reversed_waterfall" and not surfing:return {}
	if WARP_DIR.get(here.get("trigger", ""), Vector2i.ZERO) == dir and dir != Vector2i.ZERO:
		return here
	if dir == Vector2i.UP:
		if cell + dir == quest_door_tile and not quest_door_open:
			return {}
		var front: Dictionary = _passages.get(cell + dir, {})
		if front.has("trainer_gate") and not HoennMechanisms.open_door(taken,front.trainer_gate): return {}
		if front.get("trigger", "") == "door":
			return front
	return {}

func step(dir: Vector2i) -> bool:
	if seat.offset!=Vector2i.ZERO:seat.stand(self)
	if walking or hoenn_local.get("decor_busy",false):
		return false
	if spin_vector!=Vector2i.ZERO and dir!=spin_vector:return false
	if map_data.has("platinum_lift"):
		var forced:=auto_step_dir()
		if forced!=Vector2i.ZERO and dir!=forced:return false
	# A direction pressed on the frame between two ice cells must not
	# cancel the glide. A crate, a trainer or a dry pad releases control.
	if map_data.get("platinum_gym",{}).get("kind","")=="snow" and last_dir!=Vector2i.ZERO:
		preload("res://core/platinum_gym.gd").break_snow(self,last_dir)
	if (map_data.get("unova_cold_floor",false) or map_data.get("frozen_floor",false)) and is_ice(player_pos) and last_dir!=Vector2i.ZERO and dir!=last_dir and can_step(last_dir):
		return false
	if map_data.has("emerald_original") and not emerald_current.is_empty():
		var current := _push_dir_of(emerald_current,player_pos)
		if current!=Vector2i.ZERO and dir!=current and can_step(current): return false
	match dir:
		Vector2i(0, 1): facing = "down"
		Vector2i(0, -1): facing = "up"
		Vector2i(-1, 0): facing = "left"
		Vector2i(1, 0): facing = "right"
	# Rapid water only permits a downstream step. Waterfall ascends through the field action.
	if dir != Vector2i.DOWN and (is_waterfall(player_pos + dir) or is_waterfall(player_pos)):
		_sync_player()
		return false
	var passage := _warp_from(player_pos, dir)
	var unova_ledge: bool=map_data.has("unova_native") and str(passage.get("source_warp","")).begins_with("ledge_")
	var rift_move:bool=passage.get("mechanism","") in FLOATING_MOVES
	if rift_move and not _clear_plate(passage,dir):
		_sync_player()
		return false
	if passage.get("water_current",false) and (not surfing or not is_water(player_pos)):return false
	if unova_ledge and not can_enter(Vector2i(int(passage.to.at[0]),int(passage.to.at[1])),dir,true):
		_sync_player()
		return false
	if passage.is_empty() and not can_step(dir):
		# 撞墙也要转身：原版顶着墙走，人是会转过脸来的
		_sync_player()
		return false
	_resume_neighbour()
	if track_layer:track_layer.begin_step(self)
	if map_data.has("mechanisms") and passage.is_empty(): HoennMechanisms.gate(self,player_pos+dir,dir,true)
	if not emerald_elevation.is_empty() and elevation_at(player_pos) != 15:
		last_elevation = elevation_at(player_pos)
	var skate_factor:=preload("res://core/kalos_skate_appearance.gd").speed(self,last_dir,dir)
	last_dir = dir
	anim_from = Vector2(player_pos)
	boundary_stride=Vector2.ZERO
	_surf_before_step = surfing
	var target := player_pos + dir
	var is_jump := false
	riding_current = unova_ledge and passage.get("water_current",false)
	scree_slide = unova_ledge and passage.get("source_warp","")=="ledge_scree"
	if rift_move or unova_ledge:
		player_pos=Vector2i(int(passage.to.at[0]),int(passage.to.at[1]))
		is_jump=not (scree_slide or riding_current) and (unova_ledge or passage.mechanism!="floating_ride")
	elif not passage.is_empty():
		player_pos = Vector2i(int(passage.at[0]), int(passage.at[1]))
	elif hop_wanted(dir):
		# 土坡：跨过坡沿落到坡下的可行格
		player_pos = jump_landing(dir)
		is_jump = true
	else:
		player_pos = target
	# 一上岸就不再是冲浪状态（原版走到浅滩也算上岸）
	if water_bike_ready() and is_water(player_pos):
		surfing=true
	elif surfing and not is_water(player_pos):
		surfing = false
	jumping = is_jump
	_step_duration = jump_dur if jumping else (run_dur * skate_factor if running and passage.is_empty() else walk_dur)
	if jumping and (map_data.has("platinum_ramps") or map_data.has("kalos_ramps")) and anim_from.distance_to(Vector2(player_pos))>3.0:
		_step_duration=0.37
	if map_data.has("spin_tiles"):
		var previous:=spin_vector
		spin_vector=spin_on(player_pos,previous)
		if spin_vector!=Vector2i.ZERO or previous!=Vector2i.ZERO:
			spin_phase=(spin_phase+1)%4
			_step_duration=0.095
			walk_carry=0.0
		else:spin_phase=-1
	if on_lift():
		_step_duration=0.105 if map_data.platinum_lift.has("stops") else 0.19
		walk_carry=0.0
	if riding_current:
		_step_duration=0.20
		walk_carry=0.0
	if scree_slide:
		_step_duration=clampf(sqrt(anim_from.distance_to(Vector2(player_pos)))*0.21,0.38,0.8)
		walk_carry=0.0
	if rift_move:
		_step_duration=clampf(sqrt(anim_from.distance_to(Vector2(player_pos)))*0.16,0.24,0.95)
		if not is_jump:
			if not is_instance_valid(_ride_stone):
				_ride_stone=Sprite2D.new()
				var tile:=AtlasTexture.new()
				tile.atlas=preload("res://assets/platinum_native/tiles.png")
				var id:int=map_data.get("platinum_ride_tile",0)
				tile.region=Rect2i(id%16*16,floori(float(id)/16.0)*16,16,16)
				_ride_stone.texture=tile
				add_child(_ride_stone)
			_ride_stone.visible=true
	walking = true
	# A slow frame can leave half a walking stride in reserve. That
	# amounts to an entire run stride on a newly pressed B or bicycle.
	walk_timer = minf(walk_carry,_step_duration*0.5)
	walk_carry = 0.0
	frame_col = 0 if scree_slide or riding_current or on_lift() else 1
	render_pos = anim_from
	_sync_player()
	# 走路时只认门；对话必须按 A，否则贴着 NPC 走过去会自动开口
	if not passage.is_empty():
		if not rift_move and not unova_ledge:
			_queue_passage(passage)
			if seam and seam.permits(self,dir):
				boundary_stride=Vector2(dir)
				if running:
					_step_duration=run_dur
					walk_timer=minf(walk_timer,_step_duration*0.5)
	else:
		_check_warp()
	return true

## 潜水：对着深水按 A 下潜 / 上浮
func toggle_dive() -> String:
	if not diving:
		if not is_deep(player_pos + _dir_vec()):
			return ""
		diving = true
		surfing = true
		return "潜进深水里了。"
	diving = false
	return "浮了上来。"


## The Platinum field marks the entire length of each rock climb, including
## horizontal climbs. Stop on the first legal landing beyond the marked run.
func platinum_climb_landing(origin: Vector2i, direction: Vector2i) -> Vector2i:
	var pos:=origin+direction
	if not is_climb(pos):return origin
	var behavior:int=emerald_climb[pos.y][pos.x]
	if (behavior==75 and direction.x!=0) or (behavior==76 and direction.y!=0):return origin
	while is_climb(pos) and int(emerald_climb[pos.y][pos.x])==behavior:pos+=direction
	return pos if can_enter(pos,direction) else origin

## 攀岩：对着岩壁往上翻两格
func climb_up() -> bool:
	var face := player_pos + _dir_vec()
	if not is_climb(face):
		return false
	if map_data.has("platinum_native"):
		var stop:=platinum_climb_landing(player_pos,_dir_vec())
		if stop==player_pos:return false
		warp_to(stop)
		return true
	if map_data.has("hgss"):
		var direction := _dir_vec()
		var field: Dictionary = map_data.hgss
		var behavior := preload("res://core/hgss_field.gd").word(field,face) & 255
		if (behavior==75 and direction.x!=0) or (behavior==76 and direction.y!=0): return false
		var landing := face
		while (preload("res://core/hgss_field.gd").word(field,landing)&255)==behavior:
			landing+=direction
		if not can_enter(landing,direction): return false
		warp_to(landing)
		return true
	# 先踩上岩壁这一格（它是障碍，普通移动进不去，攀岩可以），再往上翻一格
	player_pos = face
	for i in 2:
		var nxt := player_pos + Vector2i(0, -1)
		if nxt.y < 0 or nxt.x < 0 or nxt.x >= tile_size.x or nxt.y >= tile_size.y:
			break
		if is_climb(nxt):
			break
		if not can_enter(nxt, Vector2i(0, -1)):
			break
		player_pos = nxt
	render_pos = Vector2(player_pos)
	_sync_player()
	return true


## 朝水面按 A 上水；已经在海上按 A 下岸
func toggle_surf() -> String:
	if map_data.get("region","") in ["galar","armor","crown"]:return "这里要骑加装了浮囊的洛托姆自行车。"
	var face := player_pos + _dir_vec()
	if not surfing:
		if not is_water(face):
			return ""
		surfing = true
		if not can_enter(face, _dir_vec()) or not step(_dir_vec()):
			surfing = false
			return "这里不能下水。"
		if map_data.region=="kalos":
			bike=false
			preload("res://core/kalos_wheels.gd").cancel(self)
		return "用冲浪下水了。"
	if is_water(player_pos):
		if is_water(face) or not can_enter(face, _dir_vec()) or not step(_dir_vec()):
			return "靠近能站立的岸边才能上岸。"
	surfing = false
	return "回到岸上。"

## 立刻结束当前这一步（传送、自检时用，避免卡在半格）
func finish_walk() -> void:
	boundary_stride=Vector2.ZERO
	_dock_lift()
	if is_instance_valid(_ride_stone):_ride_stone.visible=false
	pending_warp = {}
	walk_carry = 0.0
	walking = false
	jumping = false
	scree_slide = false
	riding_current = false
	jump_lift = 0.0
	walk_timer = 0.0
	frame_col = 0
	render_pos = Vector2(player_pos)
	_sync_player()
	if map_data.has("reversal_branch"):preload("res://core/unova_reversal.gd").follow(self,player_pos)

## 原地按 A：不移动，只检查正前方有没有可交互对象
func step_interact() -> void:
	last_event = ""
	if walking:
		return
	if map_data.has("platinum_gym") and preload("res://core/platinum_gym.gd").interact(self): return
	var panel := warp_at(player_pos + _dir_vec())
	if panel.get("trigger", "") == "panel":
		_queue_passage(panel)
		return
	# Older authored maps also allow A on a standing warp.
	var row := warp_at(player_pos)
	if not row.is_empty() and (not row.has("trigger") or row.get("mechanism","")=="distortion_lift"):
		_queue_passage(row)
		return
	_check_talk()

func _queue_passage(row: Dictionary) -> void:
	pending_warp = row.to
	if row.get("atlas","")=="world" and pending_warp.region in ["sinnoh","unova"]:
		var db=get_node("/root/Data")
		pending_warp=preload("res://core/world_passages.gd").unova_terminus(map_data,pending_warp,db.unova_era)
		pending_warp=preload("res://core/world_passages.gd").atlas_return(map_data,pending_warp,db.load_map(pending_warp.region,pending_warp.map))
	if row.get("turnback_maze",false): pending_warp=preload("res://core/platinum_maze.gd").destination(self,row)
	if map_data.has("platinum_gym"): pending_warp=preload("res://core/platinum_gym.gd").destination(self,row)
	if map_data.has("emerald_original"):
		pending_warp=preload("res://core/hoenn_field.gd").destination(map_data,pending_warp,taken,Time.get_time_dict_from_system().hour)
	last_event = "warp:" + JSON.stringify(row.to)

func _check_warp() -> void:
	var row := warp_at(player_pos)
	if not row.is_empty() and row.get("trigger", "step") == "step":
		_queue_passage(row)

## 只有按下 A 才检查对话目标，走路不会自动触发
var last_obj: Dictionary = {}

func _check_talk() -> void:
	var dir_vec := _dir_vec()
	var face := player_pos + dir_vec
	var npc := _npc_at(face)
	# 隔着柜台也能说话：原版柜台（宝可梦中心、商店）就是这样，
	# 人站不上去，但能跟柜台后面的 NPC 对话。往前一格被挡时再看一格。
	if npc.is_empty() and is_desk(face):
		npc = _npc_at(face + dir_vec)
	if not npc.is_empty():
		var index := npcs.find(npc)
		if index>=0 and index*2+1<_npc_nodes.size():
			var sprite: Sprite2D = _npc_nodes[index*2+1]
			_resume_neighbour()
			if sprite.has_meta("neighbour_job"):
				_turned_neighbour=sprite
				Neighbour.face(sprite,sprite.get_meta("neighbour_job"),{"left":"right","right":"left","up":"down","down":"up"}[facing])
			var atlas_identity := str(sprite.get_meta("atlas_identity",""))
			if not atlas_identity.is_empty():
				REGIONAL_CASTS[map_data.region].draw(sprite,atlas_identity,{"left":"right","right":"left","up":"down","down":"up"}[facing])
			var unova_identity := str(sprite.get_meta("unova_identity",""))
			if not unova_identity.is_empty():
				preload("res://core/unova_cast.gd").draw(sprite,unova_identity,{"left":"right","right":"left","up":"down","down":"up"}[facing])
			var sinnoh_identity := str(sprite.get_meta("sinnoh_identity",""))
			if not sinnoh_identity.is_empty():
				SinnohCast.draw(sprite,sinnoh_identity,{"left":"right","right":"left","up":"down","down":"up"}[facing])
			var identity := str(sprite.get_meta("johto_identity",""))
			if not identity.is_empty() and not npc.has("apricorn"):
				var turn: String = {"left":"right","right":"left","up":"down","down":"up"}[facing]
				JohtoCast.draw(sprite,identity,turn)
		if map_data.has("emerald_original") and npc.has("source_gfx") and index>=0 and index*2+1<_npc_nodes.size():
			var turn: String={"up":"down","down":"up","left":"right","right":"left"}[facing]
			preload("res://core/hoenn_field.gd").draw(_npc_nodes[index*2+1],npc,turn)
		last_npc = npc
		last_event = "talk:" + String(npc.get("name", ""))
		return
	# 面前没有人的话，看看是不是告示牌 / 道具球 / 树果树 / 翻过的土
	var o := object_at(face)
	if not o.is_empty():
		last_obj = o
		if o.has("unova_seal_index"):
			last_obj=o.merged({"text":preload("res://core/unova_league.gd").gallery(int(o.unova_seal_index),terrain_phase)},true)
		elif o.get("street_notice",false) and map_data.get("hoenn_art",{}).get("league_lamps",{}).has("shauntal"):
			last_obj = o.merged({"text":preload("res://core/unova_league.gd").guide(terrain_phase)},true)
		last_event = "obj:" + String(o.get("kind", ""))
		return
	# 脚下踩着的隐藏道具（原版用探宝器，这里站着按 A 也能翻出来）
	var under := object_at(player_pos)
	if not under.is_empty():
		last_obj = under
		last_event = "obj:" + String(under.get("kind", ""))

## 拼过的大地图按位置报具体地名：站在真新镇就不该显示"真新镇～尼比市"
func area_at(pos: Vector2i) -> Dictionary:
	for area in map_data.get("areas", []):
		if pos.y < int(area.get("y0",0)) or pos.y >= int(area.get("y1",0)):
			continue
		if area.has("x0") and (pos.x < int(area.x0) or pos.x >= int(area.x1)):
			continue
		return area
	return {}

func area_name() -> String:
	return str(area_at(player_pos).get("name",map_data.get("name","")))

## HUD 用的一行地名
func display_name() -> String:
	var sub := area_name()
	var full := String(map_data.get("name", ""))
	var cabins: Array = map_data.get("hoenn_art",{}).get("compartments",[])
	for i in cabins.size():
		var r: Array = cabins[i]
		if Rect2i(r[0],r[1],r[2],r[3]).has_point(player_pos*TILE+Vector2i(8,8)):
			var labels:Array=map_data.hoenn_art.get("compartment_names",[])
			if i<labels.size():return "%s·%s" % [full,labels[i]]
			return "%s·%02d 号舱" % [full,i+1]
	if sub == "" or sub == full:
		return full
	var region := String(map_data.get("region", ""))
	if region == "kanto":
		return "关都·" + sub
	return full

## A trainer on the bridge cannot stop a swimmer underneath, call down
## through masonry or be addressed through the bridge from the valley.
func actor_level(p:Vector2i)->bool:
	if not overpass.get("stacked_actors",false):return true
	var height:=elevation_at(p)
	if height==0:return true
	if height==15:
		return (last_elevation!=int(overpass.lower) if (player_pos-p).length_squared()!=1 else not below_deck())
	if elevation_at(player_pos)==0:return true
	return (height==int(overpass.lower))==below_deck()

func _npc_at(p: Vector2i) -> Dictionary:
	if not actor_level(p):return {}
	for n in npcs:
		if n.get("pass_through",false):continue
		var at: Array = n.get("at", [0, 0])
		if Vector2i(int(at[0]), int(at[1])) == p:
			return n
	return {}

## 柜台 / 桌子：挡人，但南北两侧都是地面，站着能看过去、隔着说话。
## 火红的柜台只有一部分标了 MB_COUNTER，剩下的（带电脑那几格）是靠碰撞位挡的，
## 所以这里按形状判：被挡、且上下一格都能走，就当柜台处理。
func is_desk(p: Vector2i) -> bool:
	if not blocked_by_terrain(p):
		return false
	if is_counter(p):
		return true
	# In the planned streets a low fence, seat or narrow tree trunk
	# has the same footprint as a desk. Only a marked counter serves.
	if map_data.has("walkways") and not map_data.hoenn_art.get("indoor_light",false):return false
	# A new room enumerates its service desks. Do not talk through a
	# bookshelf, exhibit or thin partition to a person in the next bay.
	if map_data.has("service_counters") or map_data.get("physics",{}).get("authored_counters",false):return false
	# 只按地形判：NPC 站在柜台后面属于正常情况，不能因为那儿站着人就不把它当柜台
	return not blocked_by_terrain(p + Vector2i(0, -1)) and not blocked_by_terrain(p + Vector2i(0, 1))

## 柜台格：能挡人，但可以隔着一张柜台跟后面的人说话
func is_counter(p: Vector2i) -> bool:
	if map_data.has("service_counters"):
		return service_cells.has(p)
	if p.y < 0 or p.y >= emerald_counter.size():
		return false
	var row: Array = emerald_counter[p.y]
	if p.x < 0 or p.x >= row.size():
		return false
	return int(row[p.x]) == 1

func _dir_vec() -> Vector2i:
	match facing:
		"up": return Vector2i(0, -1)
		"down": return Vector2i(0, 1)
		"left": return Vector2i(-1, 0)
		_: return Vector2i(1, 0)

## 相机别越过地图边界，否则边缘会露出黑底
func _field_actor_scale() -> float:
	if map_data.has("hgss"): return 1.0
	# One Crystal block projects two native walking tiles onto one world cell.
	return 0.5 if str(map_data.get("emerald","")).begins_with("johto_") else 1.0

func _apply_cam_limits() -> void:
	if cam == null:
		return
	cam.zoom = Vector2(3,3) if map_data.get("region","") == "johto" and tile_size.x <= 6 and tile_size.y <= 6 else Vector2(2,2)
	var framing:Dictionary=map_data.get("hoenn_art",{}).get("field_framing",{})
	if framing.has("zoom"):cam.zoom=Vector2.ONE*clampf(float(framing.zoom),1.,3.)
	var viewport_size := Vector2i((Vector2(480, 320) / cam.zoom).ceil())
	var bounds := preload("res://core/hgss_field.gd").camera_bounds(map_data, tile_size * TILE, viewport_size)
	cam.limit_left = bounds.position.x
	cam.limit_top = bounds.position.y
	cam.limit_right = bounds.end.x
	cam.limit_bottom = bounds.end.y

## 原版图集是横排九帧，顺序不是「每方向三帧」，而是：
## 0 朝南站 / 1 朝北站 / 2 朝西站 / 3,4 朝南走 / 5,6 朝北走 / 7,8 朝西走，
## 朝东一律用朝西镜像。之前按 3x3 分块取帧，走起来会串到别的方向上去。
const FACE_FRAME := {"down": 0, "up": 1, "left": 2, "right": 2}
const WALK_A := {"down": 3, "up": 5, "left": 7, "right": 7}
const WALK_B := {"down": 4, "up": 6, "left": 8, "right": 8}

## 调试/自检用：当前精灵帧号与是否水平翻转
func debug_sprite() -> Dictionary:
	return {"frame": int(_player_sprite.frame), "flip": bool(_player_sprite.flip_h)}

## 操作区占了下半屏，镜头要往人物下方看一点，人物才会落在上半屏中间
var view_shift := 0.0

func below_deck() -> bool:
	if overpass.is_empty(): return false
	var height := elevation_at(player_pos)
	return (last_elevation if height == 15 else height) == int(overpass.lower)

func _deck_lift(tile: Vector2i) -> float:
	if not Rect2i(Vector2i.ZERO,tile_size).has_point(tile): return 0.0
	if not overpass.has("lift"):return 0.0
	return float(overpass.lift[tile.y][tile.x])

func _project_ramp(pos: Vector2) -> float:
	if overpass.is_empty() or below_deck(): return 0.0
	var tile := Vector2i(pos.floor())
	var delta := pos - Vector2(tile)
	var rise := _deck_lift(tile)
	if delta.x > 0.0: return roundf(lerpf(rise,_deck_lift(tile+Vector2i.RIGHT),delta.x))
	if delta.y > 0.0: return roundf(lerpf(rise,_deck_lift(tile+Vector2i.DOWN),delta.y))
	return rise

## The layer and cast must agree on which opening the player is using.
## An east-west waterway opens a north-south bridge, and vice versa.
func open_arch()->Rect2i:
	if not overpass.has("underlay") or not below_deck():return Rect2i()
	var deck:Array=overpass.deck
	for i in overpass.arches.size():
		var arch:Array=overpass.arches[i]
		var t:int=int(arch[2]) if arch.size()>2 else int(deck[1])/TILE
		var end:int=int(arch[3])+1 if arch.size()>2 else int(deck[1]+deck[3])/TILE
		var area:=Rect2i(int(arch[0]),t,int(arch[1])-int(arch[0])+1,end-t)
		var sideways:bool=arch.size()>4 and arch[4]
		var mouth:=area.grow_individual(1,0,1,0) if sideways else area.grow_individual(0,1,0,1)
		if overpass.has("aprons") and not sideways:
			# The back rail covers the second tile north of the pavement.
			mouth=mouth.grow_individual(0,1,0,0)
		if mouth.has_point(player_pos):
			var pixels:=Rect2i(area.position*TILE,area.size*TILE)
			if overpass.has("aprons"):
				var pad:Array=overpass.aprons[i]
				return pixels.grow_individual(int(pad[0]),int(pad[1]),int(pad[2]),int(pad[3]))
			return pixels.grow_individual(0,4,0,4) if sideways else pixels.grow_individual(4,0,4,0)
	return Rect2i()

func _open_span() -> void:
	if not overpass.get("stacked_actors",false):return
	var active:=open_arch()
	for i in mini(npcs.size(),_npc_nodes.size()>>1):
		var at:Array=npcs[i].at
		var tile:=Vector2i(int(at[0]),int(at[1]))
		if elevation_at(tile)!=15:continue
		var show_here:=not active.has_point(tile*TILE+Vector2i.ONE*(TILE/2))
		_npc_nodes[i*2].visible=show_here and _npc_nodes[i*2].get_meta("on_deck",true)
		_npc_nodes[i*2+1].visible=show_here

func _sync_player() -> void:
	if _player_sprite == null:
		return
	if not overpass.is_empty():_open_span()
	var f: int = int(FACE_FRAME.get(facing, 0))
	var afloat := surfing and is_water(player_pos)
	var saddle:=preload("res://core/kalos_rides.gd").at(map_data,player_pos) if not afloat else 0
	var riding:bool=bike and map_data.get("region","") in ["galar","armor","crown","kalos","sinnoh"]
	var water_ride:bool=riding and afloat and water_bike_ready()
	var sheet: Texture2D = PLAYER_SURF if afloat else PLAYER_WALK
	if riding and not afloat and map_data.region=="kalos":sheet=preload("res://core/kalos_wheels.gd").sheet(taken)
	elif riding and (not afloat or water_ride):
		sheet=preload("res://assets/galar/rotom_bike_water.png") if water_ride else preload("res://assets/galar/rotom_bike_land.png")
	elif not str(taken.get("g_gym_uniform","")).is_empty():
		sheet=preload("res://core/galar_league_gyms.gd").uniform_texture(str(taken.g_gym_uniform),afloat,sheet)
	elif taken.get("g_grass_uniform_worn",false):sheet=preload("res://assets/galar/grass_gym/uniform_surf.png") if afloat else preload("res://assets/galar/grass_gym/uniform_walk.png")
	elif taken.get("a_guide_worn",false):sheet=preload("res://assets/alola/guide_player_surf.png") if afloat else preload("res://assets/alola/guide_player_emerald.png")
	elif taken.has("ks_cap"):sheet=preload("res://core/kalos_skate_appearance.gd").sheet(sheet,taken.ks_cap,afloat)
	if not riding and (not str(taken.get("g_fashion_worn","")).is_empty() or not str(taken.get("g_fashion_hair","")).is_empty()):
		sheet=preload("res://core/galar_fashion.gd").sheet(sheet,taken,afloat)
	if saddle:sheet=preload("res://core/kalos_rides.gd").sheet(saddle,PLAYER_WALK)
	if _player_sprite.texture != sheet:
		_player_sprite.texture = sheet
		_player_sprite.hframes = 3 if afloat else 9
	if not afloat and frame_col == 1:
		f = int(WALK_A.get(facing, 0))
	elif not afloat and frame_col == 2:
		f = int(WALK_B.get(facing, 0))
	var pose:=facing
	if walking and spin_phase>=0:
		pose=["down","left","up","right"][spin_phase]
		f=FACE_FRAME[pose]
	_player_sprite.frame = f
	_player_sprite.flip_h = pose == "right"
	preload("res://core/kalos_skate_appearance.gd").pose(self,_player_sprite)
	# 取整到物理像素：不取整的话像素图会每帧落在半像素上，
	# 描边时粗时细、看着像在抖
	var px: float = round(render_pos.x * TILE)
	var py: float = round(render_pos.y * TILE)
	var ramp := _project_ramp(render_pos)
	var lift: float = round(jump_lift) + ramp
	# 16x32 的人物图要「脚踩格子下沿」，不是「身子居中」：
	# 居中会让脚多踩下半格，看起来就像站在下面那张桌子上
	var actor_scale := _field_actor_scale()
	_player_sprite.scale = Vector2.ONE * actor_scale
	_player_shadow.scale = _player_sprite.scale
	_player_sprite.position = Vector2(px + TILE / 2, py + TILE * (1.0 - actor_scale) - lift)
	_player_sprite.offset = Vector2(0, -4 if saddle else 4 if afloat and not water_ride else 0)
	_player_shadow.visible = not afloat
	_player_sprite.z_index = Z_ACTOR + int(render_pos.y) * 2
	if is_instance_valid(_ride_stone) and _ride_stone.visible:
		_ride_stone.position=render_pos*TILE+Vector2(TILE/2.0,TILE/2.0)
		_ride_stone.z_index=_player_sprite.z_index-2
	_player_shadow.position = Vector2(px + TILE / 2, py + TILE - 2 - ramp)
	_player_shadow.z_index = Z_ACTOR + int(render_pos.y) * 2 - 1
	seat.pose(self,_player_sprite)
	if cam:
		# 相机按屏幕像素取整（zoom=2 时 1 屏幕像素 = 0.5 世界像素），
		# 否则背景每帧落在半像素上，整幅画面在轻微地抖
		var layout:Dictionary=map_data.get("hoenn_art",{})
		if layout.has("compartments"):
			var window:=preload("res://core/field_compartments.gd").room(layout.compartments,Vector2(px+8.,py+8.))
			if window.has_area():
				# A stateroom fits in one view. Long north and south corridors share
				# a map but need independent tracking all the way to their last doors.
				var scale_factor:=float(layout.get("compartment_zoom",2.2))
				cam.zoom=Vector2.ONE*scale_factor
				var half:=Vector2(240,160)/scale_factor
				var center:=Vector2(window.get_center())
				var travel:=(Vector2(window.size)*.5-half).max(Vector2.ZERO)
				var focus:=Vector2(px+8.,py+8.).clamp(center-travel,center+travel)
				cam.position=(focus*scale_factor).round()/scale_factor
				return
			cam.zoom=Vector2.ONE*float(layout.field_framing.zoom)
		# Look toward the roofline only as a plaza comes into view. The
		# height envelope is continuous across overlapping approaches.
		var rise:=0.
		var framing:Dictionary=layout.get("field_framing",{})
		var base_zoom:=float(framing.get("zoom",2.))
		var overview:=0.
		for q in framing.get("views",[]):
			var dx:=absf(render_pos.x-float(q[0]))/float(q[2])
			var dy:=absf(render_pos.y-float(q[1]))/float(q[3])
			var weight:=1.-smoothstep(.18,1.,maxf(dx,dy))
			rise=maxf(rise,float(q[4])*weight)
			# A tall attraction may need a little more distance. Approach
			# and leave at the same rate, restoring the regular scale even
			# on the frame that leaves the last viewing area.
			if q.size()>5:
				var zoom_out:=lerpf(base_zoom,clampf(float(q[5]),1.,base_zoom),weight)
				overview=minf(overview,zoom_out) if overview>0. else zoom_out
		# Cross-fade from the actual landmark scale. Opening or closing
		# the neighbour can reset the limits and the default zoom.
		var local_zoom:=overview if overview>0. else base_zoom
		if seam and seam.frame(self,layout,Vector2(px+8.,py+8.),view_shift-rise,local_zoom):return
		if seam or overview>0.:cam.zoom=Vector2.ONE*local_zoom
		var z: float = maxf(cam.zoom.x, 0.001)
		cam.position = Vector2(
			round((px + TILE / 2) * z) / z,
			round((py + TILE / 2 + view_shift - rise) * z) / z)

func _mask_at(p: Vector2i, kind: int) -> int:
	var mask := 0
	if tile_at(p + Vector2i(0, -1)) == kind: mask |= 1
	if tile_at(p + Vector2i(1, 0)) == kind: mask |= 2
	if tile_at(p + Vector2i(0, 1)) == kind: mask |= 4
	if tile_at(p + Vector2i(-1, 0)) == kind: mask |= 8
	return mask

## 按名字稳定分配一套 NPC 角色，同一个人每次进来长得一样
const NpcAppearance := preload("res://core/npc_appearance.gd")
const NPC_ROLES := [
	["护士", "nurse"], ["馆主", "brock"], ["水手", "sailor"], ["港口", "sailor"],
	["商人", "man"], ["老板", "man"], ["老伯", "old_man"], ["老人", "old_man"],
	["爷爷", "old_man"], ["少女", "lass"], ["女孩", "lass"], ["少年", "youngster"],
	["小子", "youngster"], ["捕虫", "bug_catcher"], ["登山", "hiker"],
	["训练家", "cooltrainer_m"], ["游客", "camper"], ["旅人", "camper"],
	["登记员", "clerk"], ["前台", "teala"], ["师傅", "man"], ["工", "man"],
	["博士", "expert_m"], ["研究员", "expert_m"], ["居民", "woman"], ["女孩", "lass"], ["男孩", "boy"],
]

func _npc_texture(name: String) -> Texture2D:
	for pair in NPC_ROLES:
		if name.contains(String(pair[0])):
			var path := "res://assets/npc/%s.png" % String(pair[1])
			if ResourceLoader.exists(path):
				var tex: Texture2D = load(path)
				if tex != null:
					return tex
	# 匹配不到时退回一张单帧人物图，绝不能返回玩家的九帧行走图，
	# 否则一张图里有九个人，看着就是"一堆奇怪的小人"
	var fallback := "res://assets/npc/man.png"
	if ResourceLoader.exists(fallback):
		return load(fallback)
	if _npc_textures.is_empty():
		return _player_sprite.texture
	var h := 0
	for i in name.length():
		h = (h * 31 + name.unicode_at(i)) % 100000
	return _npc_textures[h % _npc_textures.size()]

func _texture_for(p: Vector2i, t: int) -> Texture2D:
	if t == 3:
		return _frames[PATH_BASE + _mask_at(p, 3)]
	if t == 2:
		return _frames[WATER_BASE + _mask_at(p, 2)]
	var list: Array = SOLO.get(t, [0])
	if list.size() == 1:
		return _frames[int(list[0])]
	# 整数哈希散开：避免用 x*7+y*13 这类线性式，否则会散出斜条纹
	var h: int = (p.x * 73856093) ^ (p.y * 19349663) ^ ((p.x * p.y) * 83492791)
	h = absi(h)
	return _frames[int(list[h % list.size()])]

const MANSION_FLAG := "mansion_secret_switch"
var mansion_switches: Array[Vector2i] = []
var quest_door_open := false
var quest_door_tile := Vector2i(-2,-2)
var quest_door_flag := ""

func _quest_passage_open(flags: Dictionary) -> bool:
	if quest_door_flag == "ember_ruby_requested":
		return flags.get("got_ember_ruby",false) or flags.get("delivered_ember_ruby",false) or (flags.get("beat_ember_grunt_1",false) and flags.get("beat_ember_grunt_2",false))
	return flags.get(quest_door_flag,false)

func set_mansion_switch(active: bool) -> void:
	if mansion_switches.is_empty():
		return
	taken[MANSION_FLAG] = active
	_rebuild()

func _rebuild(story_flags: Variant = null) -> void:
	if seam:
		seam.clear(self)
		seam=null
	for n in _tile_nodes:
		# queue_free() runs at frame end. A retiring field and its animations
		# must stop reading the new map and player cell immediately.
		n.queue_free()
		if n is EmeraldField and n.get_parent()==self:remove_child(n)
	_tile_nodes.clear()
	track_layer=null
	ranch_layer=null
	sanctum_lights=null

	if map_data.has("hgss"):
		mansion_switches.clear()
		quest_door_flag = ""
		quest_door_tile = Vector2i(-2,-2)
		preload("res://core/hgss_field.gd").draw(self)
		preload("res://core/hgss_azalea.gd").draw(self)
		_draw_npcs()
		_draw_objects()
		apply_light()
		return
	var plan := EmeraldField.plan_for(map_data)
	terrain_phase = ""
	if plan.has("story_scenery"):
		var state_flags:Dictionary=taken if story_flags==null else story_flags
		var scenery:Array=plan.story_scenery
		if state_flags.get(scenery[0],false):
			terrain_phase=scenery[0]
			plan=plan.duplicate(true)
			for prop in plan.p:
				if prop[0]==scenery[1]:prop[0]=scenery[2]
	if plan.has("plant_gate"):
		plan=preload("res://core/kalos_geometry.gd").plant(self,plan,taken if story_flags==null else story_flags)
	if plan.has("prism_tower"):
		plan=preload("res://core/kalos_geometry.gd").tower(self,plan,taken if story_flags==null else story_flags)
	if plan.has("league_lamps"):
		terrain_phase = preload("res://core/unova_league.gd").seals(taken if story_flags==null else story_flags)
	if plan.has("siege_layer"):
		terrain_phase = preload("res://core/unova_seasons.gd").siege_phase(taken if story_flags==null else story_flags)
	if map_data.get("id","") in ["kalos_geosenge","kalos_crystals"]:
		plan=preload("res://core/kalos_geometry.gd").town(self,plan,taken if story_flags==null else story_flags)
	var mansion: Dictionary = plan.get("mansion",{})
	mansion_switches.clear()
	for xy in mansion.get("statues",[]):
		mansion_switches.append(Vector2i(int(xy[0]),int(xy[1])))
	var overrides: Array = []
	if map_data.has("platinum_gym"):
		emerald_collision=map_data.physics.collision.duplicate(true)
		overrides=preload("res://core/platinum_gym.gd").overrides(self)
	if map_data.has("mechanisms"):
		emerald_collision=map_data.physics.collision.duplicate(true)
		overrides=HoennMechanisms.overrides(self,taken if story_flags==null else story_flags)
		emerald_slide=map_data.physics.get("slide",[]).duplicate(true)
		if map_data.mechanisms.has("hill"):
			var course: Dictionary=preload("res://core/hoenn_hill.gd").course(self)
			emerald_ledge=course.ledge
			emerald_slide=course.slide
		if map_data.mechanisms.has("stairs") and not emerald_slide.is_empty():
			for tile in overrides: emerald_slide[int(tile[1])][int(tile[0])]=0
	if not mansion_switches.is_empty() and taken.has(MANSION_FLAG):
		overrides = mansion.on if taken[MANSION_FLAG] else mansion.off
	var quest_door: Dictionary = plan.get("quest_door",{})
	quest_door_flag = quest_door.get("flag","")
	quest_door_tile = Vector2i(-2,-2)
	quest_door_open = false
	if not quest_door.is_empty():
		quest_door_open = _quest_passage_open(taken if story_flags == null else story_flags)
		var state: Array = quest_door.open if quest_door_open else quest_door.closed
		quest_door_tile = Vector2i(int(state[0]),int(state[1]))
		overrides.append(state)
	if map_data.get("source_id","")=="MAP_JAGGED_PASS":
		var progress: Dictionary = taken if story_flags==null else story_flags
		var states: Dictionary = preload("res://core/hoenn_campaign.gd").data().jagged
		overrides.append_array(states.open if progress.get("h_magma_gate",false) else states.closed)
	if map_data.get("region","") in ["kanto","sevii"]:
		overrides = overrides.duplicate()
		overrides.append_array(preload("res://core/kanto_campaign.gd").tiles(map_data.id,taken if story_flags==null else story_flags))
	for row in overrides:
		emerald_collision[int(row[1])][int(row[0])] = int(row[4])
	if not plan.is_empty():
		var field := EmeraldField.new()
		add_child(field)
		field.setup(self, plan, overrides)
		if map_data.has("ranch_pens"):
			ranch_layer=load("res://core/ranch_stock.gd").new()
			field.add_child(ranch_layer)
			ranch_layer.populate(self)
		if cam and plan.has("neighbours"):seam=preload("res://core/field_seam.gd").new()
		if plan.has("snow_path") or plan.has("sand_path"):
			track_layer=preload("res://core/field_tracks.gd").new()
			field.add_child(track_layer)
			track_layer.setup(tile_size,plan)
		if plan.has("sanctum"):
			sanctum_lights=preload("res://core/platinum_inlay.gd").new()
			field.add_child(sanctum_lights)
		if map_data.has("rollers"):
			var machinery:=preload("res://core/kalos_conveyor.gd").new()
			machinery.world=self
			field.add_child(machinery)
		if map_data.has("kalos_native") or map_data.has("alola_native") or plan.has("street_doors"):
			var exits:=preload("res://core/kalos_exit_signs.gd").new()
			exits.name="ExitSigns"
			field.add_child(exits)
			exits.setup(self,map_data.warps)
		if map_data.has("mechanisms"): HoennMechanisms.draw(field,self)
		_tile_nodes.append(field)
	else:
		_build_legacy_ground()

	if map_data.get("id","") == preload("res://core/johto_campaign.gd").SWITCH_ROOM:
		preload("res://core/johto_campaign.gd").draw_shutters(self,taken if story_flags==null else story_flags)
	if map_data.get("id","")=="johto_ilex_forest" and taken.get("j_forest_path_clear",false):
		var clear_tile := Sprite2D.new()
		clear_tile.texture = load("res://assets/field/crystal_ilex_cut.png")
		clear_tile.centered = false
		clear_tile.scale = Vector2(0.5,0.5)
		clear_tile.position = Vector2(4,12)*TILE
		clear_tile.z_index = 1
		add_child(clear_tile)
		_tile_nodes.append(clear_tile)
	_draw_npcs()
	_draw_objects()
	apply_light()

func refresh_story_actors(flags: Dictionary) -> void:
	if seam:seam.refresh(self,flags)
	if map_data.get("platinum_flower","")=="closed" and flags.get("s_flower_path",false):
		var here:=player_pos
		load_map(map_data)
		warp_to(here)
	var updated := preload("res://core/frlg_actors.gd").roster(map_data,flags)
	for row in npcs:
		if row.get("form_items",false): updated.append(row)
	npcs = updated
	var scenery:Array=map_data.get("hoenn_art",{}).get("story_scenery",[])
	if scenery and (terrain_phase==scenery[0])!=bool(flags.get(scenery[0],false)):
		_rebuild(flags)
		return
	if map_data.get("hoenn_art",{}).has("plant_gate") and terrain_phase!=preload("res://core/kalos_geometry.gd").grid_state(flags):
		_rebuild(flags)
		return
	if map_data.get("hoenn_art",{}).has("prism_tower") and terrain_phase!=preload("res://core/kalos_geometry.gd").lights(flags):
		_rebuild(flags)
		return
	if map_data.get("hoenn_art",{}).has("league_lamps") and terrain_phase!=preload("res://core/unova_league.gd").seals(flags):
		_rebuild(flags)
		return
	if map_data.get("hoenn_art",{}).has("siege_layer") and terrain_phase!=preload("res://core/unova_seasons.gd").siege_phase(flags):
		_rebuild(flags)
		return
	if map_data.get("id","") in ["kalos_geosenge","kalos_crystals"] and terrain_phase!=preload("res://core/kalos_geometry.gd").phase(flags):
		_rebuild(flags)
		return
	if map_data.has("platinum_gym"):
		_rebuild(flags)
		return
	if map_data.has("mechanisms"):
		HoennMechanisms.adjust_actors(self,npcs)
		_rebuild(flags)
		return
	if map_data.get("id","") == preload("res://core/johto_campaign.gd").SWITCH_ROOM:
		_rebuild(flags)
	elif (not quest_door_flag.is_empty() and _quest_passage_open(flags) != quest_door_open) or (map_data.get("region","") in ["kanto","sevii"] and not preload("res://core/kanto_campaign.gd").field_rules(map_data.id).is_empty()):
		_rebuild(flags)
	else:
		_draw_npcs()
		if map_data.has("reversal_branch"):preload("res://core/unova_reversal.gd").follow(self,player_pos)

var _orchards := {}
var _next_crop := 0
var _crop_clock := 0.0

func refresh_orchards() -> void:
	_next_crop=0
	if _orchards.is_empty():return
	var game=get_parent()
	var kalos:bool=map_data.has("kalos_trellis")
	var beds: Dictionary=game.save_data.get("kalos_garden" if kalos else "sinnoh_berries",{}) if game and game.has_method("_flags") else {}
	var now:=int(Time.get_unix_time_from_system())
	for key in _orchards:
		var s: Sprite2D=_orchards[key]
		var ready:int
		if kalos:
			var crop:=preload("res://core/kalos_side_orchard.gd").view(beds.get(key,{}),now)
			s.texture=EmeraldField.prop_texture(crop.art)
			s.modulate=Color(0.73,0.88,1.12) if crop.wet else Color.WHITE
			ready=int(crop.next)
		else:
			var prop:=preload("res://core/sinnoh_field.gd").orchard_art(beds,key,now)
			s.texture=EmeraldField.prop_texture(prop)
			ready=int(beds.get(key,{}).get("ready",0))
		if ready>now and (_next_crop==0 or ready<_next_crop):_next_crop=ready

func _resume_neighbour() -> void:
	if is_instance_valid(_turned_neighbour):
		Neighbour.face(_turned_neighbour,_turned_neighbour.get_meta("neighbour_job"),_turned_neighbour.get_meta("neighbour_facing"))
	_turned_neighbour=null

# Project actors and tall props from a neighbouring map into the
# player's row order. Keep terrain, shadows and overlays in their own
# layers. Only the near edge of a large adjoining field is visible.
func field_actor_layer(row:int) -> int:
	return maxi(12, Z_ACTOR + (row + backdrop_row) * 2)

func _draw_npcs() -> void:
	_turned_neighbour=null
	_orchards.clear()
	for node in _npc_nodes:
		node.hide()
		node.queue_free()
	_npc_nodes.clear()
	for n in npcs:
		var at: Array = n.get("at", [0, 0])
		var s := Sprite2D.new()
		var johto: bool = map_data.get("region","")=="johto"
		var identity := JohtoCast.character(n) if johto else ""
		var tex: Texture2D
		var unova_identity: String = preload("res://core/unova_cast.gd").character(n) if map_data.has("unova_native") else ""
		var atlas_identity: String = REGIONAL_CASTS[map_data.region].character(n) if REGIONAL_CASTS.has(map_data.get("region","")) else ""
		var sinnoh_identity := SinnohCast.character(n) if map_data.has("platinum_native") else ""
		var field_prop: String = n.get("field_prop", n.get("unova_prop", ""))
		if not field_prop.is_empty():
			tex=EmeraldField.prop_texture(field_prop)
		elif not atlas_identity.is_empty():
			s.set_meta("atlas_identity",atlas_identity)
			REGIONAL_CASTS[map_data.region].draw(s,atlas_identity,n.get("facing","down"))
			tex=s.texture
		elif not unova_identity.is_empty():
			s.set_meta("unova_identity",unova_identity)
			preload("res://core/unova_cast.gd").draw(s,unova_identity,n.get("facing","down"))
			tex=s.texture
		elif not sinnoh_identity.is_empty():
			s.set_meta("sinnoh_identity",sinnoh_identity)
			SinnohCast.draw(s,sinnoh_identity,n.get("facing","down"))
			tex=s.texture
		elif n.has("source_gfx") and map_data.has("emerald_original"):
			preload("res://core/hoenn_field.gd").draw(s,n,n.get("facing","down"))
			tex=s.texture
		elif not identity.is_empty():
			s.set_meta("johto_identity",identity)
			JohtoCast.draw(s,identity,JohtoCast.facing(n.get("hgss_facing","down")))
			tex=s.texture
		elif johto and (n.get("name","")=="道具球" or n.has("gives_mon")):
			tex = EmeraldField.prop_texture("pickup")
		elif not n.has("starter_balls"):
			var job:=Neighbour.job(n,str(map_data.get("region","")))
			if job!="":
				s.set_meta("neighbour_job",job)
				s.set_meta("neighbour_facing",n.get("facing","down"))
				Neighbour.face(s,job,s.get_meta("neighbour_facing"))
				tex=s.texture
			if tex==null:tex = NpcAppearance.texture_for(n)
		if tex == null and not n.has("starter_balls"):
			var gfx := String(n.get("gfx", ""))
			var legacy := "res://assets/npc/%s.png" % gfx
			tex = load(legacy) if gfx != "" and ResourceLoader.exists(legacy) else _npc_texture(str(n.get("name", "")))
		s.texture = tex
		s.scale = Vector2.ONE * _field_actor_scale()
		if n.has("kalos_trainer") and n.get("in_water_pose",false):s.flip_h=n.get("facing","")=="right"
		s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		var sh := Sprite2D.new()
		sh.scale = s.scale
		s.scale *= float(n.get("field_zoom",1.0))
		sh.texture = _shadow_tex
		sh.visible = field_prop.is_empty() and not n.get("in_water_pose",false) and tex!=null and not (n.has("apricorn") or n.has("gives_mon") or n.get("name","")=="道具球")
		if n.get("apparition",false) or n.get("unova_side","")=="b2_lunar":
			s.modulate=Color(0.78,0.91,1.0,0.68)
			sh.visible=false
		var nz: int = field_actor_layer(int(at[1]))
		if n.get("source_gfx","")=="OBJ_EVENT_GFX_TRUCK": nz-=1
		if map_data.get("hoenn_art",{}).get("funfair","")=="wheel":
			var rider:String=n.get("unova_side",n.get("role",""))
			s.set_meta("fair_rider",rider)
			sh.set_meta("fair_rider",rider)
		if n.get("lake_ripple",false):
			sh.texture=null
			sh.visible=true
			sh.add_child(preload("res://core/lake_ring.gd").new())
		sh.z_index = nz - 1
		sh.position = Vector2(int(at[0]) * TILE + TILE / 2, int(at[1]) * TILE + TILE - 2)
		add_child(sh)
		if overpass.get("stacked_actors",false):sh.set_meta("on_deck",sh.visible)
		_npc_nodes.append(sh)
		# 同上：脚底对齐格子下沿
		var foot := Vector2(int(at[0]) * TILE + TILE / 2, (int(at[1]) + 1) * TILE)
		if not overpass.is_empty():
			foot.y -= _deck_lift(Vector2i(int(at[0]),int(at[1])))
			sh.position.y = foot.y - 2
		s.position = foot
		if tex: s.position.y -= tex.get_height()*s.scale.y*0.5
		if map_data.get("source_id","")=="MAP_INSIDE_OF_TRUCK" and n.get("source_gfx","")=="OBJ_EVENT_GFX_MOVING_BOX":
			s.position+=preload("res://core/hoenn_truck.gd").REST[int(n.local_id)-1]
			sh.visible=false
		if n.has("display_lift"):
			s.position.y-=float(n.display_lift)
			sh.visible=false
		if n.has("starter_balls"):
			var offsets := [Vector2(-6,-23),Vector2(6,-23),Vector2(0,-18)]
			for i in int(n.starter_balls):
				var ball := Sprite2D.new()
				ball.texture=EmeraldField.prop_texture("pickup")
				ball.position=offsets[i]
				s.add_child(ball)
		if n.get("native_fixture",false):
			s.visible=false
			sh.visible=false
		s.z_index = nz
		add_child(s)
		_npc_nodes.append(s)
		if n.has("orchard"):_orchards[n.orchard]=s
	_open_span()
	refresh_orchards()

## NPC and player move on the same clock so the following player stays one step behind.
func play_actor_paths(role: String, npc_path: String, player_path: String) -> void:
	var index := npcs.find_custom(func(n): return n.get("role","") == role)
	if index < 0: return
	var row: Dictionary = npcs[index]
	var sprite: Sprite2D = _npc_nodes[index*2+1]
	var shadow: Sprite2D = _npc_nodes[index*2]
	var npc_position := Vector2i(int(row.at[0]),int(row.at[1]))
	var atlas_identity:=str(sprite.get_meta("atlas_identity",""))
	var johto_identity := str(sprite.get_meta("johto_identity",""))
	var unova_identity := str(sprite.get_meta("unova_identity",""))
	var sinnoh_identity := str(sprite.get_meta("sinnoh_identity",""))
	var emerald: bool = map_data.has("emerald_original") and row.has("source_gfx")
	if johto_identity.is_empty() and sinnoh_identity.is_empty() and unova_identity.is_empty() and atlas_identity.is_empty() and not emerald:
		sprite.texture = preload("res://assets/npc/fr_oak_walk.png")
		sprite.hframes = 9
	var actor_face := "down"
	var directions := {"L":Vector2i.LEFT,"R":Vector2i.RIGHT,"U":Vector2i.UP,"D":Vector2i.DOWN}
	var faces := {"L":"left","R":"right","U":"up","D":"down"}
	for i in maxi(npc_path.length(),player_path.length()):
		var tween := create_tween().set_parallel()
		if i<npc_path.length():
			var delta: Vector2i = directions[npc_path[i]]
			if track_layer:track_layer.mark(npc_position,delta)
			npc_position+=delta
			actor_face = faces[npc_path[i]]
			if not atlas_identity.is_empty():REGIONAL_CASTS[map_data.region].draw(sprite,atlas_identity,actor_face,1+i%2)
			elif not unova_identity.is_empty(): preload("res://core/unova_cast.gd").draw(sprite,unova_identity,actor_face,1+i%2)
			elif not sinnoh_identity.is_empty(): SinnohCast.draw(sprite,sinnoh_identity,actor_face,1+i%2)
			elif emerald: preload("res://core/hoenn_field.gd").draw(sprite,row,actor_face,1+i%2)
			elif johto_identity.is_empty():
				sprite.flip_h = actor_face == "right"
				sprite.frame = (WALK_A if i%2 == 0 else WALK_B)[actor_face]
			else: JohtoCast.draw(sprite,johto_identity,actor_face,1+i%2)
			row.at=[npc_position.x,npc_position.y]
			sprite.z_index=Z_ACTOR+npc_position.y*2
			shadow.z_index=sprite.z_index-1
			tween.tween_property(sprite,"position",sprite.position+Vector2(delta)*TILE,0.11)
			tween.tween_property(shadow,"position",shadow.position+Vector2(delta)*TILE,0.11)
		if i<player_path.length():
			facing=faces[player_path[i]]
			frame_col=1+i%2
			player_pos+=Vector2i(directions[player_path[i]])
			tween.tween_method(_render_story_step,render_pos,Vector2(player_pos),0.11)
		await tween.finished
		if not atlas_identity.is_empty():REGIONAL_CASTS[map_data.region].draw(sprite,atlas_identity,actor_face)
		elif not unova_identity.is_empty(): preload("res://core/unova_cast.gd").draw(sprite,unova_identity,actor_face)
		elif not sinnoh_identity.is_empty(): SinnohCast.draw(sprite,sinnoh_identity,actor_face)
		elif emerald: preload("res://core/hoenn_field.gd").draw(sprite,row,actor_face)
		elif johto_identity.is_empty(): sprite.frame = FACE_FRAME[actor_face]
		else: JohtoCast.draw(sprite,johto_identity,actor_face)
	frame_col=0
	_sync_player()

func _render_story_step(position_tiles: Vector2) -> void:
	render_pos=position_tiles
	_sync_player()

func _build_legacy_ground() -> void:
	if is_emerald():
		# 拼过的大地图按块贴，单张纹理不超过手机上限
		if not emerald_chunks.is_empty():
			for c in emerald_chunks:
				var sp := Sprite2D.new()
				sp.texture = load("res://content/emerald_maps/%s" % String(c.get("png", "")))
				sp.centered = false
				var at: Array = c.get("at", [0, 0])
				sp.position = Vector2(int(at[0]) * TILE, int(at[1]) * TILE)
				sp.z_index = 0
				add_child(sp)
				_tile_nodes.append(sp)
		else:
			var big := Sprite2D.new()
			big.texture = load(emerald_png_path)
			big.scale = Vector2(tile_size * TILE) / big.texture.get_size()
			big.centered = false
			big.position = Vector2.ZERO
			big.z_index = 0
			add_child(big)
			_tile_nodes.append(big)
	# 人物之上的那层（屋顶、墙头、树冠、招牌）。原版是 BG1，
	# 精灵夹在 BG1 与 BG2 之间，所以这层必须盖在角色上面。
	_add_overlay()

	for y in tiles.size():
		var row: Array = tiles[y]
		for x in row.size():
			var t: int = int(row[x])
			var s := Sprite2D.new()
			s.texture = _texture_for(Vector2i(x, y), t)
			s.centered = false
			s.position = Vector2(x * TILE, y * TILE)
			add_child(s)
			_tile_nodes.append(s)


func _object_texture(o: Dictionary) -> Texture2D:
	var kind := String(o.get("kind", ""))
	var name := kind
	if kind=="league_relief":
		var mark:=int(o.mark)
		if not taken.get("s_badge_%d"%mark,false):return null
		return load("res://assets/street_layers/architecture/summit_gem%d.png"%mark)
	if kind=="hotel_work":
		return load("res://assets/npc/kalos_mega_glint.png")
	match kind:
		"item":
			name = "ball"
		"berry_tree":
			name = "tree"
		"soil":
			name = "soil"
		"sign":
			name = "sign"
		"cut":
			name = "cut_tree"
		"rock":
			name = "rock"
		"boulder":
			name = "boulder"
	var path := "res://assets/props/%s.png" % name
	if ResourceLoader.exists(path):
		return load(path)
	return null


# Coordinates are the object's footprint. Taller shrubs extend upward from that cell.
const FIELD_INTERACTIVE := {
	"item": "pickup", "cut": "cut_tree", "rock": "rock", "boulder": "boulder",
	"berry_tree": "berry_tree", "soil": "soil"
}

const FIELD_STONE_ART := "res://assets/street_layers/architecture/stone_"

## Render from the same footprint used by collision. The old scene had
## a permanent hole even after a successful push, and no movable rock.
func _draw_pits() -> void:
	for group in map_data.physics.get("strength_pits",[]):
		if group.is_empty():continue
		var anchor:=Vector2i(int(group[0][0]),int(group[0][1]))
		var patch:=Sprite2D.new()
		var closed:=hole_filled(anchor)
		patch.texture=load(FIELD_STONE_ART+("set.png" if closed else "socket.png"))
		patch.centered=false
		patch.position=anchor*TILE
		if group.size()==1:patch.scale=Vector2(.5,.5)
		patch.z_index=2
		patch.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
		patch.set_meta("pit",anchor)
		add_child(patch)
		_obj_nodes.append(patch)

func _draw_objects() -> void:
	for n in _obj_nodes:
		n.queue_free()
	_obj_nodes.clear()
	if map_data.get("unova_native",false) or map_data.has("kalos_sockets"):_draw_pits()
	var has_emerald := map_data.has("hgss") or not EmeraldField.plan_for(map_data).is_empty()
	for o in objects:
		# A one-shot find can share a cell with an ordinary bed, shelf
		# or sign. Once collected it no longer eats that fixture's A press.
		if o.has("hidden_item") and map_data.has("platinum_native") and taken.get("s_pick_"+str(o.hidden_item),false):continue
		if o.get("kind","")=="hotel_work" and not preload("res://core/kalos_hotel.gd").visible(map_data,o,taken):continue
		var flag := String(o.get("flag", ""))
		var key := _object_key(o)
		if taken.get(key, false) or (flag != "" and taken.get(flag, false)) or o.get("baked",false):
			continue
		var kind := String(o.get("kind", ""))
		# The field plan already contains signs, wall maps and bedroom furniture.
		if o.get("native_fixture",false) or kind == "sign" or (kind == "wall_map" and map_data.get("id") == "pallet_town_players_house_2f"):
			continue
		var at: Array = o.get("at", [0, 0])
		var base := Vector2(int(at[0]) * TILE, int(at[1]) * TILE)
		var art_kind := str(FIELD_INTERACTIVE.get(kind, "")) if has_emerald else ""
		var strength:bool=kind=="boulder" and (map_data.get("unova_native",false) or map_data.has("kalos_sockets"))
		var texture:Texture2D
		if strength:texture=load(FIELD_STONE_ART+"round.png")
		else:texture=EmeraldField.prop_texture(art_kind) if not art_kind.is_empty() else _object_texture(o)
		if texture == null:
			continue
		var sprite := Sprite2D.new()
		sprite.texture = texture
		sprite.centered = false
		sprite.position = base
		if strength:sprite.set_meta("movable_rock",Vector2i(int(at[0]),int(at[1])))
		if not art_kind.is_empty():
			var size := texture.get_size()
			sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			sprite.position += Vector2((TILE-size.x)/2, TILE-size.y)
		elif texture.get_height() > TILE:
			sprite.region_enabled = true
			sprite.region_rect = Rect2(0,texture.get_height()-TILE,texture.get_width(),TILE)
		sprite.z_index = field_actor_layer(int(at[1])) - 1
		add_child(sprite)
		_obj_nodes.append(sprite)


func _object_key(o: Dictionary) -> String:
	var at: Array = o.get("legacy_at", o.get("at", [0, 0]))
	return "%s:%d,%d" % [String(o.get("legacy_map",map_data.get("id",""))), int(at[0]), int(at[1])]


## 这一格上有没有能按 A 的东西
func object_at(p: Vector2i) -> Dictionary:
	if map_data.get("region","")=="kanto":
		var switch := preload("res://core/kanto_campaign.gd").control(map_data.id,p)
		if not switch.is_empty(): return switch
	if p in mansion_switches:
		return {"kind":"mansion_switch","at":[p.x,p.y]}
	for o in objects:
		# A one-shot find can share a cell with an ordinary bed, shelf
		# or sign. Once collected it no longer eats that fixture's A press.
		if o.has("hidden_item") and map_data.has("platinum_native") and taken.get("s_pick_"+str(o.hidden_item),false):continue
		if o.get("kind","")=="hotel_work" and not preload("res://core/kalos_hotel.gd").visible(map_data,o,taken):continue
		var at: Array = o.get("at", [0, 0])
		if Vector2i(int(at[0]), int(at[1])) == p:
			var key := _object_key(o)
			var flag := String(o.get("flag", ""))
			if taken.get(key, false) or (flag != "" and taken.get(flag, false)):
				continue
			var copy: Dictionary = o.duplicate(true)
			copy["_key"] = key
			return copy
	return {}


## 拿真实对象（不是副本），推石头这种要改它
func object_ref(p: Vector2i) -> Dictionary:
	for o in objects:
		var at: Array = o.get("at", [0, 0])
		if Vector2i(int(at[0]), int(at[1])) == p:
			# A second stone may need the first one's origin after the
			# socket has been filled. Do not target an invisible old row.
			# In Oreburgh Gate this is also a previously smashed rock.
			if map_data.get("unova_native",false) or map_data.has("platinum_native"):
				var flag:=str(o.get("flag",""))
				if taken.get(_object_key(o),false) or (not flag.is_empty() and taken.get(flag,false)):continue
			return o
	return {}


## 怪力：把石头往 dir 方向推一格。推不动就返回 false，调用方负责说话
func push_object(o: Dictionary, dir: Vector2i) -> bool:
	if o.is_empty() or o.has("ice_rest") or taken.has("placed:"+str(o.get("rock_id",""))):
		return false
	var at: Array = o.get("at", [0, 0])
	var from := Vector2i(int(at[0]), int(at[1]))
	var to := from + dir
	if to.x < 0 or to.y < 0 or to.x >= tile_size.x or to.y >= tile_size.y:
		return false
	if o.has("ice_rock"):
		var pit:=warp_at(to)
		if pit.has("ice_pit"):
			var filled:="ice:pit:%d"%int(pit.ice_pit)
			if taken.get(filled,false): return false
			taken[filled]=true
			taken["ice:rock:"+str(o.ice_rock)]=true
			o["dropped"]=true
			objects.erase(o)
			_draw_objects()
			return true
	if map_data.get("id","")=="victoryroad_3f" and to==Vector2i(34,18):
		taken["victory_rock_dropped"]=true
		o["dropped"]=true
		objects.erase(o)
		_draw_objects()
		return true
	# 推坑里就填坑：石头卡进洞里，那格从此能走
	if is_hole(to) and not hole_filled(to):
		fill_hole(to)
		o["filled_hole"] = true
		taken[_object_key(o)] = true
		_draw_objects()
		return true
	if (map_data.get("unova_native",false) or map_data.has("platinum_native")) and not warp_at(to).is_empty():return false
	# 推水里就沉底：石头没了，水面还是水面（原版就是这么处理的）
	if is_water(to):
		# Do not let an unrepeatable puzzle stone sink into the marsh.
		if map_data.get("unova_native",false) and map_data.physics.has("strength_pits"):return false
		o["sunk"] = true
		taken[_object_key(o)] = true
		_draw_objects()
		return true
	# 目标格必须站得下：不是墙、不是水、没人、没有别的物件
	if not can_enter(to, dir, true):
		return false
	if not object_ref(to).is_empty():
		return false
	if map_data.has("platinum_native") and o.get("platinum_obstacle",false) and stone_start.x<0:
		stone_start=player_pos
	o["at"] = [to.x, to.y]
	# 原来那格已经不是障碍了，重画一遍物件层
	_draw_objects()
	return true


func mark_taken(o: Dictionary) -> void:
	var key := String(o.get("_key", ""))
	if key == "":
		key = _object_key(o)
	if key != "":
		taken[key] = true
	var flag := String(o.get("flag", ""))
	if flag != "":
		taken[flag] = true
	_rebuild()


## 天气 / 昼夜染色：不加的话夜里跟白天一样亮
func apply_light() -> void:
	if _night_tint == null:
		_night_tint = CanvasModulate.new()
		add_child(_night_tint)
	var base := Color(1, 1, 1)
	# FireRed maps use the palette assigned to their tileset throughout the day.
	var plan:=EmeraldField.plan_for(map_data)
	var under_roof:bool=plan.get("indoor_light",false)
	var lit_room: bool = under_roof or map_data.get("hgss",{}).get("art",{}).get("indoors",false)
	if night > 0.01 and not lit_room and plan.get("source","") != "pokefirered":
		var t: float = clampf(night, 0.0, 1.0)
		base = Color(1.0 - 0.30 * t, 1.0 - 0.28 * t, 1.0 - 0.12 * t)
	match "" if under_roof else weather:
		"harsh_sun": base=base.lerp(Color(1,0.83,0.59),0.48)
		"rain", "thunderstorm":
			base = base.darkened(0.18).lerp(Color(0.78, 0.86, 1.0), 0.25)
		"snow":
			base = base.lerp(Color(0.92, 0.96, 1.0), 0.35)
		"sandstorm":
			base = base.lerp(Color(1.0, 0.86, 0.62), 0.45)
		"fog":
			base = base.lerp(Color(0.85, 0.88, 0.9), 0.5)
		"volcanic_ash":
			base = base.lerp(Color(0.7, 0.66, 0.62), 0.4)
		"shade":
			base = base.darkened(0.12)
	_night_tint.color = base
	_sync_weather_fx(under_roof)
	_sync_dark()


func _sync_dark() -> void:
	if not is_inside_tree():
		return
	if _dark_rect == null:
		_dark_rect = ColorRect.new()
		_dark_rect.color = Color(0, 0, 0, 0.94)
		_dark_rect.z_index = Z_DARK
		_dark_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(_dark_rect)
	var vp := get_viewport_rect().size
	_dark_rect.size = vp * 4.0
	_dark_rect.position = Vector2(-vp.x * 1.5, -vp.y * 1.5)
	_dark_rect.visible = dark


func _sync_weather_fx(under_roof:=false) -> void:
	if not is_inside_tree():
		return
	var want := not under_roof and weather in ["rain", "thunderstorm", "snow", "sandstorm", "volcanic_ash"]
	if _weather_fx == null:
		_weather_fx = CPUParticles2D.new()
		_weather_fx.emitting = false
		_weather_fx.amount = 90
		_weather_fx.lifetime = 1.4
		_weather_fx.z_index = Z_FX
		_weather_fx.local_coords = false
		add_child(_weather_fx)
	if not want:
		_weather_fx.emitting = false
		return
	var vp := get_viewport_rect().size
	_weather_fx.position = cam.position if cam else Vector2.ZERO
	_weather_fx.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	_weather_fx.emission_rect_extents = Vector2(vp.x * 0.7, 4)
	_weather_fx.direction = Vector2(0.2, 1)
	_weather_fx.spread = 6.0
	_weather_fx.gravity = Vector2(30, 420)
	match weather:
		"snow":
			_weather_fx.color = Color(1, 1, 1, 0.85)
			_weather_fx.gravity = Vector2(20, 90)
			_weather_fx.initial_velocity_min = 20
			_weather_fx.initial_velocity_max = 50
			_weather_fx.scale_amount_min = 1.5
			_weather_fx.scale_amount_max = 2.5
		"sandstorm":
			_weather_fx.color = Color(0.92, 0.82, 0.6, 0.8)
			_weather_fx.gravity = Vector2(420, 120)
			_weather_fx.direction = Vector2(1, 0.3)
		"volcanic_ash":
			_weather_fx.color = Color(0.75, 0.7, 0.68, 0.8)
			_weather_fx.gravity = Vector2(10, 60)
		_:
			_weather_fx.color = Color(0.75, 0.85, 1.0, 0.7)
			_weather_fx.gravity = Vector2(40, 600)
			_weather_fx.initial_velocity_min = 260
			_weather_fx.initial_velocity_max = 360
			_weather_fx.scale_amount_min = 0.6
			_weather_fx.scale_amount_max = 1.0
	_weather_fx.emitting = true


func _add_overlay() -> void:
	if OS.get_environment("FG_OFF") == "1":
		return
	if not emerald_chunks.is_empty():
		for c in emerald_chunks:
			var fg := "res://content/emerald_maps/%s" % String(c.get("png", "")).replace(".png", "_fg.png")
			if not ResourceLoader.exists(fg):
				continue
			var at: Array = c.get("at", [0, 0])
			_add_fg_rows(load(fg), Vector2(int(at[0]) * TILE, int(at[1]) * TILE), int(at[1]))
		return
	var path := emerald_png_path.replace(".png", "_fg.png")
	if ResourceLoader.exists(path):
		var tex: Texture2D = load(path)
		_add_fg_rows(tex, Vector2.ZERO, 0, roundi(tex.get_height() / float(tile_size.y)))


## 前景层按「行」切开放，每行跟着它所在的 y 排序。
## 整张前景压在一个大 z 上会带来两个老问题：站在树后看不见人（对），
## 但站在树前也被树盖住（错）；大图上人物 z 涨过前景后，又变成人踩在树上。
func _add_fg_rows(tex: Texture2D, origin: Vector2, base_row: int, row_h := TILE) -> void:
	if tex == null:
		return
	var img: Image = tex.get_image()
	if img == null:
		return
	var w := img.get_width()
	var h := img.get_height()
	if w <= 0 or h <= 0:
		return
	var rows := int(ceil(float(h) / float(row_h)))
	for r in rows:
		var top := r * row_h
		var height := mini(row_h, h - top)
		# 只保留这一行真正有内容的像素，空行不建节点
		var empty := true
		for yy in range(top, top + height, 2):
			for xx in range(0, w, 4):
				if img.get_pixel(xx, yy).a > 0.02:
					empty = false
					break
			if not empty:
				break
		if empty:
			continue
		var at := AtlasTexture.new()
		at.atlas = tex
		at.region = Rect2(0, top, w, height)
		var sp := Sprite2D.new()
		sp.texture = at
		sp.centered = false
		sp.scale = Vector2.ONE * float(TILE) / row_h
		sp.position = origin + Vector2(0, r * TILE)
		# 与人物同一套排序，行号大（更靠南）才盖住人
		sp.z_index = Z_ACTOR + (base_row + r) * 2 + 1
		if OS.get_environment("FG_TINT") == "1":
			sp.modulate = Color(1, 0, 1, 0.6)
		add_child(sp)
		_tile_nodes.append(sp)


## 贴花层：在网格之上撒不规则的树冠、灌木、草簇，专门用来打散方格的机械感。
## 位置带亚像素抖动，尺寸也随机，跟瓦片不对齐，所以看不出格子。
func _decorate() -> void:
	for n in _decor_nodes:
		n.queue_free()
	_decor_nodes.clear()
	if _decal_trees.is_empty():
		return
	# 人物之上的那层（屋顶、墙头、树冠、招牌）。原版是 BG1，
	# 精灵夹在 BG1 与 BG2 之间，所以这层必须盖在角色上面。
	_add_overlay()

	for y in tiles.size():
		var row: Array = tiles[y]
		for x in row.size():
			var t: int = int(row[x])
			var h: int = absi((x * 374761393) ^ (y * 668265263))
			var jx := float(h % 11) - 5.0
			var jy := float((h / 11) % 9) - 4.0
			if t == 1 and _decal_trees.size() > 0:
				# 树块上撒树冠，越靠里越密，边缘稀一点，形成自然的疏密
				var edge := _is_tree(x - 1, y) and _is_tree(x + 1, y) and _is_tree(x, y - 1) and _is_tree(x, y + 1)
				var chance := 0.92 if edge else 0.34
				if float(h % 100) / 100.0 < chance:
					var sp := Sprite2D.new()
					sp.texture = _decal_trees[h % _decal_trees.size()]
					sp.centered = true
					sp.position = Vector2(x * TILE + TILE / 2 + jx, y * TILE + TILE / 2 + jy - 4)
					# 大小与明暗都抖一下，才有前后层次
					var sc := 0.74 + float((h / 17) % 46) / 100.0
					sp.scale = Vector2(sc, sc)
					var lum := 0.82 + float((h / 29) % 30) / 100.0
					sp.modulate = Color(lum, lum, lum * 0.98)
					# 树冠跟人物用同一套 y 排序：站在树的南边才被树挡住，
					# 站在北边就走在前头。写死一个大数字会让大图上的人又跑到树上。
					# 树冠要盖住站在它北边的人
					sp.z_index = Z_ACTOR + y * 2 + 1
					add_child(sp)
					_decor_nodes.append(sp)
			elif (t == 0 or t == 11 or t == 4) and _decal_grass.size() > 0:
				# 挨着树的草地铺一层投影，把林缘从草地里"压"出来
				if _decal_shade != null and _is_tree(x, y - 1):
					var sh := Sprite2D.new()
					sh.texture = _decal_shade
					sh.centered = false
					sh.position = Vector2(x * TILE, y * TILE)
					sh.z_index = 3
					sh.modulate = Color(1, 1, 1, 0.9)
					add_child(sh)
					_decor_nodes.append(sh)
				if float((h / 7) % 100) / 100.0 < (0.34 if t == 11 else 0.16):
					var sp2 := Sprite2D.new()
					sp2.texture = _decal_grass[h % _decal_grass.size()]
					sp2.centered = true
					sp2.position = Vector2(x * TILE + TILE / 2 + jx * 0.5, y * TILE + TILE / 2 + jy * 0.5)
					sp2.z_index = 4
					add_child(sp2)
					_decor_nodes.append(sp2)
				elif float((h / 13) % 100) / 100.0 < 0.05 and _decal_bushes.size() > 0:
					var sp3 := Sprite2D.new()
					sp3.texture = _decal_bushes[h % _decal_bushes.size()]
					sp3.centered = true
					sp3.position = Vector2(x * TILE + TILE / 2 + jx, y * TILE + TILE / 2 + jy)
					sp3.z_index = 5
					add_child(sp3)
					_decor_nodes.append(sp3)

func _is_tree(x: int, y: int) -> bool:
	if y < 0 or y >= tiles.size():
		return true
	var row: Array = tiles[y]
	if x < 0 or x >= row.size():
		return true
	return int(row[x]) == 1

func _dock_lift() -> void:
	if is_instance_valid(lift_pad):
		lift_pad.position=Vector2(player_pos)*TILE
	lift_pad=null

## 走一格的时间由这里推进。放在输入轮询之前调用，
## 走完的当帧就能接上下一步，不会每格都顿一帧。
func tick_walk(delta: float) -> void:
	if not walking:
		return
	var dur := _step_duration
	walk_timer += delta
	if is_instance_valid(lift_pad):
		# The shuttle and passenger share the same pixel-rounded position.
		# Don't run the arrival switch twice or carry sprint input over a pit.
		if walk_timer>=dur:
			finish_walk()
		else:
			var t:=smoothstep(0.,dur,walk_timer)
			render_pos=(anim_from.lerp(Vector2(player_pos),t)*TILE).round()/TILE
			lift_pad.position=render_pos*TILE
			_sync_player()
		return
	if walk_timer >= dur:
		var unused:=walk_timer-dur
		if track_layer:
			track_layer.finish_step(Vector2i(anim_from),player_pos-Vector2i(anim_from),
				jumping or riding_current or _surf_before_step or boundary_stride!=Vector2.ZERO)
		boundary_stride=Vector2.ZERO
		walk_carry = 0.0 if jumping or scree_slide or riding_current else minf(walk_timer - dur, dur * 0.5)
		walking = false
		if is_instance_valid(_ride_stone):_ride_stone.visible=false
		jumping = false
		scree_slide = false
		riding_current = false
		jump_lift = 0.0
		walk_timer = 0.0
		frame_col = 0
		render_pos = Vector2(player_pos)
		_sync_player()
		if map_data.has("reversal_branch") and pending_warp.is_empty():
			preload("res://core/unova_reversal.gd").follow(self,Vector2i(anim_from))
		if map_data.has("platinum_gym") and pending_warp.is_empty():
			preload("res://core/platinum_gym.gd").landed(self)
			if is_instance_valid(lift_pad):
				tick_walk(unused)
				return
		if map_data.has("mechanisms") and pending_warp.is_empty():HoennMechanisms.landed(self)
		if not pending_warp.is_empty():
			var to: Dictionary = pending_warp
			pending_warp = {}
			_transferring=true
			warp_ready.emit(to)
			_transferring=false
		return
	var t: float = walk_timer / dur
	# 位移量化成整格内的整数像素步进：一格 16 像素，一格 16 帧，
	# 正好 1 像素/帧。不量化的话浮点位置会在两帧之间来回凑整，
	# 出现"这一帧不动、下一帧跳两下"的抖动，看着就是打滑。
	var span: Vector2 = Vector2(player_pos) - anim_from + boundary_stride
	var pix: int = int(floor(t * 16.0 + 0.0001))
	if pix > 16:
		pix = 16
	if riding_current:
		# The water carries the rider horizontally. Ease into the eddy
		# and slow on the far side, without a land hop or a running step.
		render_pos=anim_from+(span*(16.0*t*(1.0+0.3*(1.0-t)))).round()/16.0
	elif scree_slide:
		# 斜坡越来越陡，沿山面逐像素加速，脚不离地。
		t = t * (0.48 + 0.52 * t)
		render_pos = anim_from + (span * (16.0 * t)).round() / 16.0
	else:
		render_pos = anim_from + span * (float(pix) / 16.0)
	# 跳跃：整格位移之外再抬一段弧线，落地时归零
	jump_lift = sin(PI * t) * 6.0 if jumping else 0.0
	# 原版一步之内是四拍：抬这只腿 → 并腿 → 抬那只腿 → 并腿（3,0,4,0）。
	# 之前整格只有一个中间帧，脚不动人却平移，看着就是贴纸在滑。
	if jumping or scree_slide or riding_current or on_lift():
		frame_col = 0
	elif t < 0.25:
		frame_col = 1
	elif t < 0.5:
		frame_col = 0
	elif t < 0.75:
		frame_col = 2
	else:
		frame_col = 0
	_sync_player()

func refuse_passage() -> void:
	# Only a live walk can be undone. Menu travel, old saved positions
	# and scripted departures have no threshold step to restore.
	if not _transferring:return
	var back:=Vector2i(anim_from)
	if back.distance_squared_to(player_pos)>1:return
	surfing=_surf_before_step
	warp_to(back)

## 传送落点与渲染位置同步，避免旧图坐标闪过一帧。
func warp_to(pos: Vector2i) -> void:
	preload("res://core/island_lap.gd").cancel(self)
	seat.offset=Vector2i.ZERO
	_dock_lift()
	if is_instance_valid(_ride_stone):_ride_stone.visible=false
	if elevation_at(pos) not in [0, 15]:
		last_elevation = elevation_at(pos)
	elif elevation_at(pos)==15 and not overpass.is_empty() and last_elevation!=int(overpass.lower):
		# Old saves in this crossing had no layer. Start safely on the deck.
		last_elevation = int(overpass.upper)
	player_pos = pos
	render_pos = Vector2(pos)
	anim_from = Vector2(pos)
	boundary_stride=Vector2.ZERO
	jumping = false
	scree_slide = false
	riding_current = false
	jump_lift = 0.0
	last_dir = Vector2i.ZERO
	spin_vector=Vector2i.ZERO
	spin_phase=-1
	last_event = ""
	walking = false
	walk_timer = 0.0
	walk_carry = 0.0
	frame_col = 0
	pending_warp = {}
	_sync_player()
	if map_data.has("reversal_branch"):preload("res://core/unova_reversal.gd").follow(self,pos)

func arrive(target: Dictionary) -> void:
	# Reopen the gym from street level. Saving upstairs or returning
	# from a side trip to that floor must leave the lift puzzle intact.
	if map_data.get("platinum_gym",{}).get("kind","")=="lift" and not target.has("return_revision"):
		var gate:=Vector2i(int(target.at[0]),int(target.at[1]))
		if gate==Vector2i(16,27):
			preload("res://core/platinum_gym.gd").state(self).clear()
			refresh_story_actors(taken)
	if map_data.has("platinum_cycling"):
		taken.platinum_cycling_deck=target.get("cycling_deck",false)
		emerald_collision=map_data.platinum_cycling["deck" if taken.platinum_cycling_deck else "ground"]
		objects=[] if taken.platinum_cycling_deck else map_data.get("objects",[]).duplicate(true)
		# load_map reads the last visited level. The gate's destination
		# selects this crossing, including pickups, the deck and the bike.
		bike=taken.platinum_cycling_deck
		for node in _tile_nodes:
			if node is EmeraldField and node.cycleway:
				node.cycleway.visible=taken.platinum_cycling_deck
		_draw_objects()
		refresh_story_actors(taken)
	if map_data.has("platinum_native"):preload("res://core/platinum_maze.gd").arrive(self,target)
	var pos := Vector2i(int(target.at[0]), int(target.at[1]))
	if target.has("return_revision"):
		if int(target.return_revision)<int(map_data.get("street_plan",0)):
			pos=street_landing(pos,target.get("surf_arrival",false))
		elif int(target.return_revision)>=1:
			pos=preload("res://core/field_returns.gd").landing(self,pos,target.get("surf_arrival",false))
	if map_data.has("emerald_original") and not target.get("hoenn_native",false) and map_data.has("legacy_size"):
		pos=preload("res://core/hoenn_field.gd").saved_position(self,pos)
	if map_data.has("kalos_native") and (target.get("regional_travel",false) or not target.get("kalos_native",false)):
		pos=Vector2i(int(map_data.spawn[0]),int(map_data.spawn[1]))
	if map_data.has("unova_native") and target.get("regional_travel",false):
		pos=Vector2i(int(map_data.spawn[0]),int(map_data.spawn[1]))
	if map_data.has("platinum_native") and (target.get("regional_travel",false) or not target.get("platinum_native",false)):
		pos=Vector2i(int(map_data.spawn[0]),int(map_data.spawn[1]))
	if target.get("regional_travel",false) and map_data.has("atlas_landing"):
		# Only the return trip uses the road guide. Normal doors, home
		# spawns and the first-visit bedroom retain their separate entries.
		pos=Vector2i(int(map_data.atlas_landing[0]),int(map_data.atlas_landing[1]))
	if map_data.has("hgss") and not target.get("hgss",false):
		pos=preload("res://core/hgss_field.gd").position(map_data,pos)
	facing = str(target.get("facing", facing))
	if not target.has("facing") and not target.has("return_revision"):
		for turn in map_data.get("street_arrivals",[]):
			if pos==Vector2i(int(turn[0]),int(turn[1])):
				facing=str(turn[2])
				break
	if target.get("surf_arrival",false) and is_water(pos): surfing=true
	if not is_water(pos):
		surfing = false
		diving = false
	if map_data.has("emerald_original"):
		diving=preload("res://core/hoenn_items.gd").underwater(map_data)
		surfing=not diving and is_water(pos)
	if map_data.has("unova_native"):
		diving=map_data.has("unova_shaft") and is_water(pos)
		if diving:surfing=true
	if map_data.has("unova_drifts"):pos=preload("res://core/unova_seasons.gd").thaw(map_data,pos)
	var animate_exit:=target.has("arrival_from")
	if animate_exit and map_data.has("platinum_native"):
		# Some doorsteps are shared with a story actor. The precomputed
		# second cell is safe for every phase, but an empty step needs
		# just one stride. Never interpolate through a person or a prop.
		var sill:=Vector2i(int(target.arrival_from[0]),int(target.arrival_from[1]))
		if pos==sill+2*Vector2i.DOWN:
			var front:=sill+Vector2i.DOWN
			if _npc_at(front).is_empty() and warp_at(front).is_empty() and can_enter(front,Vector2i.DOWN,true):
				pos=front
			else:
				animate_exit=false
	warp_to(pos)
	if animate_exit:
		anim_from = Vector2(target.arrival_from[0], target.arrival_from[1])
		render_pos = anim_from
		_step_duration = walk_dur * maxf(1.0, anim_from.distance_to(Vector2(pos)))
		walking = true
		_sync_player()

func _process(_delta: float) -> void:
	if _next_crop>0:
		_crop_clock+=_delta
		if _crop_clock>=1.0:
			_crop_clock=0.0
			if int(Time.get_unix_time_from_system())>=_next_crop:refresh_orchards()
	if map_data.get("source_id","")=="MAP_SOOTOPOLIS_CITY" and taken.get("h_kyogre",false) and not taken.get("h_peace",false):
		var phase := int(Time.get_ticks_msec()/3400.0)%2
		if phase!=_hoenn_storm_phase:
			_hoenn_storm_phase=phase
			weather="thunderstorm" if phase==0 else "harsh_sun"
			apply_light()
	elif _hoenn_storm_phase!=-1:
		_hoenn_storm_phase=-1
		weather=str(map_data.get("weather",""))
		apply_light()
	# 这个 HUD 只在调试时用，正常游戏里是空的；避免每帧拼字符串
	if hud and hud.visible:
		hud.text = "%s  (%d,%d)" % [String(map_data.get("name", "")), player_pos.x, player_pos.y]

func on_lift()->bool:
	return map_data.has("platinum_lift") and preload("res://core/platinum_lift.gd").on_track(map_data.platinum_lift,player_pos)


## Resolve the arrow at each arrival. Plain floor continues the previous
## direction until a wall, an actor or a still-uncollected item stops us.
func spin_on(pos:Vector2i,previous:=Vector2i.ZERO)->Vector2i:
	var key:=str(pos.y*tile_size.x+pos.x)
	var d:Vector2i=WARP_DIR.get(map_data.spin_tiles.get(key,""),previous)
	if d==Vector2i.ZERO or not can_enter(pos+d,d) or not warp_at(pos+d).is_empty():return Vector2i.ZERO
	return d
