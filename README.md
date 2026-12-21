# Riftbound Card Data

Complete, machine-readable card data for the **Riftbound** TCG — every set,
pulled straight from Riot's own official card gallery.

**1,408 cards** across Origins, Proving Grounds, Spiritforged, Unleashed,
Vendetta and Radiance, including alternate arts and signed printings, each
flagged so you can filter them out.

- **`cards.json`** — full dataset, ~1.6 MB
- **`cards.csv`** — same data, spreadsheet-friendly
- **`fetch_cards.py`** — regenerates both from the live gallery
- **`download_images.py`** — pulls card art from Riot's CDN on demand

No API key. No scraping of rendered pages. No dependencies — Python standard
library only.

```bash
python fetch_cards.py       # refresh cards.json + cards.csv
python download_images.py   # optional: fetch the art
```

---

## Where the data actually comes from

This is the part that's hard to find, so here it is plainly.

Riot's card gallery at `https://playriftbound.com/en-us/card-gallery/` looks
like a JavaScript app. Fetch it and you appear to get an empty shell, which is
why most people give up and turn to scraping third-party sites or OCR-ing card
images.

It isn't a shell. It's **Next.js**, and Next.js ships its page props inside the
HTML in a `<script id="__NEXT_DATA__" type="application/json">` tag. The entire
card list is sitting in there on first load:

```
__NEXT_DATA__.props.pageProps.page.blades[N].cards.items
```

One `GET`, one regex, one `json.loads`. That's the whole trick. `fetch_cards.py`
searches the props tree for the first list whose entries have a `publicCode`, so
it keeps working if Riot reorders the page.

The underlying CMS is Sanity — project `dsfx7636`, dataset `game_data_live` —
visible in the asset URLs.

**Important:** the gallery publishes **printed** card text, not errata'd text.
For cards with official errata, this data reflects what's on the physical card.
Errata are published separately by Riot as articles. That's a feature if you're
building a collection tool or want to know what the card in your hand says; it's
a trap if you assume it's current tournament wording.

---

## Fields

| Field | Notes |
|---|---|
| `id` | Riot's internal id, e.g. `ogn-194-298` |
| `code` | Set and collector number, e.g. `OGN-194` — good as a key |
| `publicCode` | Full printed code, e.g. `OGN-194/298`; signed printings carry `*` |
| `set` / `setName` | `OGN` / `Origins` |
| `collectorNumber` | Integer. **Not unique on its own** — see below |
| `name` | Card name including subtitle, e.g. `Nocturne, Horrifying` |
| `baseName` | Card's base name, before the subtitle. |
| `subtitle` | Card's subtitle, if any. |
| `type` | Unit, Spell, Gear, Rune, Legend, Battlefield |
| `rarity` | Common, Uncommon, Rare, Epic, Showcase, … |
| `domains` | Array — dual-domain cards have two |
| `energy`, `might`, `power`, `mightBonus` | Strings, absent where the card has none |
| `illustrator` | Artist credit |
| `orientation` | `portrait` or `landscape` |
| `isAltArt`, `isSigned`, `isVariant` | Filter flags |
| `ability` | Plain text, line breaks preserved, symbols as tokens (listed as Ability on the Gallery) |
| `abilityHtml` | Riot's original HTML, symbols as `:rb_*:` codes |
| `effect` | Plain text, line breaks preserved, symbols as tokens |
| `effectHtml` | Riot's original HTML, symbols as `:rb_*:` codes |
| `imageUrl` | Direct link to full-resolution art on Riot's CDN |

### Symbol tokens in `ability` and `effect`

| Token | Meaning |
|---|---|
| `{energy:3}` | Energy cost |
| `{power:fury}` … `{power:order}` | Domain Power — fury, calm, mind, body, chaos, order |
| `{power:any}` | Any-domain Power |
| `{might}` | Might |
| `{exhaust}` | Exhaust |

`abilityHtml` and `effectHtml` keep Riot's raw `:rb_rune_fury:` style codes if
you'd rather map them yourself.

### Gotcha: collector numbers are not unique

Vendetta has three different cards numbered 001:

```
VEN-001/166   Baccai Sandspinner
VEN-R01       Fury Rune
VEN-SP1/006   Kai'Sa, Survivor
```

Use `code` or `publicCode` as your key, never `collectorNumber` alone. Runes
(`-R##`), tokens (`-T##`) and starter/promo printings (`-SP#`) run on their own
numbering.

### Gotcha: variants repeat the same rules text

Alternate arts (`OGN-007a`) and signed printings (`OGN-299*`) are the same card.
Alternate arts sometimes **abbreviate** the printed text to make room for the
art, so prefer the base printing for anything rules-related. Filter with
`isVariant`.

---

## Card art

Art is **not** included in this repository. It's about 1 GB, and it's Riot's
artwork — this repo isn't the right place to redistribute it.

Every card carries an `imageUrl` pointing at Riot's CDN, and
`download_images.py` fetches them for personal use, rate-limited by default.
Files land in `images/` named by code (`OGN-194.png`).

```bash
python download_images.py --limit 20      # test with a small batch
python download_images.py --no-variants   # base printings only
```

---

## Refreshing

Run `python fetch_cards.py`. It re-fetches the gallery and rewrites both files.
When a new set drops, that's the whole update process.

If it ever fails with `__NEXT_DATA__ not found`, Riot has changed their page
framework — open an issue.

---

## Legal

Riftbound and all card names, text and artwork are the property of **Riot
Games, Inc.** This project is not affiliated with, endorsed, sponsored or
specifically approved by Riot Games, and Riot Games is not responsible for it.

This is a non-commercial fan project. The data is served publicly by Riot and is
collected here for community tooling — deckbuilders, collection trackers, rules
references. No artwork is redistributed here. If you build on this, keep it
non-commercial and attribute Riot.

The **scripts** in this repository are MIT licensed. The **card data and
artwork** are Riot's and are not covered by that license.
