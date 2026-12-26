"""The label by a threshold names the destination, in either direction.
A neighbourhood sign can be short. A shared hallway needs the floor.
Preserve puzzle directions and distinct passages within the same room."""
import json
import re
from .plan import write_json
from .native import local


LANDINGS={
    14:"城堡大厅",15:"钟楼",16:"钟室",
    63:"南侧大道",64:"西南大道",65:"北侧大道",66:"车站大道",
    67:"北侧广场",68:"南侧广场",69:"中央广场",
    77:"棱镜塔大厅",78:"馆主对战场",79:"第一问",80:"第二问",81:"第三问",82:"第四问",
    83:"研究所１Ｆ",84:"资料室２Ｆ",85:"博士实验室３Ｆ",
    86:"战术研究室１Ｆ",87:"精灵球研究室２Ｆ",89:"时装沙龙",90:"试衣间",
    91:"滑轮接待处１Ｆ",92:"制图室２Ｆ",94:"地下二层",95:"地下三层",
    104:"美术馆１Ｆ",105:"远山展厅２Ｆ",106:"时刻展厅３Ｆ",
    107:"摄影棚接待处",108:"录制厅",
    111:"摄影大厅１Ｆ",112:"编辑部２Ｆ",113:"咖啡座４Ｆ",114:"道场大楼１Ｆ",
    115:"二楼走廊",116:"格斗道场３Ｆ",124:"快门咖啡馆",
    135:"酒店大堂１Ｆ",136:"客房２Ｆ",137:"客房３Ｆ",138:"客房４Ｆ",139:"套房５Ｆ",
    144:"相纸工房１Ｆ",145:"暗房２Ｆ",
    163:"山坡咖啡馆１Ｆ",164:"山坡咖啡馆２Ｆ",181:"精练之塔前厅",
    183:"入门讲堂",184:"藏书室",185:"练习场",186:"守塔人房间",
    187:"比翼市海滨",188:"比翼市山顶",204:"树屋咖啡馆１Ｆ",205:"树屋咖啡馆２Ｆ",
    216:"日影咖啡馆１Ｆ",217:"日影咖啡馆２Ｆ",280:"反转对战之家",
    287:"香殿前庭",288:"香殿一楼长廊",289:"餐厅",290:"乐室",291:"书房",292:"展室",
    293:"二楼西翼",294:"二楼长廊",295:"二楼东翼",297:"客房",298:"香水室",299:"刺绣室",
    300:"水族室",301:"露台",302:"后花园",303:"结晶甬道",304:"化石采掘场",
    305:"镜穴一层",306:"地下一层",307:"双阶石室",308:"镜廊深处",
    309:"工厂前庭",310:"传送带车间",312:"会长办公室",
    329:"对战城堡大厅",330:"休息室",331:"花厅",332:"阅览室",333:"回廊",
    335:"电厂门禁",336:"配电大厅",337:"发电机组",338:"值班室",
    343:"终结洞窟入口",344:"矿井上层",345:"运煤小道",346:"洞窟深处",347:"蓝晶矿室",
    348:"旧矿室",353:"园艺小屋",354:"朋友狩猎区",355:"名片柜台",
}

STREET={14:"逊毕勒城",77:"棱镜塔",83:"布拉塔诺研究所",91:"南侧大道办公楼",
    104:"密阿雷美术馆",107:"宣传片摄影棚",135:"密阿雷大酒店",181:"精练之塔",
    288:"巴尔法姆香殿",305:"镜穴",310:"精灵球工厂",329:"对战城堡",336:"卡洛斯发电厂"}


def caption(a,b,door):
    i,j=a["kalos_zone"],b["kalos_zone"]
    old=door.get("kalos_label","")
    if a["id"]==b["id"]:return old
    if b["id"]=="kalos_cave":
        return b["name"]+("・北口" if door["to"]["at"][1]<50 else "・南口")
    if (i,j)==(93,96):return "" # The locked bookcase has no directory.
    if i in range(77,83) and j in range(77,83):return LANDINGS[j]
    if i in (135,136,137,138,139) and 135<=j<=139:return LANDINGS[j]
    if (i,j)==(95,94):return LANDINGS[j]
    if door.get("trigger")!="door" and old and old not in {
        "电梯","单轨电梯","研究所电梯","密阿雷市","密阿雷小巷","古木镇城堡","逊毕勒城","终结洞窟"
    }:return old
    name=b["name"]
    if name.endswith("关口") and "－" in name:
        halves=name[:-2].split("－")
        return next((word+"关口" for word in halves if word.endswith("号道路") and not a["id"][6:].isdigit()),
                    next(word for word in halves if not word.endswith("号道路"))+"关口")
    if door.get("trigger")=="door" and j in STREET:return STREET[j]
    if j in LANDINGS:return LANDINGS[j]
    if b.get("kalos_center"):return "宝可梦中心"
    # A city name before a middle dot is redundant at a shop door.
    name=re.sub(r"^.{1,5}[市镇]・","",name)
    if len(name)>10 and "・" in name:name=name.split("・")[-1]
    return name


def label_exits(keys):
    if not keys:return
    home=local("kalos","1").parent
    catalog={}
    for f in sorted(home.glob("kalos_*.json")):
        doc=json.loads(f.read_bytes())
        if "kalos_zone" in doc:catalog[doc["id"]]=doc
    changed=0
    for mid,m in catalog.items():
        revise=False
        for door in m["warps"]:
            dest=door["to"]["map"]
            if not (mid[6:] in keys or dest[6:] in keys):continue
            if dest in catalog:label=caption(m,catalog[dest],door)
            elif dest in {"kalos_pass_paldea_n3","galar_pass_kalos_cyllage"}:
                label="连理山口" if dest.startswith("kalos_") else "伽勒尔海峡隧道"
            else:continue
            if label!=door.get("kalos_label",""):
                if label:door["kalos_label"]=label
                else:door.pop("kalos_label",None)
                changed+=1
                revise=True
        if revise:write_json(local("kalos",mid[6:]),m)
    return changed
