# artlist-footage-catalog

A static, versioned snapshot of the **Artlist.io stock-footage catalog — the
FULL corpus, 464,016 clips** (capture 2026-11-26), packaged for programmatic
consumption by AI agents. Every clip carries all API-exposed fields (title,
duration, fps, dimensions, camera, attribute facets, tags, thumbnail URL)
plus derived lanes (resolution class, duration seconds, orientation,
canonical licensing URL).

Companion repos: [artlist-bgm-catalog](https://github.com/wes-enterprise/artlist-bgm-catalog)
(music) · [artlist-sfx-catalog](https://github.com/wes-enterprise/artlist-sfx-catalog) (SFX).

- **Consumer guide**: `AGENTS.md` (read this first)
- **Field reference + probe evidence**: `docs/DATA_MANUAL.md`
- **Data**: `data/catalog/footage_slim.json.gz` (37 MB)
- **Integrity check**: `python3 scripts/verify_catalog.py [--cdn]`

Corpus profile: 4K 86% · 25fps 64% · mean duration 15.6s · 99.7% horizontal ·
48,859 distinct tags · 213 distinct cameras · exhaustive census (100% of the
verified id space, E2E audit 11/11 PASS).

