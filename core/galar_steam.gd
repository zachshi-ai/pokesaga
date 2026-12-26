extends Node2D
## Three small cylinders share six units of steam. The dial and field
## animation use the same readings as the valves and the save file.
const START:=[4,1,1]
const GOAL:=[1,3,2]
const LABELS:=["左表","中表","右表"]
const INK:=Color("#302e44")
const GOLD:=Color("#f9c262")
const AQUA:=Color("#45dcd7")
const PALE:=Color("#fff6bd")
const RED:=Color("#db4a49")
const GREEN:=Color("#32914c")
var host
var meters:=[]
var hub:=Vector2.ZERO
var phase:=0
var elapsed:=0.
var state:=[]
var running:=false

static func read(f:Dictionary)->Array:
	if f.get("g_engine_fixed",false):return GOAL.duplicate()
	var raw=f.get("g_pressure",START)
	if not raw is Array or raw.size()!=3:return START.duplicate()
	var values:=[]
	var total:=0
	for v in raw:
		if not (v is int or v is float) or v!=int(v) or v<0 or v>4:return START.duplicate()
		values.append(int(v))
		total+=int(v)
	return values if total==6 else START.duplicate()

static func shift(before:Array,src:int,dst:int)->Array:
	var next:=before.duplicate()
	if src==dst or before[src]<=0 or before[dst]>=4:return next
	next[src]-=1
	next[dst]+=1
	return next

static func inspect(g,index:int)->void:
	var f:Dictionary=g._flags()
	var values:=read(f)
	if f.get("g_engine_fixed",false):
		g._dialog(["蒸汽顺着铜管流动，飞轮带着机器平稳转动。"],"蒸汽工场")
		return
	if index<0:
		g._dialog(["飞轮停着。左表要调到1，中表调到3，右表调到2。","转动北墙的分流阀，每次能把一格蒸汽送到另一只表。"],"检修牌")
		return
	var positions:=[(index+1)%3,(index+2)%3]
	var labels:=positions.map(func(i):return "送一格给"+LABELS[i])
	var legend:="%s　%d／%d　　三表读数 %d · %d · %d"%[LABELS[index],values[index],GOAL[index],values[0],values[1],values[2]]
	g._pick(legend,labels+["全部复位","松开阀门"],func(choice):
		if choice<0 or choice>2 or f.get("g_engine_fixed",false):return
		if choice==2:
			f.erase("g_pressure")
			g._persist()
			g._show_toast("三只表已复位。")
			return
		if read(f)!=values:return
		var next:=shift(values,index,positions[choice])
		if next==values:
			g._dialog(["这边已经没有蒸汽了。" if values[index]==0 else "那边的气缸已经满了。"],LABELS[index])
			return
		if next==GOAL:
			f.erase("g_pressure")
			f.g_engine_fixed=true
			g._give_item("火之石",1)
			g.snd.play_sfx("item")
			g._dialog(["汽笛响了！桌上的零件也跟着轻轻抖了起来。","钳工把一块火之石递给了你。"],"蒸汽工场")
		else:
			f.g_pressure=next
			g._show_toast("左 %d　中 %d　右 %d"%next)
		g._persist())

func setup(owner_world,plan:Dictionary)->void:
	host=owner_world
	for m in plan.meters:meters.append(Vector2(m[0]*16+8,m[1]*16-9))
	hub=Vector2(plan.wheel[0]*16+8,plan.wheel[1]*16+6)
	refresh()

func refresh()->void:
	state=read(host.taken)
	running=host.taken.get("g_engine_fixed",false)
	queue_redraw()

func _process(delta:float)->void:
	elapsed+=delta
	if elapsed<.075:return
	elapsed=fmod(elapsed,.075)
	if running:phase=(phase+1)%48
	if running or read(host.taken)!=state:refresh()

func point(i:int)->Vector2:
	return Vector2.from_angle(-PI*.95+PI*.225*i)

func _draw()->void:
	for i in meters.size():
		var p:Vector2=meters[i]
		for j in 5:
			var end:Vector2=p+(point(j)*9).round()
			draw_circle(end,2 if GOAL[i]==j else 1,GREEN if GOAL[i]==j else INK)
		var pointer:Vector2=p+(point(state[i])*8).round()
		draw_line(p,pointer,RED,2)
		draw_circle(p,2,INK)
		for j in 4:
			draw_rect(Rect2(p+Vector2(-13+j*7,15),Vector2(5,2)),AQUA if j<state[i] else Color("#596074"))
		draw_rect(Rect2(p+Vector2(-4,5),Vector2(8,3)),GREEN if state[i]==GOAL[i] else RED)
	var angle:=phase*TAU/48.
	for n in 8:
		var edge:Vector2=hub+(Vector2.from_angle(angle+TAU*n/8.)*19).round()
		draw_line(hub,edge,Color("#ba733b"),4)
		draw_line(hub,edge,GOLD,2)
		draw_circle(edge,2,PALE)
	draw_circle(hub,8,INK)
	draw_circle(hub,6,GOLD)
	draw_circle(hub,4,Color("#747783"))
	draw_circle(hub+(Vector2.from_angle(angle)*3).round(),2,PALE)
	if running:
		for s:int in [-1,1]:
			var dx:=int(hub.x)+s*26
			var y:=int(hub.y)-6+roundi(sin(angle)*7)*s
			draw_rect(Rect2(dx-4,y,8,3),AQUA)
