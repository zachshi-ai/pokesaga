extends RefCounted
## One escort through both galleries. Never put a collision actor on
## the only way back. The previous tile is a visual trail, like in the
## forest, and is not serialized as a new NPC or a destination.
const Cast=preload("res://core/unova_cast.gd")
const Partner=preload("res://core/sinnoh_companion.gd")
const NAME:="ReversalHiker"
const DIR={Vector2i.UP:"up",Vector2i.DOWN:"down",Vector2i.LEFT:"left",Vector2i.RIGHT:"right"}

static func hiking(m:Dictionary,flags:Dictionary)->bool:
	return m.has("reversal_branch") and flags.get("u2_reverse",false) and not (
		flags.get("u2_visited_unova_undella",false) or flags.get("u2_undella",false) or flags.get("u2_champion",false))

static func gate(target:Dictionary,flags:Dictionary,current:Dictionary)->String:
	# Always allow a save from either gallery to backtrack. The alternate
	# entrance is a return path once the traveller has actually met Bianca.
	if flags.get("u2_reverse",false) or flags.get("u2_undella",false) or flags.get("u2_champion",false):return ""
	var mid=target.get("map","")
	if current.get("id","")=="unova_reverse" and mid in ["unova_b2_zone_537","unova_b2_zone_541"]:
		return "红色路标下的岩洞还在冒热气。先从北坡的蓝灯洞进去，白露在地底湖的西入口等你。"
	if current.has("reversal_branch") and mid in ["unova_undella","unova_b2_zone_536","unova_b2_zone_542"]:
		return "先和白露会合。沿上方的横道往西走，抵达蓝灯洞西口即可。"
	return ""

static func clear(w)->void:
	var hiker=w.get_node_or_null(NAME)
	if is_instance_valid(hiker):
		w.remove_child(hiker)
		hiker.queue_free()

static func follow(w,previous:Vector2i)->void:
	if not hiking(w.map_data,w.taken) or w.surfing:
		clear(w)
		return
	var here:Vector2i=w.player_pos
	var next:=here
	# A player who saves on a landing may have no previous tile. Never
	# obscure a doorway, a stationary trainer, a pickup, or a surf tile.
	for candidate in [previous,here-Vector2i(w._dir_vec()),here+Vector2i.RIGHT,here+Vector2i.LEFT,here+Vector2i.DOWN,here+Vector2i.UP]:
		if not DIR.has(here-candidate) or not Rect2i(Vector2i.ZERO,w.tile_size).has_point(candidate):continue
		if w.is_blocked(candidate) or w.is_water(candidate) or not w.warp_at(candidate).is_empty():continue
		if not w._npc_at(candidate).is_empty() or not w.object_at(candidate).is_empty():continue
		next=candidate
		break
	if next==here:
		clear(w)
		return
	var companion=w.get_node_or_null(NAME)
	if not is_instance_valid(companion):
		companion=Partner.new()
		companion.name=NAME
		companion.cast=Cast
		w.add_child(companion)
	companion.follow(w,Cast.character({"unova_actor":"白露"}),w.map_data.id,next,DIR[here-next])

static func talk(g)->bool:
	if not hiking(g.world.map_data,g._flags()):return false
	var hiker=g.world.get_node_or_null(NAME)
	if not is_instance_valid(hiker) or hiker.tile!=Vector2i(g.world.player_pos)+Vector2i(g.world._dir_vec()):return false
	if not g.world.object_at(hiker.tile).is_empty():return false
	g._heal_party()
	g._persist()
	var note:="沿北边的横道往东，看到白色路标就要到涟漪镇啦。"
	match g.world.map_data.get("reversal_branch"):
		"hearth":note="原来火山口是在这里！先折回去，出洞往东可以回到上层。"
		"approach":note="沿着石阶一路往北，向东就能回到主洞。"
		"terrace":note="向北走就能回到主洞。其余两处出口都通向反转山的山坡。"
		"east":note="沿着通道往南走，尽头就是涟漪镇啦。"
		"pocket":note="这是条采样支路。沿原路返回主洞吧。"
	g._dialog(["大家都恢复精神了！"+note],"白露")
	return true

static func help_after_battle(g)->void:
	if hiking(g.world.map_data,g._flags()):g._heal_party()
