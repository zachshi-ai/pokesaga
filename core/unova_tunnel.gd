extends Node2D
## Free-swimming banks are behind the glass, below all field actors. Update
## the small slice around the player's row, including at both ends.
const SOUTH:="unova_b2_zone_414"
const NORTH:="unova_b2_zone_471"
const TUBE:="unova_marine_tube"
var host:Node2D
var sheet:Texture2D
var elapsed:=0.
var last:=-1
var draw_count:=0

static func cross_gate(flags:Dictionary,source:String,destination:String)->void:
	if destination==TUBE:
		if source in [SOUTH,NORTH] and flags.get("u2_shadow",false):flags.u2_tube_from=source
		else:flags.erase("u2_tube_from")
	elif source==TUBE:
		var origin:String=flags.get("u2_tube_from","")
		if origin in [SOUTH,NORTH] and destination in [SOUTH,NORTH] and origin!=destination and flags.get("u2_shadow",false):
			flags.u2_tube_open=true
		flags.erase("u2_tube_from")

static func service(g,npc:Dictionary)->bool:
	if not npc.get("marine_service",false):return false
	var entry:String=g.world.map_data.get("id","")
	if entry not in [SOUTH,NORTH]:return false
	var flags:Dictionary=g._flags()
	if not flags.get("u2_started",false) or flags.get("u1_memory",false) or not flags.get("u2_shadow",false):
		g._dialog(["前方的道路还没有开放。双龙市那边有消息后再来吧。"],npc.name)
	elif not flags.get("u2_tube_open",false):
		g._dialog(["第一次请沿着灯带穿过海洋隧道。到达对面车站后，就能免费乘车往返。"],npc.name)
	else:
		var south:=entry==SOUTH
		var next:={"region":"unova","map":NORTH if south else SOUTH,"unova_native":true,
			"at":[6,6] if south else [7,12],"facing":"up" if south else "down"}
		g._pick("海洋隧道接驳车",["前往青海波站" if south else "前往涟漪站","步行参观"],func(i):
			if i!=0 or g.world.map_data.id!=entry:return
			g._do_warp(next)
			if g.world.map_data.id==next.map:g._persist())
	return true

func _ready()->void:
	sheet=load("res://assets/street_layers/architecture/ocean_schools.png")
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST

func _process(delta:float)->void:
	elapsed+=delta
	var frame:=floori(elapsed*15.)
	if frame==last:return
	last=frame
	queue_redraw()

func _draw()->void:
	if not is_instance_valid(host) or not sheet:return
	var cy:float=host.player_pos.y*16.
	var clock:=floorf(elapsed*15.)/15.
	draw_count=0
	for index in range(maxi(0,floori((cy-300)/82.)),mini(37,ceili((cy+240)/82.))):
		var deep:=index%7==4
		var direction:=1. if index%3==0 else -1.
		var speed:=15. if deep else 19.+(index*3)%13
		var ridge:=206.+direction*fposmod(clock*speed+index*191.,562.)
		var px:=fposmod(ridge+25.,562.)-25.
		var py:=index*82.+158.+10.*sin(clock*.7+index*.41)
		var size:=Vector2(76,66) if deep else Vector2(28,18)
		for fish in (1 if deep else 3+index%4):
			var row:=fish%2
			var delay:=(fish+1)/2
			var x:=roundf(px-direction*(delay*22.+3.*sin(clock+fish)))
			if x<0. or x>512.:continue
			var y:=roundf(py+sin(clock*1.2+fish*.9)*3.+(0. if fish==0 else (9.+delay*4.)*(1. if row==1 else -1.)))
			var frame:=(last/(6 if deep else 3)+fish)%2
			var sample:=Vector2(frame*76,72 if deep else index%4*18)
			draw_set_transform(Vector2(x,y),0.,Vector2(direction,1.))
			draw_texture_rect_region(sheet,Rect2(-size*.5,size),Rect2(sample,size),Color(0.98,1.,1.,.93))
			draw_count+=1
		draw_set_transform(Vector2.ZERO)
		# A slowly rising plume breaks into smaller bubbles near each school.
		for n in 5:
			var time:=fposmod(clock*13.+n*21.4,107.)
			var height:=roundf(index*82.+205.-time)
			var side:=roundf((148 if index%2==0 else 337)+sin(time*.095+n)*4.)
			draw_arc(Vector2(side,height),1. if n%2==0 else 2.,.5,5.9,9,Color(.78,1.,1.,.75),1.)
