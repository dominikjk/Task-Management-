# 6ixstarheat Shorts builder

One episode file in, one finished 1080x1920 Short out: voice, captions, mock-ups, music, sound design, cover and a pass/fail check against the channel's targets.

```
./setup.sh                                                     # once per machine
~/vt/bin/python engine/make.py episodes/<slug>/episode.json            # 540p preview + review sheets + numbers
~/vt/bin/python engine/make.py episodes/<slug>/episode.json --final    # 1080p master + cover.png
```

Output lands in `out/<slug>/`: the mp4, `cover.png`, and `qc/` (numbers, frame sheets, loop-seam clip). Read the sheets before posting.

## Making a new Short

1. **Research first.** Keep claim, source, exact words and date for every item in `episodes/<slug>/sources.md`. Maker's own material or a named outlet only; say "reportedly" for single-outlet reports; no leaks.
2. **Copy a template** from `templates/` to `episodes/<slug>/episode.json` and add the subject's `logo.png` beside it.
3. **Write the script** in the `script` blocks (250-290 words, 60-68 s). The screen shows it as written; put spoken respellings in `voice.say` ("GTA 6" -> "G T A six").
4. **Footage.** Put sources in `media/` (not committed). For a trailer run `tools/scenes.py <video>` and pick shots from the numbered sheets; for Rockstar's site stills run `tools/fetch_rockstar_site.py`. List each shot in `footage.clips`, group them in `footage.pools` per section (`hook`, `1`..`n`, `outro`), and pin the exact shot for a claim in `footage.pins`.
5. **Mock-ups.** One per concrete claim, keyed to the phrase it proves (`at`), in the section it belongs to (`in`: 0 = hook, 1..n = items, n+1 = ask).
6. **Build the preview, read `qc/`, fix, then `--final`.**

If the voice step exits with "VOICE DOES NOT MATCH SCRIPT", the take said a word differently. Reword that phrase or add a `voice.fix` entry, and run again.

## Formats (`"format"`)

| Format | Header | Use for | Hook shape |
|---|---|---|---|
| `list` | `1.` in pink | "5 things you can do in X that you couldn't in Y", "5 realistic things" | "Five things X lets you do that Y never could." |
| `checklist` | pink tick | Launch-day checklist, "before you play" | "Do these five things before you play X." |
| `dont` | red cross | "Don't do this", day-one mistakes | "Five mistakes that will ruin your first day in X." |
| `rules` | `RULE 1:` | One system explained, 6-8 rules in the order a player meets them | "The X in Y has been fully revamped." |

Every item: "Number one, label." -> claim in one sentence -> the most specific example, told like a story -> what it changes for you -> optional one-line reaction. Most viral item first, most important second, strongest visual last. End with one comment question, then "And in case you missed it," which cuts into frame 1.

## Mock-up library (`"kind"`)

`counter` big number ticking up · `list` rows with ticks/crosses appearing on cue · `bars` meters that fill or drain · `stars` wanted-style stars · `live` livestream with chat and viewer count · `prompt` button prompt · `phone` phone app list · `map` minimap with route and ping · `alert` warning with a wipe bar · `scan` progress then result · `target` body target with two marker sets · `choice` A or B · `crossout` old thing crossed out in red · `burst` comic burst · `comment` "which one first?" row.

All sit in the dark rounded card with the pink border and an ILLUSTRATION tag. `cues` and row `at` values are phrases; the element fires when that word is spoken. See `episodes/gta6-vs-gta5/episode.json` for one of each.

## What the engine does for retention

Voice on frame 1 at 240-265 wpm with every pause cut to 0.22 s · a cut every ~0.65 s on stressed words, punch-in on each cut · captions word by word, laid out in advance so nothing shifts · one coloured key word per phrase · whoosh + hit + pink flash on every item change · segmented progress bar (one segment per item) · last shot = first shot and a level-matched seam so the loop is invisible · music never restarts.

## Rules that are not automated

- No weapons or violence in the first 7 seconds (YouTube ad rule): keep them out of the `hook` pool.
- Maker's own uploads only; check the channel name before downloading anything.
- No cutscene-only clips, no spoilers, no leaked footage.
- Keep every Short over 61 s (TikTok Creator Rewards) and under 68 s.
- Post natively on each platform; never cross-post a watermarked export.

`voice.engine: "elevenlabs"` exists but is untested; it prints the character count and refuses to run without `--confirm-paid`.
