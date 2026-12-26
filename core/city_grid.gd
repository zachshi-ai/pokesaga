extends Node2D
## Lamps on the observatory and its two circuits share the battle flag.
## Keep the ground trace behind the player, including during a turn in place.
var world:Node
var lines:Array[PackedVector2Array]=[]
var eyes:Array[Vector2]=[]
var powered:=false
var power_flag:="a_ultra_necrozma"
var frame:=0
var elapsed:=0.0
const BLUE:=Color("#8af7ff")
const ICE:=Color("#fff1b9")
const MINT:=Color("#e5ffff")

func setup(host:Node,grid:Dictionary)->void:
	world=host
	power_flag=grid.get("switch",power_flag)
	powered=world.taken.get(power_flag,false)
	for line in grid.paths:
		var path:=PackedVector2Array()
		for point in line:path.append(Vector2(point[0],point[1])*16+Vector2(8,8))
		lines.append(path)
	for lens in grid.eyes:
		eyes.append(Vector2(lens[0],lens[1])*16+Vector2(8+lens[2],lens[3]))
	if host.map_data.id=="alola_megalopolis":z_index=129

func _process(dt:float)->void:
	elapsed+=dt
	if elapsed<.095:return
	elapsed=fmod(elapsed,.095)
	frame=(frame+1)%96
	powered=world.taken.get(power_flag,false)
	queue_redraw()

func _draw()->void:
	for line in lines:
		var dist:float=0
		for j in range(line.size()-1):
			var a:=line[j]
			var b:=line[j+1]
			var gap:=a.distance_to(b)
			if powered:
				draw_line(a,b,Color("#246f97"),3)
				draw_line(a,b,BLUE)
			var span:=48 if powered else 96
			var head:=fposmod(frame*(4 if powered else 2)-dist,span)
			while head<=gap:
				var at:=a.lerp(b,head/gap).round()
				draw_rect(Rect2(at-Vector2(2,2),Vector2(5,5)),Color(0.24,0.93,1,.31))
				draw_rect(Rect2(at-Vector2.ONE,Vector2(3,3)),MINT if powered else BLUE)
				head+=span
			dist+=gap
		for point in line:
			draw_circle(point,2,ICE if powered else Color("#7fbddd"))
	if not powered:return
	for i in eyes.size():
		var at:=eyes[i]
		var t:=absf(8.0-(frame+i*2)%16)
		var edge:=6+int(t*.75)
		var color:=BLUE if i%2 else ICE
		draw_circle(at,edge+3,Color(color,.15))
		draw_circle(at,edge,Color(color,.23))
		draw_line(at-Vector2(edge,0),at+Vector2(edge,0),color)
		draw_line(at-Vector2(0,edge),at+Vector2(0,edge),color)
		draw_circle(at,3,MINT)
