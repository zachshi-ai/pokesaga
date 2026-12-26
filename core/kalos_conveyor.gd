extends Node2D
## Both switch panels and both belts derive their direction from the same
## save flag. Endpoints are ordinary floor. A ride never ends on a door.
const REVERSE:="k_freight_return"
const INK:=Color("31344c")
const HONEY:=Color("fac768")
const MINT:=Color("89ebbe")
var world
var setting:=false
var tick:=-1
var elapsed:=0.

static func vector(belt:Array,flags:Dictionary)->Vector2i:
	return Vector2i(0,int(belt[3])*(-1 if flags.get(REVERSE,false) else 1))

static func direction(field:Dictionary,pos:Vector2i,flags:Dictionary)->Vector2i:
	for belt in field.get("rollers",[]):
		if pos.x==int(belt[0]) and pos.y>=int(belt[1]) and pos.y<=int(belt[2]):
			return vector(belt,flags)
	return Vector2i.ZERO

static func board(field:Dictionary,pos:Vector2i,dir:Vector2i,flags:Dictionary)->bool:
	var belt:=direction(field,pos,flags)
	return belt==Vector2i.ZERO or dir==belt or dir==Vector2i.ZERO

static func reverse_belts(g)->void:
	var flags:Dictionary=g._flags()
	flags[REVERSE]=not flags.get(REVERSE,false)
	g.world.taken=flags
	g.held_dir=""
	g._persist()
	g._show_toast("西侧向南，东侧向北" if flags[REVERSE] else "西侧向北，东侧向南")

func _ready()->void:
	name="Conveyor"
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	_process(0.)

func _process(dt:float)->void:
	if not is_instance_valid(world):return
	elapsed=fposmod(elapsed+dt,1.)
	var reverse:bool=world.taken.get(REVERSE,false)
	var frame:=floori(elapsed*16)
	if frame==tick and reverse==setting:return
	setting=reverse
	tick=frame
	queue_redraw()

func arrow(pt:Vector2i,dy:int,col:Color)->void:
	for k in range(-4,5):
		draw_rect(Rect2(pt.x+k,pt.y+dy*(2-absi(k))-1,1,3),col)

func _draw()->void:
	if not is_instance_valid(world) or not world.map_data.has("rollers"):return
	for belt in world.map_data.rollers:
		var x:=int(belt[0])*16
		var dy:=vector(belt,world.taken).y
		var light:=MINT if dy<0 else HONEY
		for y in range(int(belt[1])*16,(int(belt[2])+1)*16,16):
			draw_rect(Rect2(x,y,16,16),INK)
			draw_rect(Rect2(x+1,y,14,16),Color("727889"))
			for track in [2,12]:
				draw_rect(Rect2(x+track,y,2,16),INK)
			for t in 4:
				var v:int=y+posmod(t*4+tick*dy,16)
				draw_rect(Rect2(x+1,v,14,1),Color("acaeb4"))
			if int(y/16)%2==0:
				var head:=Vector2i(x+8,y+7)
				arrow(head+Vector2i(0,1),dy,INK)
				arrow(head,dy,light)
	for button in world.map_data.roller_panels:
		var p:=Vector2i(button[0],button[1])*16
		draw_rect(Rect2(p.x,p.y-6,16,22),INK)
		draw_rect(Rect2(p.x+1,p.y-5,14,18),Color("a3afba"))
		draw_rect(Rect2(p.x+2,p.y-4,12,10),INK)
		arrow(p+Vector2i(8,1),1 if setting else -1,HONEY if setting else MINT)
		draw_rect(Rect2(p.x+5,p.y+8,6,3),Color("ca504c"))
