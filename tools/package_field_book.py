#!/usr/bin/env python3
"""Build the offline 4.70 map comparison from verified game captures.

Input order is immutable. A 4.69 record that became playable in 4.70
keeps its number. No credentials, save data or executable game files.
"""
import argparse
import base64
from collections import Counter
import csv
import json
from pathlib import Path
import re
import subprocess

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "doc" / "field-audit"
VERSION = BOOK / "4.70"
REVIEW = VERSION / "review.tsv"
BASELINE = "fafe684a995021fc121cad89b007fd99c83385cf"
HEADERS = "序号 地区 场景 地图编号 名称 去向 旧版观察 变化字段 全景差异 视野差异 进入方式或原因 数据文件".split()
LAYERS = ("beforeFull", "afterFull", "beforeView", "afterView")


def tsv(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def catalog(version, part):
    return {r["数据文件"]: r for r in tsv(BOOK/version/(part+".tsv"))}


def old_data(paths):
    with subprocess.Popen(["git", "cat-file", "--batch"], cwd=ROOT,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        for path in paths:
            proc.stdin.write((BASELINE+":"+path+"\n").encode())
            proc.stdin.flush()
            fields = proc.stdout.readline().split()
            if len(fields) != 3 or fields[1] != b"blob":
                raise ValueError("Missing 4.69 file " + path)
            yield json.loads(proc.stdout.read(int(fields[2])))
            if proc.stdout.read(1) != b"\n":
                raise ValueError("Invalid git batch")
        proc.stdin.close()


def locations(data):
    def coords(rows):
        return [v["at"][:2] for v in rows if len(v.get("at", [])) >= 2]

    # Ledge take-offs and self-transfers are terrain, not a door out.
    return [data["spawn"][:2], coords(w for w in data.get("warps", [])
            if w.get("to", {}).get("map") != data.get("id") and
            not str(w.get("source_warp", "")).startswith("ledge_")),
            coords(data.get("npcs", []))]


def labels(changes):
    groups = {"地图绘制": {"hoenn_art"}, "地形": {"physics", "size", "collision", "platinum_cycling"},
              "出入口": {"warps", "spawn"}, "人物": {"npcs"},
              "交互": {"objects", "coord_events"},
              "步行路线": {"street_plan", "pedestrian_routes", "footpaths"},
              "活动": {"facility_room", "excavation_zones", "platinum_technical", "unova_technical"}}
    cats = []
    for title, keys in groups.items():
        if changes.intersection(keys):
            cats.append(title)
    if changes.difference(*groups.values()):
        cats.append("场景参数")
    return cats


def records(frames, notes):
    ordinary = catalog("4.70", "maps")
    backstage = catalog("4.70", "other-headers")
    events = catalog("4.70", "activities")
    original = {**catalog("4.69", "maps"), **catalog("4.69", "other-headers")}
    extra = set(events).difference(ordinary)
    if set(original) != set(ordinary) | set(backstage) | extra or set(backstage).intersection(events):
        raise ValueError("Catalog membership changed unexpectedly")
    if (len(original), len(extra), len(backstage)) != (2411, 40, 208):
        raise ValueError("Missing map or activity")
    ids = {str(n) for n in range(1, 1+len(original))}
    if set(notes) != ids or set(frames) != ids:
        raise ValueError("Incomplete 4.69 notes or pictures")
    rows, review = [], []
    for n, (path, before) in enumerate(zip(original, old_data(original)), 1):
        after = json.loads((ROOT/path).read_text())
        label = ordinary.get(path) or events.get(path) or backstage[path]
        mode = 2 if path in backstage else 1 if path in extra else 0
        state = ("主清单", "新增活动场景", "未开放")[mode]
        event = events.get(path, {})
        entry = event.get("进入方式") or label.get("未计入的原因", "")
        note = notes[str(n)].strip()
        if not note:
            raise ValueError("Missing observation "+str(n))
        diffs = {k for k in set(before) | set(after) if before.get(k) != after.get(k)}
        pics = frames[str(n)]
        images = [pics[k] for k in LAYERS]
        full, view = (images[i][0] != images[i+1][0] for i in (0, 2))
        for data, (_, w, h) in zip((before, after), images):
            sx, sy = data["size"]
            if w != 16*sx or h < 16*sy:
                raise ValueError((n, w, h, data["size"]))
        area, scene, mid, name = (label[k] for k in HEADERS[1:5])
        review.append((n, area, scene, mid, name, state, note, ",".join(sorted(diffs)) or "无",
                       "有" if full else "无", "有" if view else "无", entry or "—", path))
        rows.append(dict(n=n, area=area, scene=scene, mid=mid, name=name, group=mode, note=note,
                         entry=entry, event=event.get("活动", ""), changes=labels(diffs),
                         dims=[before["size"], after["size"]], cells=[locations(before), locations(after)],
                         images=images, delta=(1 if full else 0)+(2 if view else 0)))
    return rows, review


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def occupied(folder, layer):
    """Measure only blank margins. The original uncropped frames stay embedded."""
    digest, w, h = layer
    if w*h > 8_000_000:
        return (0, 0, w, h)
    with Image.open(folder/(digest+".webp")) as source:
        image = source.convert("RGB")
    edge = Counter(image.getpixel(q) for q in ((0,0),(0,h-1),(w-1,0),(w-1,h-1)))
    color, votes = edge.most_common(1)[0]
    if votes < 2 or max(color)>90:
        return (0,0,w,h)
    return ImageChops.difference(image,Image.new("RGB",image.size,color)).getbbox() or (0,0,w,h)


def viewport(folder, images):
    # Both shots share a tile origin. Some new rooflines extend north of it.
    height = max(images[0][2], images[1][2])
    boxes=[]
    for layer in images[:2]:
        x,y,r,b=occupied(folder,layer)
        delta = height - layer[2]
        boxes.append((x,y+delta,r,b+delta))
    a,b=boxes
    def pad(rect):
        left,top,right,bottom = rect
        return [max(0,left-8),max(0,top-8),
                min(max(images[0][1],images[1][1]),right+8),min(height,bottom+8)]
    common=pad((min(a[0],b[0]), min(a[1],b[1]), max(a[2],b[2]), max(a[3],b[3])))
    # Side-by-side and wipe stay aligned. A single image can trim its own
    # empty margins even if a room in the earlier release filled more cells.
    return [common,pad(a),pad(b)]


def bundle(folder, target, rows):
    prefix, tail = (VERSION/"compare.html").read_text().split("<!-- DATA -->")
    names, packed = {}, []
    for row in rows:
        images = []
        for digest, width, height in row["images"]:
            if not re.fullmatch("[0-9a-f]{64}", digest):
                raise ValueError("Bad digest")
            images.append([names.setdefault(digest, len(names)), width, height])
        packed.append({**row, "images": images, "clip":viewport(folder, row["images"])})
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.resolve() == (VERSION/"compare.html").resolve():
        raise ValueError("Use a separate output file")
    temporary = target.with_suffix(".html.part")
    with temporary.open("wb") as out:
        out.write(prefix.encode())
        out.write(('<script id="catalog" type="application/json">'+encode(packed)+'</script>\n').encode())
        for digest, i in names.items():
            data = (folder/(digest+".webp")).read_bytes()
            if data[:4] != b"RIFF" or data[8:12] != b"WEBP":
                raise ValueError(digest)
            out.write(f'<script id="p{i}" type="application/octet-stream">'.encode())
            out.write(base64.b64encode(data))
            out.write(b"</script>\n")
        out.write(tail.encode())
    temporary.replace(target)
    print("offline", len(rows), "entries", len(names), "unique frames", target.stat().st_size, "bytes")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="pack_field_frames.py output")
    parser.add_argument("--html", type=Path)
    parser.add_argument("--notes", type=Path, help="original observations keyed by capture number")
    parser.add_argument("--sample", help="comma-separated preview IDs, only filters the HTML")
    args = parser.parse_args()
    frames = json.loads((args.cache/"frames.json").read_text())
    if args.notes:
        notes = json.loads(args.notes.read_text())
    else:
        notes = {r["序号"]:r["旧版观察"] for r in tsv(REVIEW)}
    rows, review = records(frames, notes)
    if args.notes:
        with REVIEW.open("w", newline="", encoding="utf-8") as out:
            writer = csv.writer(out, delimiter="\t", lineterminator="\n")
            writer.writerow(HEADERS)
            writer.writerows(review)
    else:
        saved = tsv(REVIEW)
        if len(saved) != len(review) or any([d[k] for k in HEADERS] != list(map(str, row))
                                             for d, row in zip(saved, review)):
            raise ValueError("Field comparison no longer matches the release")
    print("by group/delta/json", Counter((r["group"],r["delta"],bool(r["changes"])) for r in rows))
    print("json",sum(bool(r["changes"]) for r in rows),"images",sum(bool(r["delta"]) for r in rows))
    if args.html:
        if args.sample:
            selected = set(map(int, args.sample.split(",")))
            rows = [r for r in rows if r["n"] in selected]
        if not rows:
            raise ValueError("No entries")
        bundle(args.cache, args.html, rows)


if __name__ == "__main__":
    main()
