extends RefCounted
## A short trail through three working households. Loose fleece, spun
## skeins and finished clothes are separate from the league's key items.
const Fashion=preload("res://core/galar_fashion.gd")
const DYES={"青叶绿":"529363","红花绯":"be585f","靛草蓝":"477aaf"}

static func talk(g,npc:Dictionary)->void:
	var f:Dictionary=g._flags()
	var closet:Dictionary=g.save_data.get("galar_wardrobe",{})
	var color:=str(f.get("g_yarn",""))
	var missing:=DYES.keys().filter(func(k):return not closet.has(DYES[k]))
	var done:=missing.is_empty()
	var name:String=npc.name
	match str(npc.galar_wool):
		"flock":
			if done or color or f.get("g_fleece",false):
				g._dialog(["毛辫羊把脸贴在栅栏上，慢慢嚼着干草。"],name)
			else:
				g._pick("栅栏上挂着一小团羊毛",["捡起羊毛","留在原处"],func(i):
					if i:return
					f.g_fleece=true
					g._persist()
					g._dialog(["拈下了一团松软的羊毛。左边的牧羊人向你招了招手。"],name))
		"herd":
			if done:g._dialog(["下回赶集，也要穿着咱们牧场的羊毛衫去呀。"],name)
			elif color:g._dialog(["白线先带去草路镇的草木染坊。染好颜色，再交给镇上的织工。"],name)
			elif not f.get("g_fleece",false):g._dialog(["从左侧进羊圈，去看看毛辫羊。它们换下的毛常挂在栅栏上。","捡一团过来，我帮你纺成线。"],name)
			else:
				f.erase("g_fleece")
				f.g_yarn="原白"
				g._persist()
				g._dialog(["捻一捻，再拉长……好了！拿着这团白线去草路镇的草木染坊吧。"],name)
		"dye":
			if done:g._dialog(["三缸颜色都试过了。喜欢哪一件，随时可以去试衣间换上。"],name)
			elif not color:g._dialog(["先去4号道路的剪毛棚，带一团牧羊人纺好的白线来。"],name)
			elif color!="原白":g._dialog(["这团"+color+"毛线已经晾干了。送到镇上的织布人家吧。"],name)
			else:
				g._pick("挑一缸染料",missing+["先不染"],func(i):
					if i>=missing.size() or i<0:return
					f.g_yarn=missing[i]
					g._persist()
					g._dialog(["染出了"+str(missing[i])+"！沥干、晾好，再送去镇上的织布人家。"],name))
		"tailor":
			if done:Fashion.fitting(g)
			elif color=="原白":g._dialog(["白线还差一点颜色。去镇上的草木染坊挑一缸染料吧。"],name)
			elif not DYES.has(color):g._dialog(["想织毛衣，就去4号道路的剪毛棚找牧羊人。拿到线再去草木染坊。"],name)
			else:
				var code:String=DYES[color]
				g._pick("织一件"+color+"毛衣？",["织好就穿上","织好收进衣柜","再等等"],func(i):
					if i not in [0,1] or f.get("g_yarn","")!=color:return
					f.erase("g_yarn")
					var title:="草路毛衣·"+color
					g.save_data.get_or_add("galar_wardrobe",{})[code]=title
					if i==0:Fashion.wear(g,code)
					else:g._persist()
					var tip:="换上了" if i==0 else "收好了"
					g._dialog([tip+title+"。回家照镜子或去服装店就能换装。"],name))
