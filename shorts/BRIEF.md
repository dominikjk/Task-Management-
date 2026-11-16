# The channel brief (the owner's original spec, kept verbatim in substance)

## Inputs to ask for, in one message
1. Subject (a game, phone, car, film, city, app) and angle: "5 crazy things you can do in ___ that you couldn't in ___", "5 realistic things in ___", "how ___ works in ___" (one system explained), "everything you need to know before ___".
2. Voice: an ElevenLabs voice id and key, otherwise a free local voice. If paid, state the character count (about 1 credit each) and wait for a yes.
3. A music bed if the owner has one; otherwise a free one with no vocals.
If there is no subject, pitch 3 that people are searching for this week and say why each is hot. Research fresh on the day; never copy another Short's script or order.

## Direction
A 1080x1920, 30 fps Short of 60-68 s, built entirely on real footage of the subject (official trailers, gameplay, product films), reframed to 9:16. No face-cam, no AI-generated footage.
Relentless: voice at 240-265 wpm with no pause over 0.3 s, music about 7 dB under it the whole time, picture changes 85-125 times a minute (a new shot or overlay about every 0.5-0.9 s).
Text system, heavy italic sans in uppercase (Montserrat Black Italic), 6 px black stroke, soft shadow:
- Top block (y 5-20%): subject's logo, centred, about 34% of the width; under it the title or the current item.
- Item header: a coloured number ("1.") plus the item in white and one emoji-style icon under it, held for the whole item.
- Captions (y 70-78%, centred, max 3 words a line, 2 lines): every spoken word appears on its own syllable, white, key word of each phrase in the accent colour for good/exciting and red #FF2E2E for bad/impossible. (The brief said neon green #39FF3C; the owner changed the accent to brand pink #FC3C88 on 16 Nov 2026.)
Every concrete claim gets a mock-up layered on the footage within 0.5 s: a game/app UI element rebuilt in HTML, a counter that ticks up, a simple map with an animated route, or a tiny cartoon illustration with a comic burst. Each sits in a dark rounded box with a thin accent border and a small "ILLUSTRATION" tag when it is not real footage.
Banned: a greeting, "hey guys", the channel name (spoken; a silent watermark was added at the owner's request), an intro over 3 s, any pause in the voice, any frame without text, letterbox bars, a 16:9 shot pasted small in the middle, a shot held over 3.5 s, the same shot twice, any claim with no source.

## Structure
60-68 s, 250-290 words, voice starts on frame 1.
- 0-3 s hook: "Here's five ___ things in ___ that ___" (or "The ___ in ___ has been fully revamped") over the single best clip, title building word by word. Show the comparison visually (old logo crossed out in red).
- 3-60 s items: five items of 11-12 s (45-55 words): "Number one, [label]." (header slams in on the word) -> claim in one short sentence -> most specific example told like a story -> what it changes for you -> sometimes a one-line reaction. Most viral first, most important second, strongest visual last. For a one-system explainer: 6-8 rules in the order a player meets them.
- 60-65 s ask: one question that invites a comment, over the hook clip again.
- Loop: last words are "And in case you missed it," cutting mid-sentence into the first frame.
Voice rules: sentences of 6-12 words, plain words, "you" in almost every sentence, numbers said the way people say them, contractions everywhere, no filler.

## Build rules
- Research: search and open the pages. Per item keep claim, source, exact words, date. Only what the maker showed or said, or what a named outlet saw in a demo; say "reportedly" for one outlet's report; never leaks. Show the five sourced items before writing, and the script before recording.
- Voice: one take; transcribe with faster-whisper large-v3-turbo; match to script with difflib; all timing from that. Pauses cut to 0.12-0.25 s only inside real silence; at most 1.12x speed-up. -15 LUFS, music 7 dB under, true peak under -1 dB.
- Footage: maker's own uploads only. Split into scenes, make a numbered sheet, look at it; drop logos, rating boards, title cards, anything intimate or graphic. Per scene pick the subject position and store a 9:16 window centred on it; drift a little, never jump. 60-90 different shots a minute; pin the exact shot that shows what the voice says.
- Timeline: shot every 0.5-0.9 s (median ~0.8), cut on stressed words; header lands on "Number one"; caption words 0.03 s early; mock-ups within 0.5 s of the claim, scale from 92% with overshoot over 0.15 s; counters tick from ~10% to the value in 0.6 s.
- Render a 540x960 preview first, pull 4 frames a second from the first 15 s and one later 15 s window, read every sheet (text never over a face, captions in sync, every claim proven, no bare frame). Then 1080x1920 and measure against the targets.

## Gotchas
- A centre crop cuts the subject out of half the shots: pick a window per scene.
- The most beautiful shot is often the wrong picture for the claim: pin the literal one.
- Tighten pauses before speeding up; past 1.12x it sounds like a chipmunk.
- Speech-to-text respells ("80 bucks" -> "$80"); a missing or different word is a real error: redo the take.
- Voices read "6" as "six" and "600,000" as digits unless written out: respell for the voice, keep the screen text.
- Loop seam: last word within 0.05 s of the cut, music must not restart.
- Age-gated gameplay uploads cannot be fetched without a login.
- Re-uploads carry other channels' watermarks: check the channel name.
- One coloured word per phrase at most.
- A UI mock-up must carry an "ILLUSTRATION" tag.
- This is commentary over quoted footage: keep a source list and let the owner decide what gets published.
