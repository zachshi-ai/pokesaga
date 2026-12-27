extends "res://scenes/berry_press.gd"
signal departed(won: bool, played: bool)
const Party:=preload("res://core/party.gd")
const Battle:=preload("res://core/battle.gd")
var entrant: Array=[]
var foe_id:=0
var foe: Array=[]
var engine
var choices: Dictionary={}
var round_id:=0
var winner:=""
var committed:=false
var received_end:=false
var seen_receipt:=false
var claim: Button
var give_up:HBoxContainer
var skills:GridContainer
var retire:Button
var prefix:=""

func launch(mon: Dictionary) -> void:
	entrant=[int(mon.species_id),int(mon.level),str(mon.form),mon.moves.duplicate(),str(mon.get("held","")),Party.shiny_kind(mon)]
	setup("")

func join_payload() -> Dictionary:return {"type":"join","mon":entrant}
func port_number() -> int:return 25746

func menu() -> void:
	clear_panel()
	phase="menu"
	label_for("通信单打 · 一对一",18)
	hint=label_for("各派一只伙伴上场。练习赛不计入通信战绩。",13)
	action("与工作人员练习",practice)
	room_actions()
	action("离开柜台",func():leave(0))

func practice() -> void:
	role="practice"
	foe=[133,entrant[1],"",[33,98,44,28],"","none"]
	engine=Battle.new(randi())
	engine.start([make_mon(entrant)],[make_mon(foe)])
	phase="match"
	publish()

func service_name() -> String:return "通信对战"

func lobby() -> void:
	clear_panel()
	phase="lobby"
	label_for("通信单打",18)
	if role=="host":
		var ips:=Array(IP.get_local_addresses()).filter(func(ip):return ip.is_valid_ip_address() and not ":" in ip and not ip.begins_with("127.") and not ip.begins_with("169.254."))
		label_for("房间地址　"+"　".join(ips),12)
	hint=label_for("等待另一位训练家",14)
	if role=="host":action("开始对战",begin)
	action("返回",func():leave(0))

func valid_mon(p) -> bool:
	return p is Array and p.size()==6 and not Data.species_of(int(p[0])).is_empty() and int(p[1]) in range(1,101) and p[3] is Array and p[3].size() in range(1,5) and p[3].all(func(id):return not Data.move_of(int(id)).is_empty())

func make_mon(p: Array) -> Dictionary:
	var mon:=Party.make(int(p[0]),int(p[1]),p[3],str(p[2]))
	mon.held=str(p[4])
	mon.berry=""
	Party.set_shiny_kind(mon,str(p[5]))
	return mon

func begin() -> void:
	if phase!="lobby" or role!="host" or foe_id==0:return
	engine=Battle.new(randi())
	engine.start([make_mon(entrant)],[make_mon(foe)])
	phase="match"
	publish()

func snapshot(mon: Dictionary) -> Array:
	return [mon.name,mon.hp,mon.max_hp,mon.level,mon.moves,mon.pp,mon.status]

func publish() -> void:
	choices.clear()
	round_id+=1
	var a:=snapshot(engine.cur_a())
	var b:=snapshot(engine.cur_b())
	var lines: Array=engine.log.slice(maxi(0,engine.log.size()-3))
	var p={"type":"board","mine":b,"foe":a,"n":round_id,"log":" ".join(lines).left(60)}
	send(foe_id,p)
	show_board(a,b,p.log)

func show_board(m: Array,other: Array,msg: String) -> void:
	clear_panel()
	phase="match"
	committed=false
	prefix=msg if msg!="" else "选择本回合的招式"
	for row in [[m,"我方"],[other,"对手"]]:
		var mon:Array=row[0]
		var strip:=HBoxContainer.new()
		layout.add_child(strip)
		var name_tag:Label=theme_ui.label("%s  %s  Lv.%d"%[row[1],mon[0],mon[3]],14)
		name_tag.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		name_tag.custom_minimum_size=Vector2(182,24)
		strip.add_child(name_tag)
		var bar:=Control.new()
		bar.custom_minimum_size=Vector2(102,24)
		strip.add_child(bar)
		theme_ui.meter(bar,0,8,101,float(mon[1])/maxi(1,int(mon[2])))
		var hp:Label=theme_ui.label("%d / %d"%[mon[1],mon[2]],13)
		hp.custom_minimum_size.x=90
		hp.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
		strip.add_child(hp)
	hint=label_for(prefix,13)
	hint.custom_minimum_size.y=47
	skills=GridContainer.new()
	skills.columns=2
	layout.add_child(skills)
	var has_move=false
	for i in m[4].size():
		var b:Button=theme_ui.button("%s　PP %d"%[Data.move_of(int(m[4][i])).name,int(m[5][i])],select.bind(i),true)
		b.custom_minimum_size=Vector2(187,45)
		skills.add_child(b)
		b.disabled=(int(m[5][i])<=0)
		has_move=has_move or not b.disabled
	if not has_move:
		var force:Button=theme_ui.button("挣扎",select.bind(0),true)
		force.custom_minimum_size=Vector2(187,45)
		skills.add_child(force)
	retire=action("认输",confirm_leave)
	give_up=HBoxContainer.new()
	layout.add_child(give_up)
	var stay:Button=theme_ui.button("继续对战",confirm_leave,true)
	var quit:Button=theme_ui.button("确认认输",surrender)
	for button in [stay,quit]:
		button.custom_minimum_size=Vector2(187,46)
		give_up.add_child(button)
	give_up.hide()

func confirm_leave()->void:
	var ask:=not give_up.visible
	give_up.visible=ask
	skills.visible=not ask
	retire.visible=not ask
	hint.text="要结束这场对战吗？" if ask else ("已选定，等待对方行动。" if committed else prefix)

func surrender()->void:
	if role=="client":send(1,{"type":"surrender"})
	else:finish_match("b")

func handle_back()->void:
	if phase=="match":confirm_leave()
	elif phase!="result" or not claim.disabled:super.handle_back()

func select(index: int) -> void:
	if phase!="match" or committed:return
	committed=true
	hint.text="已选定，等待对方行动。"
	if role=="client":send(1,{"type":"move","n":round_id,"i":index})
	elif role=="practice":
		engine.run_turn("move:%d"%index,engine.opponent_move(true))
		if engine.over:finish_match(engine.winner)
		else:publish()
	else:accept_choice("a",index)

func accept_choice(side: String,index: int) -> void:
	if phase!="match" or choices.has(side):return
	var mon: Dictionary=engine.cur_a() if side=="a" else engine.cur_b()
	if index<0 or index>=mon.moves.size():return
	if int(mon.pp[index])<=0 and mon.pp.any(func(n):return int(n)>0):return
	choices[side]="move:"+str(index)
	if choices.size()==2:
		engine.run_turn(choices.a,choices.b)
		if engine.over:finish_match(engine.winner)
		else:publish()

func finish_match(w: String) -> void:
	if phase!="match":return
	winner=w
	send(foe_id,{"type":"done","winner":w})
	end_screen(w=="a")

func end_screen(win: bool) -> void:
	phase="result"
	received_end=win
	clear_panel()
	if role=="practice":
		label_for("练习赛胜利！" if win else "练习赛结束",19)
		label_for("本局没有消耗伙伴的体力和道具。",14)
		claim=action("回柜台",func():leave(0))
		return
	label_for("通信对战胜利！" if win else "通信对战结束。",18)
	claim=action("登记战绩",func():leave(0))
	if role=="host":
		claim.disabled=true
		remaining=4

func leave(_n: int) -> void:
	if phase=="closed":return
	var played:=phase=="result" and role!="practice"
	var result:=played and received_end
	phase="closed"
	if wire:wire.close();wire=null
	departed.emit(result,played)
	hide()
	queue_free()

func peer_left(id: int) -> void:
	if id!=foe_id:return
	if phase=="lobby":
		foe_id=0
		foe=[]
		hint.text="等待另一位训练家"
	elif phase=="match":fail("同伴离开，对战中止。")

func receive(id: int,p: Dictionary) -> void:
	var type:String=p.get("type","")
	if role=="host":
		if type=="join":
			if phase!="lobby" or foe_id!=0 or not valid_mon(p.get("mon")):send(id,{"type":"abort"});return
			foe_id=id
			foe=p.mon
			hint.text="对手已就位："+str(Data.species_of(int(foe[0])).name)
		elif id==foe_id and type=="receipt":seen_receipt=true
		elif id==foe_id and phase=="match":
			if type=="move" and int(p.get("n",-1))==round_id:accept_choice("b",int(p.get("i",-1)))
			elif type=="surrender":finish_match("a")
	elif role=="client" and id==1:
		match type:
			"board":
				if phase in ["lobby","match"] and p.get("mine",[]) is Array and p.mine.size()==7 and p.get("foe",[]) is Array and p.foe.size()==7:
					round_id=int(p.n)
					show_board(p.mine,p.foe,str(p.get("log","")))
			"done":
				if phase=="match":
					send(1,{"type":"receipt"})
					end_screen(str(p.winner)=="b")
			"abort":fail("房间不可用或已经结束。")

func _process(delta: float) -> void:
	super._process(delta)
	if role=="client" and phase=="match" and wire.get_connection_status()==MultiplayerPeer.CONNECTION_DISCONNECTED:fail("房间已关闭。")
	if phase=="result" and role=="host" and claim.disabled:
		remaining-=delta
		claim.disabled=not seen_receipt and remaining>0
