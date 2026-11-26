# DATA_MANUAL — artlist-footage-catalog field reference & probe evidence

Generated 2026-11-26. Every number in this document was printed by code run
against the live API or the captured corpus — nothing is typed from memory.

## 1. Where the data comes from

Artlist.io's public GraphQL API has two versions:

- **v2** (`https://search-api.artlist.io/v2/graphql`) — this is what powers
  music (`songList`) and SFX (`sfxList`). **It has NO footage surface**:
  probed `footageList`, `footage`, `videoList`, `clipList`, `videoById`,
  `footageSearch`, `stockFootage`, `mediaList`, `searchFootage`, … (~40
  candidates) — all `Cannot query field`. The only v2 Query fields that
  exist: `songList`, `songs`, `sfxList`, `collections`.
- **v1** (`https://search-api.artlist.io/v1/graphql`) — the legacy endpoint.
  Footage lives here. Query fields found: `songList`, `songs`, `sfxList`,
  `collections`, `clip`, `clips`, `clipList`, `clipList`'s friends.

Introspection is disabled (`GraphQL introspection is not allowed by Apollo
Server`), so the schema was mapped by validation-error analysis: unknown
fields produce `Cannot query field "X" on type "Y"`, wrong args produce
`Unknown argument`, wrong enum values produce `Value "X" does not exist in
"EnumName" enum` — each error names the type it failed on, which is how the
type graph below was reconstructed.

## 2. The footage surfaces (v1)

| surface | signature | notes |
| --- | --- | --- |
| `clip` | `clip(id: Int!): Clip` | single clip by id; the ONLY surface that allows `similarClips` |
| `clips` | `clips(ids: [Int!]!): [Clip!]!` | batch lookup, returns only existing ids; ~200 ids/call is safe; this is what made the exhaustive census possible (3,753 batches, 0 rate-limit losses) |
| `clipList` | `clipList(page: Int, categoryIds: String, orientation: ClipOrientation): ClipListResponse` | subfields unresolvable — 714 edit-distance probe variants + 60 dictionary candidates all `Cannot query field`, no `Did you mean` suggestions emitted; likely dead/internal |
| `collections` | `collections: FootageCollectionsResponse` | returns `id` only; no other subfield found; not useful |

`ClipOrientation` enum values: `HORIZONTAL`, `VERTICAL` (probed; LANDSCAPE/
PORTRAIT/ALL rejected with "does not exist").

## 3. The Clip type — complete field map

Found by bruteforce (150+ candidates tested; only these exist):

| field | type | value shape (from 464,016 records) |
| --- | --- | --- |
| `id` | Int | 16553..766999; every value in the census |
| `clipName` | String | human title; 372,438 comma-list style ("Ridge, Waterfalls, Rocky, Moss"), 81,199 sentence style, 10,379 Title Case |
| `duration` | Int | milliseconds (identical to durationTime in every record) |
| `durationTime` | Int | milliseconds — 9833 = 9.8s; mean 15.6s |
| `frameRate` | Float | 25.0 (64%), 24.0 (21%), 30.0 (14%), 51/59/60/48/18/12/5 rare |
| `width` / `height` | Int | pixel dims; max(w,h) drives resolution class |
| `thumbnail` | String | **null on every record** (path-style, unused upstream) |
| `thumbnailUrl` | String | public imgix CDN graded still (artgrid.imgix.net); present on 464,016/464,016 |
| `videoUrl` | String | **null on every record** (anonymous access; login-gated upstream) |
| `isNew` | Boolean | true on 125 clips |
| `isOriginal` | Boolean | true on 61,191 clips (Artlist Originals) |
| `orientation` | ClipOrientation | HORIZONTAL 462,833 / VERTICAL 1,183 |
| `categories` | [ClipCategory] | flat facets `{id, name, parentName}`; parentName is **null on all** — 79 distinct names, top: "4K+" 431,523, "Raw & Log" 300,011, "Day" 264,135, "Handheld" 244,097, "Exterior" 233,936, "Slow" 229,992, "Adult" 227,204 |
| `tags` | [ClipTag] | `{id, name}`; 48,859 distinct; top: woman 103,813, man 82,320, drone 61,511 |
| `camera` | Camera | `{id, name}`; 213 distinct; top: Blackmagic Pocket Cinema Camera 4K 50,608, Sony a7S III 34,846, DJI Mavic 2 Pro 24,646 |
| `similarClips` | [Clip!]! | 50 neighbors per clip; **single-item queries only** — the API rejects it inside batch responses: "Calling clips:Clip.similarClips for multiple response items is not allowed because it generates N + 1 calls" |

Fields probed and confirmed ABSENT on Clip: `artistId artistName albumId
albumName nameForURL slug description codec format fileSize bitrate
previewUrl posterUrl downloadUrl views downloads likes popularity createdAt
publishedAt keywords genres moods motion speed loop loopable slowMotion
license packId collectionId model location country season weather
timeOfDay shotType cameraMovement resolution url name title status
sitePlayableFilePath waveSurferFilePath` and ~60 more (see probe scripts).

## 4. The census (why this corpus is complete)

The v1 API exposes no "list all clips" pagination that works, but it does
expose `clips(ids:)`. The id space was mapped first:

- Random-block density probes: 0/50 below id 10,000; 27–39/50 across
  10,000–800,000; 0/50 at 800,000+.
- Boundary refinement: lowest existing id **16553**, highest **<767,000**
  (block scans: 766,000–766,100 has 98/100; 767,000+ empty).
- Exhaustive sweep: every id in [16553, 767000) probed in batches of 200
  (3,753 batches, 449s, zero batches lost to rate-limiting).
- Result: **464,016 existing clips** — this is the census floor AND the
  corpus, because the full-field harvest then captured every one of them
  (100.0%).

## 5. Derived lanes (ours, not the API's)

- `durationS` = durationTime / 1000 (upstream is ms)
- `resolution` = 8K (≥7680) / 6K (≥6144) / 4K (≥3840) / 2.5K (≥2560) /
  1080p (≥1920) / 720p (≥1280) on max(width, height)
- `artlistUrl` = `https://artlist.io/footage/clip/<slugified-name>/<id>`
  (canonical licensing page pattern)

## 6. E2E audit (2026-11-26, 11/11 PASS)

1. stored ids == census ids, exact set equality (464,016)
2. 100-clip random live re-fetch: 0 field mismatches (all 17 fields + nested)
3. duration ms→s plausible on 500-sample (0 bad)
4. resolution computable on 500-sample (0 bad)
5. orientation consistent with dimensions (0 bad)
6. stats.json corpus == census
7. every clip has public thumbnailUrl (0 missing)
8. 10-sample thumbnail CDN fetch: 10/10 valid JPEG
9. videoUrl null anonymously: 50/50 confirmed
10.–11. schema/URL pattern checks

## 7. Known gaps / future lanes

- `similarClips` (50 neighbors per clip): requires 464,016 single-item
  calls at ~29.5/s ≈ 4.4h. Valuable for recommendation lanes; not in v1.0.
- No historical versions: this is a 2026-11-26 snapshot.
- The 2 clips with empty categories (ids in the corpus; upstream gap).
