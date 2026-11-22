# 6ixstarheat brand sheet

| Token | Value | Use |
|---|---|---|
| Accent pink | `#FC3C88` | Item numbers, good/exciting key words, card borders, counters, progress bar |
| Glow cyan | `#3FE8F0` | Soft glow around cards, chat names. Never for text on footage |
| Red | `#FF2E2E` | Bad/impossible key words, crosses, alerts. Nothing else |
| Yellow | `#FFD21E` | Warnings, comic bursts, second marker colour |
| White | `#FFFFFF` | All other text |
| Card | `rgba(10,12,16,.88)`, 34 px radius, 3 px pink border | Every mock-up |

Values live in `brand/brand.json`; change them there and every future Short follows.

**Type:** Montserrat Black Italic, uppercase, 12 px black stroke (6 px visible) and a soft shadow. Captions 92 px, headers 66 px, title 64 px; all shrink to fit 1000 px.

**Platform safe area (measured on TikTok, Nov 2026):** the player fills a 19.5:9 phone, hiding about 97 px on each side; the status and search bar cover y 0-215; name, caption and ad bar cover y > 1480; the like/comment rail covers x > 860 from y 860-1480. Keep all text inside x 120-960, y 230-1460. Check any render with `clipedit/safezone.py <video> <seconds> <out.jpg>`.

**Layout (1080x1920):** subject logo from y 200, 300 px wide (moved down from the brief's 5% so TikTok's search bar does not cover it) · title or item header under it · faces framed at 31% · mock-up card bottom edge at 67% · captions at 70-78%, max 3 words a line, 2 lines · progress bar at 81% · watermark at 82.5%, 300 px wide, 78% opacity. Nothing important right of x = 960 or below y = 1600 (platform buttons and captions).

**Files:** `icon.png` profile picture (stars sit inside the circle crop) · `banner.jpg` YouTube banner (wordmark sits inside the 1546x423 safe area) · `wordmark.png` stacked logo for covers · `watermark.png` single-line logo for video.

**Cover:** made by `--final` as `cover.png`: best still, three-line title with one pink line, pink kicker strip, wordmark. Use it as the TikTok cover and the Shorts thumbnail frame.

**Voice:** Kokoro `am_fenrir`, 240-265 wpm. Sentences of 6-12 words, "you" in almost every sentence, contractions, no greeting, no channel name spoken.
