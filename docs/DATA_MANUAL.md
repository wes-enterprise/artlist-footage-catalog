# DATA_MANUAL — artlist-footage-catalog field reference & probe evidence

Generated 2026-11-27 (v1.1). Every number in this document was printed by
code run against the live API or the captured corpus — nothing is typed
from memory.

## 1. Where the data comes from

Artlist.io's public GraphQL API has two versions:

- **v2** (`https://search-api.artlist.io/v2/graphql`) — powers music
  (`songList`) and SFX (`sfxList`). **It has NO footage surface**: probed
  `footageList`, `footage`, `videoList`, `clipList`, `videoById`,
  `footageSearch`, `stockFootage`, `mediaList`, … (~40 candidates) — all
  `Cannot query field`.
- **v1** (`https://search-api.artlist.io/v1/graphql`) — the legacy endpoint.
  Footage lives here. Query fields found: `songList`, `songs`, `sfxList`,
  `collections`, `clip`, `clips`, `clipList`.

Introspection is disabled (`GraphQL introspection is not allowed by Apollo
Server`), so the schema was mapped by validation-error analysis: unknown
fields produce `Cannot query field "X" on type "Y"`, wrong args produce
`Unknown argument`, wrong enum values produce `Value "X" does not exist in
"EnumName" enum` — each error names the type it failed on.

## 2. The footage surfaces (v1)

| surface | signature | notes |
| --- | --- | --- |
| `clip` | `clip(id: Int!): Clip` | single clip by id; the ONLY surface that allows `similarClips` |
| `clips` | `clips(ids: [Int!]!): [Clip!]!` | batch lookup, returns only existing ids; **1000 ids/call max** (2000 = Internal server error); this is what made the exhaustive census possible |
| `clipList` | `clipList(page: Int, categoryIds: String, orientation: ClipOrientation): ClipListResponse` | subfields unresolvable — 714 edit-distance probe variants + 60 dictionary candidates all `Cannot query field`, no `Did you mean` suggestions emitted; likely dead/internal |
| `collections` | `collections: FootageCollectionsResponse` | returns `id` only; not useful |

`ClipOrientation` enum: `HORIZONTAL`, `VERTICAL`, and — discovered in v1.1
from band-2 data — `SQUARE` (LANDSCAPE/PORTRAIT/ALL rejected). Note: the
API's own SQUARE classification is not strictly geometric (e.g. clip
6,163,683 is 2048×1556); we store the enum as reported.

## 3. The Clip type — complete field map

Found by bruteforce (150+ candidates tested; only these exist):

| field | type | value shape (from 874,291 records) |
| --- | --- | --- |
| `id` | Int | band1 [16553, 767000), band2 [6000044, 6645115] |
| `clipName` | String | 782,713 comma-list style, 81,199 sentence style, 10,379 Title Case |
| `duration` | Int | milliseconds (identical to durationTime) |
| `durationTime` | Int* | milliseconds — 9833 = 9.8s; mean 15.2s. *Band-2 JSON-encodes it as a STRING; normalized to int in the catalog |
| `frameRate` | Float | 25.0 (60%), 24.0 (24%), 30.0 (15%), 51/59/60/48/18/12/5 rare |
| `width` / `height` | Int | pixel dims; max(w,h) drives resolution class |
| `thumbnail` | String | **null on every record** |
| `thumbnailUrl` | String | public imgix CDN graded still; present on 874,291/874,291 |
| `videoUrl` | String | **null on every record** (anonymous access; login-gated upstream) |
| `isNew` | Boolean | true on 8,172 clips |
| `isOriginal` | Boolean | true on 67,512 clips |
| `orientation` | ClipOrientation | HORIZONTAL 846,866 / VERTICAL 26,942 / SQUARE 483 |
| `categories` | [ClipCategory] | flat facets `{id, name, parentName}`; parentName null on all — 80 distinct, top: "4K+" 267,604, "Day" 235,926, "Exterior" 226,341, "Raw & Log" 213,360 |
| `tags` | [ClipTag] | `{id, name}`; 64,191 distinct; top: woman 171,897, man 131,569, drone 117,305 |
| `camera` | Camera | `{id, name}`; 267 distinct; top: Sony a7S III 79,672, BMPCC 4K 72,728, CGI/Animation 32,602 |
| `similarClips` | [Clip!]! | 50 neighbors per clip; **single-item queries only** (N+1 guard: "Calling clips:Clip.similarClips for multiple response items is not allowed because it generates N + 1 calls") |

Fields probed and confirmed ABSENT on Clip: `artistId artistName albumId
albumName nameForURL slug description codec format fileSize bitrate
previewUrl posterUrl downloadUrl views downloads likes popularity createdAt
publishedAt keywords genres moods motion speed loop loopable slowMotion
license packId collectionId model location country season weather
timeOfDay shotType cameraMovement resolution url name title status` and
~60 more.

## 4. The census (why this corpus is complete — v1.1 corrected)

v1.0 enumerated only band 1. The v1.1 census story, with evidence:

1. **The tell**: a `similarClips` response referenced id 6,465,214 — far
   above band 1's ceiling of 767,000. Live probe confirmed it exists.
2. **Coarse scan**: 46,000 random ids across [767k, 10M) found hits ONLY in
   100k-buckets 6000k–6600k (2,080 hits total).
3. **Boundary refinement**: left edge exactly 6,000,000 ([5995000, 6000000)
   step-2 empty; [6000000, 6000045+] dense 95%); right edge tapers to the
   last existing id 6,645,115 ([6645116, 6665000) empty at step-2).
4. **No other bands**: 105,000 random ids across [767k, 6M) → zero hits;
   46,000 random ids across [767k, 25M) → only the 6M band; 300 random ids
   across [25M, 100M) → zero.
5. **Exhaustive sweep**: every id in [6000000, 6645117) probed in batches
   of 1000 → **410,275 band-2 clips**, 0 batches lost.
6. **Total corpus: 874,291** = 464,016 (band 1) + 410,275 (band 2), 100%
   captured with all fields, exact census equality verified.

Band-2 density profile: ~95% at 6.00–6.01M, ~90% at 6.5M, ~45% at
6.4–6.65M, 0 at ≥6.68M.

## 5. Enrichment lane (2026-11-21 capture)

A pre-catalog browser-build round (2026-11-21) captured 295,571 clips from
an artgrid-side surface with a richer field set. 295,558 of those join onto
the live corpus by id (100.0%); 13 ids have since been deleted upstream
(live-verified absent).

Joined fields (present on 295,558 clips = 34% of corpus; null elsewhere;
point-in-time vintage 2026-11-21):

| field | coverage in enriched | notes |
| --- | --- | --- |
| `filmMakerId` / `filmMakerName` | 100% | contributing filmmaker (e.g. "Ami Bornstein") |
| `storyId` / `storyName` | 100% | story/collection grouping (e.g. "After the Rain") |
| `clipPath` | 100% | public HLS m3u8 preview on cms-public-artifacts.artlist.io |
| `availableFormats` | 100% | download format ids: hd_preview, hd_graded, hq_graded (4K ProRes), hq_not_graded (4K MP4), … |
| `isVfx` | true on 1,188 (0.40%) | VFX clip flag |
| `isMadeWithAi` | true on 770 (0.26%) | AI-generated flag |

## 6. Derived lanes (ours, not the API's)

- `durationS` = durationMs / 1000 (upstream is ms; band-2 strings normalized)
- `resolution` = 8K (≥7680) / 6K (≥6144) / 4K (≥3840) / 2.5K (≥2560) /
  1080p (≥1920) / 720p (≥1280) on max(width, height)
- `artlistUrl` = `https://artlist.io/footage/clip/<slugified-name>/<id>`

## 7. E2E audit (2026-11-27, 11/11 PASS)

1. stored ids == census ids, exact set equality (874,291)
2. 100-clip random live re-fetch: 0 field mismatches (all fields + nested)
3. duration ms→s plausible on 500-sample (0 bad)
4. resolution computable on 500-sample (0 bad)
5. orientation consistent with dims (0 bad)
6. stats corpus == census
7. every clip has public thumbnailUrl (0 missing)
8. 10-sample thumbnail CDN fetch: 10/10 valid JPEG
9. videoUrl null anonymously: 50/50 confirmed
10.–11. schema/URL pattern checks

Independent verifier: 13/13 VERIFY_OK (incl. enrichment join count and
5 live CDN probes with `--cdn`).

## 8. Known gaps / future lanes

- `similarClips` (50 neighbors per clip): single-item queries only;
  at ~29.5 single-item calls/s the full 874k corpus would take ~8h.
- Enrichment fields cover 34% (the 2026-11-21 capture scope); the source
  surface of that capture predates this repo and its exact endpoint was not
  re-located (its host pattern matches artgrid.io, whose search-api DNS
  does not resolve from this sandbox).
- No historical versions: snapshot 2026-11-26/27 (enrichment 2026-11-21).
- 2 clips with empty categories (upstream gap); 13 enrichment-era ids
  deleted upstream since capture.
