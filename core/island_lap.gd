extends RefCounted
## A visit-local time trial. Only the fastest completed lap survives a reload.
const RUN:=&"island_lap"
const BEST:="a_11_best_ms"

static func cancel(w)->void:
	if w.has_meta(RUN):w.remove_meta(RUN)

static func seconds(ms:int)->String:
	return "%.2f 秒"%(float(ms)*.001)

static func talk(g,npc:Dictionary)->void:
	var w=g.world
	if w.bike or w.surfing:
		g._dialog(["在红土跑道上要靠自己的双腿。下车再来吧。"],npc.name)
		return
	var best:=int(g._flags().get(BEST,0))
	var title:="往左过黑白线起跑，顺时针跑一圈。"
	if best:title+=" 最快 "+seconds(best)
	elif w.has_meta(RUN):title="要重新开始计时吗？"
	g._pick(title,["开始计时","怎么跑","退出计时" if w.has_meta(RUN) else "先不跑"],func(i:int):
		if i==0 and w.map_data.has("running_lines"):
			w.set_meta(RUN,{"index":0,"start":0,"cell":w.player_pos})
			g.toast.hide()
			g._refresh_hud()
		elif i==1:g._dialog(["顺着箭头跑。先过西侧绿线，再过北侧蓝线和东侧红线，最后穿过黑白线。","跑出白边、骑车或离开这里就会取消。每次只记你最快的一圈。"],npc.name)
		elif i==2:cancel(w))

static func hint(w)->String:
	var state:Dictionary=w.get_meta(RUN)
	if state.index==0:return "← 黑白线起跑　B 加速"
	return "%s  %d/3"%[seconds(Time.get_ticks_msec()-int(state.start)),state.index-1]

static func step(g)->void:
	var w=g.world
	var state:Dictionary=w.get_meta(RUN)
	var gates:Array=w.map_data.get("running_lines",[])
	var at:Vector2i=w.player_pos
	if w.bike or w.surfing or gates.is_empty() or at-state.cell!=w.last_dir or not preload("kalos_wheels.gd").on_track(w.map_data,at,"running_track"):
		cancel(w)
		g._show_toast("离开了跑道。找计时员就能再来。")
		return
	state.cell=at
	var gate:Array=gates[state.index%gates.size()]
	var direction:=Vector2i(gate[2],gate[3])
	var offset:=at-Vector2i(gate[0],gate[1])
	if offset.length_squared()>1 or offset.x*direction.x+offset.y*direction.y!=0:return
	if w.last_dir!=direction:
		if w.last_dir==-direction:g._show_toast("方向反啦，跟着白箭头跑！")
		return
	var now:=Time.get_ticks_msec()
	if state.index==gates.size():
		var ms:=maxi(1,now-int(state.start))
		var best:=int(g._flags().get(BEST,0))
		cancel(w)
		if not best or ms<best:
			g._flags()[BEST]=ms
			g._persist()
			g._show_toast("一圈 %s　新纪录！"%seconds(ms))
		else:g._show_toast("一圈 %s　最快 %s"%[seconds(ms),seconds(best)])
	else:
		if not state.index:state.start=now
		state.index+=1
		g._refresh_hud()
