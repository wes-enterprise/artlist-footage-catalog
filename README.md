# artlist-footage-catalog

A static, versioned snapshot of the **Artlist.io stock-footage catalog — the
FULL corpus, 874,291 clips across both id bands** (capture 2026-11-26/27),
packaged for programmatic consumption by AI agents. Every clip carries all
API-exposed fields (title, duration, fps, dimensions, camera, attribute
facets, tags, thumbnail URL) plus derived lanes (resolution class, duration
seconds, orientation, canonical licensing URL) and — for 34% of the corpus —
enrichment fields (filmmaker, story, public HLS preview path, download
formats, VFX/AI flags).

Companion repos: [artlist-bgm-catalog](https://github.com/wes-enterprise/artlist-bgm-catalog)
(music) · [artlist-sfx-catalog](https://github.com/wes-enterprise/artlist-sfx-catalog) (SFX).

- **Consumer guide**: `AGENTS.md` (read this first)
- **Field reference + probe evidence**: `docs/DATA_MANUAL.md`
- **Data**: `data/catalog/footage_slim.json.gz` (79 MB)
- **Integrity check**: `python3 scripts/verify_catalog.py [--cdn]`

**v1.1**: discovered + captured a second id band missed by v1.0
(+410,275 clips, +88%); band-1 re-harvested for true raw fidelity;
enrichment lane joined. E2E audit 11/11, verifier 13/13.

Corpus profile: 4K 88% · 25fps 60% · mean duration 15.2s · 64,191 distinct
tags · 267 distinct cameras · exhaustive census of BOTH verified id bands.
