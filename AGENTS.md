# AGENTS.md — artlist-footage-catalog usage for consumer agents

> You are an agent that needs stock footage for a video, app, or product.
> This repo is a **read-only data catalog**. Everything you need is in `data/`.
> Read this file top-to-bottom once; after that, `docs/DATA_MANUAL.md` is the reference.

## What this is

A static, versioned snapshot of the **Artlist.io stock-footage catalog — the
FULL corpus, 874,291 clips across both id bands** (capture 2026-11-26/27),
packaged for programmatic consumption by AI agents. Companion to
`wes-enterprise/artlist-bgm-catalog` (music) and
`wes-enterprise/artlist-sfx-catalog` (sound effects).

One file:

- **`data/catalog/footage_slim.json.gz`** — every clip with all API-exposed
  fields (title, duration, fps, dimensions, camera, attribute facets, tags,
  thumbnail URL) plus derived lanes (resolution class, duration seconds,
  orientation, canonical licensing URL) and, for 295,558 clips (34%),
  enrichment fields (filmmaker, story, HLS preview path, download formats,
  VFX/AI flags) captured 2026-11-21.

## v1.1 (this release) — what changed vs v1.0

v1.0 claimed an exhaustive census of id space [16553, 767000). **That was
incomplete**: a similarClips response referenced id 6,465,214, which led to
the discovery of a **second, entirely separate id band [6,000,000,
6,645,116]** holding 410,275 more clips. v1.1 is the true full corpus:
874,291 clips, re-verified end-to-end (exact census equality, 100-clip live
field diff with 0 mismatches). The id space outside the two bands was
verified empty by 2% random sampling to 25M and 0.5% to 100M.

## The corpus at a glance (all numbers computed from the data)

| lane | distribution |
| --- | --- |
| resolution | 4K 769,167 (88%) · 6K 35,871 · 1080p 32,515 · 8K 28,899 · 2.5K 7,702 · 720p+below 137 |
| frame rate | 25fps 521,155 (60%) · 24fps 213,356 · 30fps 134,543 · 50/60fps ~3,900 |
| duration | mean 15.2s · 10–20s 404,398 (46%) · 5–10s 233,152 · 20–60s 211,566 · <5s 24,511 · 60s+ 664 |
| orientation | HORIZONTAL 846,866 (97%) · VERTICAL 26,942 · SQUARE 483 (band2 enum) |
| flags | isOriginal 67,512 · isNew 8,172 · isVfx 1,188 · isMadeWithAi 770 (enriched subset) |
| semantics | 80 attribute facets · 64,191 distinct tags · 267 distinct cameras |
| enrichment | 295,558 clips (34%) carry filmmaker/story/preview/formats (as of 2026-11-21) |

Top tags: woman (171,897), man (131,569), drone (117,305), sea (65,259),
city (59,037). Top cameras: Sony a7S III (79,672), Blackmagic Pocket 4K
(72,728), BMPCC 6K Pro (39,392), CGI/Animation (32,602).

## Critical data semantics (read before using)

1. **`durationMs` is milliseconds** in the raw API (9833 = 9.8s; band-2
   JSON-encodes it as a string — normalized to int in this catalog). Use our
   `durationS` field.
2. **`videoUrl` is always null** for anonymous API access — the playable
   video path is login-gated. Preview/licensing happens at `artlistUrl`.
   For 295,558 clips, the enrichment lane's `clipPath` is a public HLS
   m3u8 preview (cms-public-artifacts.artlist.io).
3. **`thumbnailUrl` is public** (artgrid.imgix.net CDN) — verified
   fetchable; no special headers needed.
4. **`categories` are flat attribute facets, not a family tree** (80
   distinct, `parentName` null). Semantic detail lives in **`tags`**
   (64,191 distinct). Filter facets for shot grammar, tags for subject.
5. **Footage lives only on the legacy v1 GraphQL endpoint** — the v2 API
   (which powers music/SFX) has no footage surface at all.
6. **Enrichment fields are point-in-time vintage (2026-11-21)**: present on
   295,558 clips, null on the rest; 13 ids from that capture have since been
   deleted upstream.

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

# 2) clips by a specific filmmaker (enriched subset)
by_fm = [c for c in clips if c.get('filmMakerName') == 'Ami Bornstein']

# 3) everything with a public HLS preview path
previewable = [c for c in clips if c.get('clipPath')]

# 4) vertical + square clips for social formats
vertical = [c for c in clips if c['orientation'] in ('VERTICAL', 'SQUARE')]

# 5) VFX / AI-generated clips (rare flags)
vfx = [c for c in clips if c.get('isVfx')]
ai = [c for c in clips if c.get('isMadeWithAi')]
```

`scripts/verify_catalog.py [--cdn]` re-validates everything (counts, schema,
join integrity, live CDN thumbnail probes) — run it after cloning.

## Access rules

1. **Thumbnails** (`thumbnailUrl`): public imgix CDN. Fetch freely for
   research/selection; don't hotlink in production UIs without mirroring.
2. **HLS previews** (`clipPath`): public m3u8 playlists on
   cms-public-artifacts.artlist.io (same artifact host as the SFX waveforms).
3. **Videos**: not anonymously accessible. `artlistUrl`
   (`https://artlist.io/footage/clip/<slug>/<id>`) is the canonical page for
   preview + licensing.
4. The URLs belong to Artlist's CDN; stable as captured but not ours to serve.

## Metadata honesty (what we DON'T have)

- **No playable video URLs** — login-gated upstream (verified null on every
  clip at anonymous access).
- **No artist/contributor field on the v1 Clip type** — the filmmaker lane
  exists only for the 34% enriched subset (from the 2026-11-21 capture).
- **No location/geo, no upload date, no view/download counts** — the v1 Clip
  type exposes none of these (full bruteforce evidence in DATA_MANUAL).
- **No similar-clips lane** — the API's `similarClips` (50 neighbors each)
  only answers single-clip queries (N+1 guard); harvesting for the whole
  corpus takes ~8h at the observed rate. Documented as a future lane.
- **Coverage vs live site**: capture 2026-11-26/27 across BOTH verified id
  bands [16553, 767000) and [6000000, 6645116]; outside them verified empty
  by sampling (2% to 25M, 0.5% to 100M). Artlist adds clips continuously.

## Repo layout

```
data/catalog/footage_slim.json.gz  # FULL corpus: 874,291 clips, all fields
docs/DATA_MANUAL.md                # full field reference + probe evidence
scripts/verify_catalog.py          # integrity checker
AGENTS.md                          # this file
```

## Changelog

- **v1.1 (2026-11-27)** — second id band discovered and captured: +410,275
  clips (total 874,291, +88%); band-1 re-harvested fresh for true raw
  fidelity (v1.0's slim had dropped tag/category ids); enrichment lane
  joined (filmmaker/story/clipPath/formats/vfx/ai for 295,558 clips);
  orientation enum extended with SQUARE (live-verified); E2E audit 11/11 +
  verifier 13/13.
- **v1.0 (2026-11-26)** — initial release: 464,016 clips (single band),
  all 17 API fields + derived lanes; E2E audit 11/11.

## Updates

Capture lineage: v1 GraphQL census + harvest 2026-11-26/27 (both bands);
enrichment capture 2026-11-21. Source scripts live in the build workspace
(`scripts/census_footage.py`, `scripts/census_band2.py`,
`scripts/harvest_footage*.py`, `scripts/merge_v11_stream.py`). To refresh:
re-verify band edges (they grow at the top), re-run censuses, then harvests
(resumable, NDJSON checkpointing).
