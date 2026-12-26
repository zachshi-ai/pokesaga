extends SceneTree
## Check the sprite that world.gd would actually draw for every visible
## trainer and each conversation event, including side-facing frames.
var Actors
var Story
const Cast=preload("res://core/unova_cast.gd")
var seen:={}
var issues:={}
var trainers:=0
var talks:=0
var rooms:=0
var landings:=0
var guarded:=0
var phases:=0

func _initialize()->void:
	call_deferred("run")

func check_sprite(m:Dictionary,n:Dictionary)->void:
	if n.has("field_art") or n.has("field_prop") or n.has("unova_prop"):return
	var key:=Cast.character(n)
	if key=="":
		issues[str([m.id,n.name,n.get("unova_gfx","")])]="no sprite";return
	if seen.has(key):return
	seen[key]=true
	var sprite:=Sprite2D.new()
	for facing in ["up","down","left","right"]:
		for phase in 3:
			Cast.draw(sprite,key,facing,phase)
			if not sprite.texture or not sprite.texture.get_image().get_used_rect().has_area():
				issues[str([key,n.name,facing,phase])]="empty"
	sprite.free()

func survey(m:Dictionary,f:Dictionary,role:String="")->void:
	var rows:Array=Actors.roster(m,f)
	var found:=(role=="")
	var occupied:={}
	for n in rows:
		if n.get("pass_through",false):continue
		var at:=str(n.at)
		if occupied.has(at):issues[str([m.id,at,occupied[at],n.name])]="shared tile"
		occupied[at]=n.name
		if n.has("unova_trainer") and role=="":
			trainers+=1
			check_sprite(m,n)
		if role!="" and str(n.get("role","")).begins_with(role):
			if n.role==role:found=true
			check_sprite(m,n)
	if not found:issues[role]="missing"
	for target in m.get("clear_entries",[]):
		landings+=1
		if not occupied.has(str(target)):continue
		var duty:Array=load("res://core/unova_trainers.gd").DOOR_STAFF.get(m.id,[])
		if not duty.is_empty() and not f.get(duty[1],false) and occupied[str(target)]==duty[3]:
			guarded+=1
			continue
		issues[str([m.id,target,occupied[str(target)],role])]="on arrival"
	phases+=1

func run()->void:
	Actors=load("res://core/frlg_actors.gd")
	Story=load("res://core/unova_campaign.gd")
	var db=root.get_node("Data")
	for era in ["bw","b2"]:
		db.set_unova_era(era)
		var later:bool=era=="b2"
		var f:={"u1_started":true,"u1_starter":495,"u1_ghetsis":true,"u2_started":later,
			"u2_starter":501,"u2_champion":later,"u1_badge_8":true,"u2_badge_8":later,"us_bw_liberty_pass":true}
		for file in DirAccess.get_files_at("res://content/unova_native/"+era):
			if not file.ends_with(".json"):continue
			var m:Dictionary=db.load_unova_map(file.get_basename(),era)
			if m.get("unova_technical",false):continue
			survey(m,f)
			rooms+=1
		var sequence:={"u1_started":true,"u1_starter":495,"u1_ghetsis":later,"u2_starter":501,"u2_started":later}
		for e in Story.data().events:
			if int(e.era)!=(2 if later else 1):continue
			if e.trigger.kind=="talk" and e.get("route",false):
				survey(db.load_unova_map(e.map,era),sequence)
			if e.get("route",false):sequence[e.id]=true
			if e.trigger.kind!="talk" or int(e.era)!=(2 if later else 1):continue
			var marks:={"u2_started":later,"u1_starter":495,"u2_starter":501}
			for pre in e.require:marks[pre]=true
			marks.erase(e.id)
			survey(db.load_unova_map(e.map,era),marks,e.id)
			talks+=1
	for key in issues:print(key," ",issues[key])
	if trainers<300 or talks<80:issues["coverage"]=false
	print("UNOVA FACES ","PASS" if issues.is_empty() else "FAIL"," maps=",rooms," trainer appearances=",trainers," talks=",talks," stages=",phases," landings=",landings," guarded=",guarded," models=",seen.size()," issues=",issues.size())
	quit(0 if issues.is_empty() else 1)
