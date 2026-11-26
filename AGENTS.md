# AGENTS.md — artlist-footage-catalog usage for consumer agents

> You are an agent that needs stock footage for a video, app, or product.
> This repo is a **read-only data catalog**. Everything you need is in `data/`.
> Read this file top-to-bottom once; after that, `docs/DATA_MANUAL.md` is the reference.

## What this is

A static, versioned snapshot of the **Artlist.io stock-footage catalog — the
FULL corpus, 464,016 clips** (capture 2026-11-26), packaged for programmatic
consumption by AI agents. Companion to `wes-enterprise/artlist-bgm-catalog`
(music) and `wes-enterprise/artlist-sfx-catalog` (sound effects).

One file:

- **`data/catalog/footage_slim.json.gz`** — every clip with all API-exposed
  fields (title, duration, fps, dimensions, camera, attribute facets, tags,
  thumbnail URL) plus our derived lanes (resolution class, duration in
  seconds, orientation, canonical licensing URL).

## The corpus at a glance (all numbers computed from the data)

| lane | distribution |
| --- | --- |
| resolution | 4K 399,770 (86%) · 6K 23,421 · 1080p 18,133 · 8K 16,009 · 2.5K 6,640 · 720p 43 |
| frame rate | 25fps 299,270 (64%) · 24fps 97,629 · 30fps 63,960 · 50/60fps ~2,900 |
| duration | mean 15.6s · 10–20s 210,658 (45%) · 5–10s 119,720 · 20–60s 118,480 · <5s 14,494 · 60s+ 664 |
| orientation | HORIZONTAL 462,833 (99.7%) · VERTICAL 1,183 |
| flags | isOriginal 61,191 · isNew 125 |
| semantics | 79 attribute facets · 48,859 distinct tags · 213 distinct cameras |

Top tags: woman (103,813), man (82,320), drone (61,511), trees (39,217),
sea (38,694), water (34,359), ocean (32,930), city (32,484). Top cameras:
Blackmagic Pocket 4K (50,608), Sony a7S III (34,846), DJI Mavic 2 Pro (24,646).

## Critical data semantics (read before using)

1. **`durationMs` is milliseconds** in the raw API (9833 = 9.8s). Use our
   `durationS` field — it is already divided and rounded.
2. **`videoUrl` is always null** for anonymous API access — the playable
   video path is login-gated at Artlist. Preview/licensing happens at
   `artlistUrl`.
3. **`thumbnailUrl` is public** (artgrid.imgix.net CDN, graded still) —
   verified fetchable for the whole corpus; no special headers needed.
4. **`categories` are flat attribute facets, not a family tree**: things like
   "Real time", "Medium Shot", "Adult", "Day", "Handheld" (79 distinct,
   `parentName` is null on every one). The semantic detail lives in **`tags`**
   (48,859 distinct). Filter facets for shot grammar, tags for subject matter.
5. The **v2 search API has no footage surface at all** — footage lives only
   on the legacy v1 GraphQL endpoint (`clip`, `clips(ids:)`). See
   DATA_MANUAL for the full probe evidence.

## Quickstart recipes

```python
import gzip, json
with gzip.open('data/catalog/footage_slim.json.gz') as f:
    catalog = json.load(f)
clips = catalog['clips']
by_id = {c['id']: c for c in clips}

# 1) drone 4K nature shots, 10s+
drone_nature = [c for c in clips
                if 'drone' in c['tags'] and 'mountains' in c['tags']
                and c['resolution'] == '4K' and (c['durationS'] or 0) >= 10]

# 2) slow-motion people close-ups (facet + tag combo)
slowmo = [c for c in clips
          if 'Slow' in [f['name'] for f in c['categories']]
          and 'woman' in c['tags']]

# 3) 8K establishing shots by camera
red8k = [c for c in clips if c['resolution'] == '8K' and 'RED' in (c['camera'] or '')]

# 4) everything shot on a specific camera
komodo = [c for c in clips if c['camera'] == 'RED KOMODO 6K']

# 5) vertical clips for social/reels formats
vertical = [c for c in clips if c['orientation'] == 'VERTICAL']  # 1,183 clips
```

`scripts/verify_catalog.py` re-validates everything (counts, schema, join
integrity, live CDN thumbnail probes) — run it after cloning.

## Access rules

1. **Thumbnails** (`thumbnailUrl`): public imgix CDN. Fetch freely for
   research/selection; don't hotlink in production UIs without mirroring.
2. **Videos**: not anonymously accessible. `artlistUrl`
   (`https://artlist.io/footage/clip/<slug>/<id>`) is the canonical page for
   preview + licensing.
3. The URLs belong to Artlist's CDN; stable as captured but not ours to serve.

## Metadata honesty (what we DON'T have)

- **No playable video URLs** — login-gated upstream (verified: `videoUrl` is
  null on every one of 464,016 clips at anonymous access).
- **No artist/contributor field** on the Clip type (unlike music's SongV2) —
  only `camera` (capture device).
- **No location/geo, no upload date, no view/download counts** — the v1 Clip
  type exposes none of these (full bruteforce evidence in DATA_MANUAL).
- **No similar-clips lane in v1.0** — the API's `similarClips` (50 neighbors
  each) only answers on single-clip queries (N+1 guard), so harvesting it for
  the whole corpus takes ~4.4h of API calls; documented as a future lane.
- **Coverage vs live site**: capture 2026-11-26; Artlist adds clips
  continuously. Our census was exhaustive over the id space [16553, 767000)
  — every id outside it verified empty, every id inside it captured.

## Repo layout

```
data/catalog/footage_slim.json.gz  # FULL corpus: 464,016 clips, all fields
docs/DATA_MANUAL.md                # full field reference + probe evidence
scripts/verify_catalog.py          # integrity checker
AGENTS.md                          # this file
```

## Changelog

- **v1.0 (2026-11-26)** — initial release: exhaustive id census over the
  verified id space; full 464,016-clip corpus with all 17 API fields +
  categories/tags/camera; derived lanes (resolution/durationS/orientation);
  E2E audit 11/11 (exact census equality, 100-clip live field diff 0
  mismatches, thumbnail CDN verified).

## Updates

Capture lineage: v1 GraphQL census + harvest 2026-11-26
(`scripts/census_footage.py`, `scripts/harvest_footage.py` in the source
workspace). To refresh: re-run the census (id space re-verified first), then
the harvest (resumable, NDJSON checkpointing, ~8 min for 464k warm).
