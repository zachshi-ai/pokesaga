extends Node2D
## The occupant uses the original stock icon. The gate never opens into
## the pen and the animal cannot acquire a blocking position on the lane.
const STOCK := preload("res://assets/kalos/maps/opening_rhyhorn.png")
const PAUSE := [0.95,2.1,1.3,1.6]
const WAYPOINTS := [Vector2(376,284),Vector2(398,291),Vector2(361,289),Vector2(356,275)]
var next:=0
var rest:=0.9
var beckoned:=false
var gate:=Vector2.ZERO
var pace:=0.0
var right:=false
var walking:=false
var ringing:=0.0
var nibbling:=false
var greeted:=false

func configure(at:Array)->void:
	position=Vector2(int(at[0])*16+8,int(at[1])*16+12)
	z_index=99+int(at[1])*2
	name="Paddock"
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST

func summon(column:int,feed:bool)->void:
	gate=Vector2(column*16+8,272)
	rest=0.
	ringing=0.65
	beckoned=true
	greeted=false
	nibbling=feed
	queue_redraw()

func _process(delta:float)->void:
	ringing=maxf(0.,ringing-delta)
	if rest>0.:
		rest=maxf(0.,rest-delta)
		if greeted or ringing>0.:queue_redraw()
		return
	var target:Vector2=gate if beckoned else WAYPOINTS[(next+1)%WAYPOINTS.size()]
	if absf(target.x-position.x)>0.1:right=target.x>position.x
	var now:=position.move_toward(target,(44. if beckoned else 15.)*delta)
	pace+=position.distance_to(now)
	position=now
	walking=position!=target
	greeted=false
	if not walking:
		if beckoned:
			beckoned=false
			greeted=true
			rest=3.
		else:
			next=(next+1)%WAYPOINTS.size()
			rest=PAUSE[next]
	queue_redraw()

func _draw()->void:
	var move:=int(pace/4.)%4 if walking else 0
	var dip:=1 if greeted and nibbling and int(rest*5.)%2==1 else 0
	var step:=int(move%2==1)
	var start:=-20-step+dip
	draw_set_transform(Vector2.ZERO,0.,Vector2(-1. if right else 1.,1.))
	draw_rect(Rect2(-11,-3,23,4),Color("79553880"))
	draw_rect(Rect2(-14,-2,29,2),Color("92744780"))
	draw_texture_rect_region(STOCK,Rect2(-14,start,27,15),Rect2(3,14,21,12))
	for side in 2:
		var raised:=int(move==(1 if side==0 else 3))
		var w:=14 if side==0 else 13
		draw_texture_rect_region(STOCK,Rect2(-14+14*side,start+15,w,5+step-raised*2-dip),Rect2(3+11*side,26,11-side,4))
	draw_set_transform(Vector2.ZERO)
	if greeted and rest>1.:
		var y:=-27-int(rest*4.)%2
		draw_rect(Rect2(-3,y,7,2),Color("ba484a"))
		draw_rect(Rect2(-2,y+2,5,1),Color("ba484a"))
		draw_rect(Rect2(-1,y+3,3,1),Color("ba484a"))
		draw_rect(Rect2(0,y+4,1,1),Color("ba484a"))
		for x in [-2,1]:draw_rect(Rect2(x,y-1,2,3),Color("ff8c83"))
		draw_rect(Rect2(-2,y,1,1),Color.WHITE)
	if ringing>0.:
		for i in [-1,1]:
			var offset:=Vector2(367,245)-position
			var x:int=i*(8+roundi(4*(0.65-ringing)))
			for v in [-1,1]:
				draw_line(offset+Vector2(x,v),offset+Vector2(x+3*i,4*v),Color("fff6ae"),2.)

static func ring(g,column:int)->void:
	var animal=g.world.find_child("Paddock",true,false)
	if not is_instance_valid(animal) or animal.is_queued_for_deletion():return
	g._pick("铜铃下挂着一小捆牧草。",["喂一把草","叫它过来","继续赶路"],func(i:int):
		if i not in [0,1] or not is_instance_valid(animal) or animal.is_queued_for_deletion():return
		animal.summon(column,i==0)
		g._show_toast("它闻到了新鲜牧草的香味。" if i==0 else "独角犀牛听见铃声，转过头来。"))
