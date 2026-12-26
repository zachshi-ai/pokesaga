extends Node2D
## The field grid owns the enclosure and gate. Only residents of this
## particular address appear here. The player stays on the public path.
var occupants:Array=[]
var stations:Dictionary={}
var calls:Dictionary={}
var elapsed:=0.0

func populate(w)->void:
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	z_index=98
	occupants.clear()
	stations.clear()
	calls.clear()
	var g=w.get_parent()
	for fence in w.map_data.ranch_pens:
		var at:=Vector2i(int(fence.at[0]),int(fence.at[1]))
		var people:Array=[]
		if fence.stock.is_empty():
			if g and g.has_method("_flags"):
				people=g.save_data.get("regional_nurseries",{}).get(w.map_data.id,{}).get("parents",[])
		else:
			for n in fence.stock:people.append({"species_id":n})
		stations[at]=[]
		var bounds:Array=fence.bounds
		var l:=float(bounds[0]*16)+14
		var r:=float(bounds[2]*16)+2
		var t:=float(bounds[1]*16)+19
		var b:=float(bounds[3]*16)+9
		for i in people.size():
			var n:Dictionary=people[i]
			var id:=int(n.species_id)
			var lane0:=lerpf(l,r,float(i)/people.size())
			var lane1:=lerpf(l,r,float(i+1)/people.size())
			var path:="res://assets/party/%d.png"%id
			if not ResourceLoader.exists(path):path="res://assets/mon/%d.png"%id
			if not ResourceLoader.exists(path):continue
			var img:Texture2D=load(path)
			var who:String=n.get("name",Data.species_of(id).get("name",""))
			var to_gate:=Vector2(clampf(at.x*16+8+(i-(people.size()-1)/2.)*33,l,r),b)
			var points:=[Vector2(lane0+5,b-5),Vector2(lane1-7,b-3),
				Vector2(lane1-5,t+2),Vector2(lane0+6,(t+b)*.5)]
			var index:=(i*2+at.x)%4
			var start:Vector2=points[index]
			occupants.append({"texture":img,"id":id,"bell":at,"front":to_gate,"position":start,
				"route":points,"index":index,"rest":.2+.55*i,"stride":0.,"right":false,"arrived":false})
			stations[at].append(who)
	queue_redraw()

func summon(g,at:Vector2i)->void:
	var residents:Array=stations.get(at,[])
	if residents.is_empty():
		var desk:String={"alola_nursery":"南面","galar_bridge_nursery_room":"东侧"}.get(g.world.map_data.id,"西侧")
		g._dialog(["栏里还没有寄放的伙伴。%s的柜台可以办理寄放。"%desk],"铜铃")
		return
	calls[at]=6.
	for n in occupants:
		if n.bell==at:
			n.rest=0.
			n.arrived=false
	var names:PackedStringArray=[]
	for who in residents:
		if not names.has(who):names.append(who)
	g._dialog(["叮铃铃……%s听见声音，朝这里跑来了。"%("、".join(names))],"铜铃")

func _process(delta:float)->void:
	elapsed+=delta
	for q in calls.keys():
		calls[q]-=delta
		if calls[q]<=0.:calls.erase(q)
	for n in occupants:
		var called:=calls.has(n.bell)
		if not called:n.arrived=false
		if n.rest>0.:
			n.rest-=delta
			continue
		var end:Vector2=n.front if called else n.route[(int(n.index)+1)%4]
		var last:Vector2=n.position
		if absf(last.x-end.x)>.2:n.right=last.x<end.x
		n.position=last.move_toward(end,delta*(78. if called else 13.))
		n.stride+=last.distance_to(n.position)
		if n.position==end:
			if called:n.arrived=true
			else:
				n.index=(int(n.index)+1)%4
				n.rest=.7+float(int(n.id+n.index)%5)*.38
	queue_redraw()

func _draw()->void:
	for n in occupants:
		var base:Vector2=n.position.round()
		var hop:=int(int(n.stride/4.)%2==1 and n.rest<=0. and not n.arrived)
		var img:Texture2D=n.texture
		var s:=img.get_size()
		var size:Vector2=(s*(30./maxf(s.x,s.y))).round()
		draw_set_transform(base,0.,Vector2(-1 if n.right else 1,1))
		draw_rect(Rect2(-9,-3,18,3),Color("40382370"))
		draw_rect(Rect2(-6,-4,12,5),Color("40382350"))
		draw_texture_rect(img,Rect2(-floorf(size.x/2),-size.y+3-hop,size.x,size.y),false)
		if n.arrived:
			var dy:=-28-int(elapsed*3.)%2
			draw_rect(Rect2(-3,dy-2,2,2),Color("fff3c8"))
			draw_rect(Rect2(1,dy-2,2,2),Color("fff3c8"))
			draw_rect(Rect2(-3,dy,6,2),Color("df5163"))
			draw_rect(Rect2(-1,dy+2,2,2),Color("df5163"))
	draw_set_transform(Vector2.ZERO)
