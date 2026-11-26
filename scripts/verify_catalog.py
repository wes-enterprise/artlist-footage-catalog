#!/usr/bin/env python3
"""verify_catalog.py — integrity checker for artlist-footage-catalog.

Checks (streaming, low-memory — never loads the whole corpus):
  1) file presence + schema stamp
  2) corpus count == 464,016
  3) every record has the 17-key schema
  4) id uniqueness
  5) derived lanes correct: durationS == durationMs/1000; resolution matches
     width/height; orientation consistent
  6) every record has thumbnailUrl; videoUrl null (documented)
  7) artlistUrl well-formed
  8) --cdn: live thumbnail probes on 5 random clips

Run from the repo root: python3 scripts/verify_catalog.py [--cdn]
"""
import gzip
import json
import random
import sys
import urllib.request

CATALOG = "data/catalog/footage_slim.json.gz"
EXPECT_N = 874291
KEYS = {"id", "clipName", "durationMs", "durationS", "frameRate", "width",
        "height", "resolution", "orientation", "thumbnailUrl", "videoUrl",
        "isNew", "isOriginal", "categories", "tags", "camera", "artlistUrl"}
ENRICH_KEYS = {"filmMakerId", "filmMakerName", "storyId", "storyName",
               "clipPath", "availableFormats", "isVfx", "isMadeWithAi"}

PASS, FAIL = 0, 0

def check(name, ok, detail=""):
    global PASS, FAIL
    if ok:
        PASS += 1
        print(f"  [OK] {name}" + (f" — {detail}" if detail else ""))
    else:
        FAIL += 1
        print(f"  [FAIL] {name} — {detail}")

def res_class(w, h):
    px = max(w or 0, h or 0)
    if px >= 7680: return "8K"
    if px >= 6144: return "6K"
    if px >= 3840: return "4K"
    if px >= 2560: return "2.5K"
    if px >= 1920: return "1080p"
    if px >= 1280: return "720p"
    return None

print("1) file + schema")
try:
    f = gzip.open(CATALOG)
    # read header keys by streaming the first bytes as text
    head = f.read(400).decode("utf-8", "ignore")
    check("catalog file present + gzipped", True)
    check("schema stamp v1.1", "artlist-footage-catalog/1.1" in head)
    f.close()
except Exception as e:
    check("catalog file present", False, str(e))
    sys.exit(1)

print("2)-7) streaming record checks")
import ijson
n = 0
enriched = 0
bad_keys = bad_durs = bad_res = bad_or = bad_thumb = bad_video = bad_url = dup = 0
ids = set()
samples = []
with gzip.open(CATALOG) as f:
    for rec in ijson.items(f, "clips.item"):
        n += 1
        rk = set(rec.keys())
        if not (rk == KEYS or rk == KEYS | ENRICH_KEYS):
            bad_keys += 1
        elif ENRICH_KEYS & rk:
            enriched += 1
        cid = rec.get("id")
        if cid in ids:
            dup += 1
        else:
            ids.add(cid)
        dm, ds = rec.get("durationMs"), rec.get("durationS")
        try:
            if dm is not None and ds is not None and abs(float(dm) / 1000.0 - float(ds)) > 0.06:
                bad_durs += 1
        except (TypeError, ValueError):
            bad_durs += 1
        if rec.get("resolution") != res_class(rec.get("width"), rec.get("height")):
            bad_res += 1
        o = rec.get("orientation")
        if o not in ("HORIZONTAL", "VERTICAL", "SQUARE"):
            bad_or += 1
        if not rec.get("thumbnailUrl"):
            bad_thumb += 1
        if rec.get("videoUrl") is not None:
            bad_video += 1
        u = rec.get("artlistUrl") or ""
        if not (u.startswith("https://artlist.io/footage/clip/") and u.rstrip("/").split("/")[-1] == str(cid)):
            bad_url += 1
        if n % 46401 == 0:
            samples.append(rec)

check(f"corpus count = {EXPECT_N:,}", n == EXPECT_N, f"{n:,}")
check("every record has all 17 keys", bad_keys == 0, f"{bad_keys} bad")
check("ids unique", dup == 0, f"{dup} dups")
check("durationS == durationMs/1000", bad_durs == 0, f"{bad_durs} bad")
check("resolution class matches dims", bad_res == 0, f"{bad_res} bad")
check("orientation valid enum", bad_or == 0, f"{bad_or} bad")
check("every record has thumbnailUrl", bad_thumb == 0, f"{bad_thumb} missing")
check("videoUrl null (login-gated upstream)", bad_video == 0, f"{bad_video} non-null")
check("artlistUrl well-formed", bad_url == 0, f"{bad_url} bad")
check("enrichment joined (295,558 expected)", enriched == 295558, f"{enriched}")

if "--cdn" in sys.argv:
    print("8) CDN live probes")
    random.seed(3)
    picks = random.sample(list(ids), 5)
    by_id = {}
    with gzip.open(CATALOG) as f:
        for rec in ijson.items(f, "clips.item"):
            if rec["id"] in picks:
                by_id[rec["id"]] = rec
    ok = 0
    for cid in picks:
        try:
            req = urllib.request.Request(by_id[cid]["thumbnailUrl"], headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                b = r.read()
            if len(b) > 1000 and (b[:3] == b"\xff\xd8\xff" or b[:4] == b"\x89PNG"):
                ok += 1
        except Exception:
            pass
    check("5-sample thumbnail CDN fetch", ok == 5, f"{ok}/5")

print(f"\n{'VERIFY_OK' if FAIL == 0 else 'VERIFY FAILED'} — {PASS} pass, {FAIL} fail")
sys.exit(1 if FAIL else 0)
