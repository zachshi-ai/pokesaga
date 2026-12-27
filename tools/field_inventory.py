#!/usr/bin/env python3
"""List the unique field files, their street data and their built-in exits.

The two Unova eras have separate files and share the same six dream maps
and four paths. Platinum's three flower-path states have separate files.
Keep the instance-based grotto in the survey even though it is not a
fixed edge in the road graph. Account for every other header separately.
"""
import argparse
import base64
from collections import Counter
import csv
import io
import json
from pathlib import Path
from zipfile import ZipFile
import zlib

from audit_region_paths import REGIONS, ROOT, files_for, read

FOLDER = ROOT.parent / "doc" / "field-audit" / "4.70"
POPCOUNT = tuple(bin(n).count("1") for n in range(256))
COUNTRIES = {
    "sinnoh": "神奥", "unova": "合众", "kalos": "卡洛斯", "alola": "阿罗拉",
    "galar": "伽勒尔", "armor": "铠岛", "crown": "王冠雪原", "aether": "以太乐园",
    "ultra": "究极空间", "distortion": "反转空间支路", "dream": "梦境",
}


def section(file):
    parts = file.relative_to(ROOT).parts
    if parts[0] == "platinum_native":
        return "神奥", "花之通道开放" if parts[1] == "flower" else "白金"
    if parts[0] == "unova_native":
        return "合众", "两年后" if parts[1] == "b2" else "两年前"
    country = COUNTRIES[parts[1]]
    label = "跨区道路" if "_pass_" in file.stem else "共用"
    return country, label


def collision_key(m):
    return (tuple(m["size"]), json.dumps(m["physics"], sort_keys=True, separators=(",", ":")))


def separate_room(file, data, layouts):
    name = file.stem
    if data.get("unova_technical"):
        return data["unova_technical_reason"]
    if not data.get("platinum_technical"):
        raise ValueError("ordinary field missing a path layer: " + name)
    if name.startswith("sinnoh_unknown_"):
        if any(data.get(key) for key in ("warps", "coord_events", "npcs")):
            raise ValueError("numbered field now has events, review its route: " + name)
        same = layouts.get(collision_key(data))
        if same:
            return "无独立出入口，与 " + same + " 的尺寸及碰撞数据相同"
        return "无独立出入口，与现有步行地图的碰撞数据不同，未单独重铺"
    if "_dp_" in name:
        return "旧版场景，白金使用独立布局"
    if "battle_tower" in name:
        return "对战塔挑战专用区"
    if name == "sinnoh_underground":
        return "地下通道玩法使用挖掘界面"
    if "contest_hall" in name:
        return "华丽大赛舞台，按活动开启"
    return "通信或记录交互专用区"


def visit_info(m):
    """An activity is entered from its corresponding desk, never a street edge."""
    if m.get("excavation_zones"):
        return "步行探矿", "探险套装 → 步行探矿 → 选择矿脉"
    room = m.get("facility_room")
    if not room:
        return None
    kind = room["kind"]
    if m.get("platinum_native"):
        if kind == "contest":
            return "华丽大赛", "家缘市华丽大赛会场 → 选择项目和队员 → 登台"
        return "对战塔", "神奥夺冠后到对战塔报名 → 步行前往赛场"
    if kind in ("memory", "alternative"):
        title = "两年前的片段" if kind == "memory" else "白 2 的另一面"
        return title, "两年后战胜艾莉丝，回到合众主角家 → START → 工具 → 回忆链接 → " + title
    if kind in ("carriage", "platform"):
        return "对战地铁", "雷文市对战地铁报名 → 步行上车"
    if kind == "hall":
        return "名人堂", "相应时期的合众联盟冠军战后登记队伍"
    if kind == "musical":
        return "音乐剧", "雷文市音乐剧会馆 → 选择队员、剧目和装饰 → 登台"
    if kind in ("lobby","upper","guard","lower","head"):
        venue = m["name"].split("·")[0]
        return venue, "两年后在" + venue + "报名 → 步行前往赛场"
    raise ValueError("missing entrance " + m["name"])


def encode(rows):
    out = io.StringIO()
    csv.writer(out, delimiter="\t", lineterminator="\n").writerows(rows)
    return out.getvalue().encode("utf-8")


def build(archive=None):
    entries = [["地区", "场景", "地图编号", "名称", "宽", "高", "标记路径格", "传送格", "地图人物",
                "物件", "树洞入口", "数据文件"]]
    extra = [["地区", "场景", "地图编号", "名称", "未计入的原因", "数据文件"]]
    events = [["地区", "场景", "地图编号", "名称", "活动", "进入方式", "原清单", "数据文件"]]
    stats = Counter()
    files = {p for tag in REGIONS for p in files_for(tag)}
    # Numbered headers in the Platinum data include alternative matrices.
    # Report a real walkable counterpart only if the full collision data match.
    layouts = {}
    for file in sorted((ROOT / "platinum_native" / "maps").glob("*.json")):
        m = read(file)
        if m.get("footpaths"):
            layouts.setdefault(collision_key(m), file.stem)
    holes = []
    for file in sorted(files):
        key = file.relative_to(ROOT.parent).as_posix()
        if archive and archive.read("assets/" + key) != file.read_bytes():
            raise ValueError("APK differs from current field: " + key)
        m = read(file)
        for warp in m.get("warps", []):
            target = warp.get("to", {}).get("map", "")
            if target.startswith("sinnoh_unknown_"):
                raise ValueError(f"numbered room now reachable from {key}: {target}")
        intro = [*section(file), file.stem, m["name"]]
        mark = m.get("footpaths", m.get("walkways"))
        visit = visit_info(m)
        if visit:
            title = m.get("facility_room",{}).get("title", m["name"])
            events.append([*intro[:3], title, *visit, "常规地图" if mark else "另列场景", key])
        if not mark:
            if not visit:
                extra.append([*intro, separate_room(file, m, layouts), key])
            continue
        w, h = m["size"]
        bits = zlib.decompress(base64.b64decode(mark, validate=True))
        if len(bits) != (w*h + 7) // 8:
            raise ValueError("bad path mask: " + key)
        count = sum(POPCOUNT[n] for n in bits)
        mouths = m.get("unova_hollows", {})
        holes.extend(map(int, mouths))
        warps = {tuple(i["at"]) for i in m.get("warps", [])}
        entries.append([*intro, w, h, count, len(warps), len(m.get("npcs", [])),
                        len(m.get("objects", [])), len(mouths), key])
        stats[intro[0]] += 1
    if sorted(holes) != list(range(len(read(ROOT / "unova_side_items.json")["grottos"]))):
        raise ValueError("missing or duplicated tree entrances")
    new = sum(row[-2]=="另列场景" for row in events[1:])
    if len(entries)+len(extra)+new-2 != len(files):
        raise ValueError("missing or duplicated locations")
    print("survey", len(entries)-1, "activities", len(events)-1, "new", new,
          "separate", len(extra)-1, "total", len(files), "entrances", len(holes), dict(stats))
    return {"maps.tsv": encode(entries), "activities.tsv": encode(events),
            "other-headers.tsv": encode(extra)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apk", type=Path, help="compare every surveyed data file with the actual APK")
    parser.add_argument("--write", action="store_true", help="regenerate the inventory TSV files")
    args = parser.parse_args()
    if args.apk:
        with ZipFile(args.apk) as apk:
            reports = build(apk)
    else:
        reports = build()
    if args.write:
        FOLDER.mkdir(parents=True, exist_ok=True)
    for name, payload in reports.items():
        target = FOLDER / name
        if args.write:
            target.write_bytes(payload)
        elif not target.exists() or target.read_bytes() != payload:
            raise SystemExit(f"inventory mismatch in {target}, run with --write after reviewing changes")


if __name__ == "__main__":
    main()
