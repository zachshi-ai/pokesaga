extends Node2D
## One indicator above the altar per plate. The actual lit squares remain
## visible after walking away and on a reload inside the chamber.
var lit:Array[Vector2]=[]
var tone:=Color.WHITE
const WHITE:=Color("fff8c4")

func illuminate(map:Dictionary,pressed:Array)->void:
	tone=Color(map.hoenn_art.sanctum)
	lit.clear()
	for entry in map.coord_events:
		if entry.get("source_script","") in pressed:
			lit.append(Vector2(entry.at[0],entry.at[1])*16+Vector2(8,8))
	queue_redraw()

func _draw()->void:
	for i in lit.size():
		var center:=lit[i]
		var indicator:=Vector2(97+7*i,15)
		draw_rect(Rect2(indicator,Vector2(5,5)),tone)
		draw_rect(Rect2(indicator+Vector2(1,1),Vector2(3,2)),WHITE)
		for row in range(-5,5):
			var w:=4 if row in [-4,3] else 2 if row in [-5,4] else 5
			draw_rect(Rect2(center+Vector2(-w,row),Vector2(w*2+1,1)),tone)
		draw_rect(Rect2(center+Vector2(-1,-4),Vector2(3,7)),WHITE)
		draw_rect(Rect2(center+Vector2(-3,-2),Vector2(7,3)),Color.WHITE)
	if lit.size()==7:
		for i in [88,152]:
			for row in range(-3,4):
				var w:=3-absi(row)
				draw_rect(Rect2(Vector2(i-w,17+row),Vector2(w*2+1,1)),WHITE)
