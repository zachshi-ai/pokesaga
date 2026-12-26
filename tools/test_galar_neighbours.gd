extends "res://tools/galar_visit.gd"
## Follow the rendering priority in World. Inspect every named resident,
## compare all four poses and test the turn-and-return beside the actual NPC.
const Resident=preload("res://core/field_neighbours.gd")
const Cast=preload("res://core/galar_cast.gd")
var posed:={}
var conversations:=0
var faces:=0
var posters:=0
var rooms:=0
var posed_in:={}
var desks:=0
var special:=0
var people:=0
var stationary:=0

func pose(view:Sprite2D)->Array:
	var tex:Texture2D=view.texture
	if not tex is AtlasTexture:return [tex,view.flip_h]
	return [tex.atlas,tex.region,view.flip_h]

func sheet(code:String)->void:
	if posed.has(code):return
	var body:=Sprite2D.new()
	var poses:=[]
	for direction in ["down","up","left","right"]:
		body.texture=null
		Resident.face(body,code,direction)
		var tex:=body.texture
		if not tex or not tex is AtlasTexture or tex.get_height()>32 or tex.get_width()>32:
			issue("unresolved "+code);break
		var im:=tex.get_image()
		if not im or im.get_used_rect().get_area()<24:issue("empty "+code);break
		var info:=pose(body)
		if info in poses:issue("repeated pose "+code);break
		poses.append(info)
		faces+=1
	posed[code]=poses
	body.free()

func turn(n:Dictionary,code:String)->void:
	var pt:=vec(n.at)
	var row:Dictionary=world._npc_at(pt)
	if row.name!=n.name:issue("different actor "+str(pt));return
	var view:Sprite2D=world._npc_nodes[2*world.npcs.find(row)+1]
	if view.get_meta("neighbour_job","")!=code:issue("drawing "+code+" "+n.name);return
	var start:=pose(view)
	var rests:=str(n.get("facing","down"))
	var initial:=str(row.get("facing","down"))
	if initial!=rests:issue("heading "+str(pt));return
	for d in DIR:
		if DIR[-d]==rests:continue
		var front:Vector2i=pt-d
		var counter:bool=world.is_desk(front)
		if counter:front-=d
		if not travel.has(front):continue
		var escape:Vector2i=Vector2i.ZERO
		for delta in DIR:
			if not travel.has(front+delta):continue
			escape=delta
			break
		if escape==Vector2i.ZERO:continue
		if not walk(front):return
		world.facing=DIR[d]
		world.step_interact()
		if world.last_npc.get("name")!=n.name:issue("interaction "+str([n.name,pt,world.last_event]));return
		if str(row.get("facing","down"))!=rests or pose(view)==start:issue("turn "+n.name);return
		if not world.step(escape):issue("moving away "+n.name);return
		world.tick_walk(1.)
		steps+=1
		if pose(view)!=start:issue("resume "+n.name);return
		if counter:desks+=1
		conversations+=1
		return
	# A resident behind a continuous checkout may be reachable only
	# from directly in front. Still confirm that the actual sprite appears.
	stationary+=1

func survey(id:String)->void:
	var region:=id.get_slice("_",0)
	var m:Dictionary=db.load_map(region,id)
	current=id
	var live:=[]
	for n in m.npcs:
		people+=1
		if Cast.character(n)!="":
			special+=1
			continue
		if n.has("field_prop") or n.has("unova_prop") or n.has("field_art") or n.get("gfx","")=="galar_fitting_mark":
			posters+=1
			continue
		var code:=Resident.job(n,region)
		if code.is_empty():issue("identity "+str([n.name,n.get("gfx","")]));return
		sheet(code)
		if not m.has("street_plan") or m.get("galar_water_approach",false):continue
		live.append([n,code])
	if live.is_empty():return
	enter(id,{"g_started":false})
	rooms+=1
	for pair in live:
		turn(pair[0],pair[1])
		if problems:return
	posed_in[region]=true

func run()->void:
	await begin("galar")
	game._flags().clear()
	for region in ["galar","armor","crown"]:
		for id in db.load_region(region).map_ids:
			if problems:break
			survey(id)
			if rooms%6==0:await process_frame
	if posed_in.size()!=3 or conversations<200 or posed.size()<20 or faces!=posed.size()*4:issue("coverage")
	print("GALAR NEIGHBOURS ","PASS" if not problems else "FAIL"," residents=",people," directional=",posed.size()," poses=",faces," named=",special,
		" other=",posters," rooms=",rooms," dialogues=",conversations," front only=",stationary," counters=",desks," steps=",steps)
	await done()
