#!/usr/bin/env python3
"""Index two capture_field_book.gd runs. Store each distinct frame losslessly once."""
import argparse
import concurrent.futures
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageChops

BASE = Path(__file__).resolve().parents[1] / "doc/field-audit/4.69"


def count():
    return sum(len((BASE / name).read_text().splitlines()) - 1
               for name in ("maps.tsv","other-headers.tsv"))


def encode(config):
    path, target = config
    with Image.open(path) as picture:
        base = picture.convert("RGB")
    if not target.exists():
        base.save(target.with_suffix(".tmp"),"WEBP",lossless=True,method=2)
        target.with_suffix(".tmp").replace(target)
    decoded = Image.open(io.BytesIO(target.read_bytes())).convert("RGB")
    if base.size != decoded.size or ImageChops.difference(base,decoded).getbbox():
        raise RuntimeError("Pixel mismatch for " + str(path))
    return target.stat().st_size


def assemble(before, after, cache, concurrency):
    records = {}
    tasks = {}
    cache.mkdir(exist_ok=True,parents=True)
    for serial in range(1,count()+1):
        batch = {}
        for tag,folder in (("before",before),("after",after)):
            for view, suffix in (("Full",""),("View","-view")):
                src = folder / ("%04d%s.png" % (serial,suffix))
                digest = hashlib.sha256(src.read_bytes()).hexdigest()
                target = cache/(digest+".webp")
                if digest not in tasks:
                    tasks[digest]=(src,target)
                with Image.open(src) as im:
                    if suffix and im.size!=(480,320):
                        raise ValueError("Invalid player viewport: " + str(src))
                    batch[tag+view]=[digest, *im.size]
        records[str(serial)] = batch
    print("Entries",len(records),"unique images",len(tasks),flush=True)
    total = 0
    # Leave room for the renderer or an editor. Large fields are decoded
    # individually instead of decoding multiple 7680px sheets together.
    regular, large = [], []
    for job in tasks.values():
        with Image.open(job[0]) as src:
            (large if src.width*src.height>5000000 else regular).append(job)
    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
        for i,size in enumerate(pool.map(encode,regular),1):
            total+=size
            if i%400==0:
                print(i,len(regular),total,flush=True)
    for job in large:
        total+=encode(job)
    (cache/"frames.json").write_text(json.dumps(records,separators=(",",":")))
    print("Verified",len(records)*4,"frames in",total,"bytes",flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for label in ("before","after","cache"):
        p.add_argument(label,type=Path)
    p.add_argument("--jobs",type=int,default=2)
    a=p.parse_args()
    assemble(a.before,a.after,a.cache,a.jobs)
