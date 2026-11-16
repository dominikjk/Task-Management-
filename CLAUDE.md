# 6ixstarheat Shorts: project state for the next session

The owner runs a new YouTube Shorts / TikTok channel, **6ixstarheat** (GTA 6 focus, launch 19 Nov 2026). `shorts/` is a builder that turns one episode file into a finished Short. `app.js` and `config.js` at the root are unrelated.

Read in this order: `shorts/BRIEF.md` (the owner's spec; it wins over everything), `shorts/README.md` (how to build), `shorts/BRAND.md`, `shorts/PLAYBOOK.md`.

## How the owner wants to work
- Ask the three inputs in one message; research; show five sourced items, then the script, before recording or downloading. They approve, then you build.
- Show numbers next to targets. Report failures plainly.
- They decide what gets published. Do not start backlog episodes until asked.

## State on 16 Nov 2026
- Engine works end to end; `episodes/gta6-vs-gta5` passes every check in `engine/qc.py` (63.2 s, 261 wpm, 89 cuts/min, -15.2 LUFS).
- That episode runs on **stills** from rockstargames.com/VI, not trailer clips. Video clips as footage are tested technically (wide and vertical sources reframe and play) but no real episode has used them.
- Formats `checklist`, `dont`, `rules`: header rendering checked only; never built end to end.
- `voice.engine: elevenlabs` is untested.
- Nobody has listened to the audio. The assistant cannot hear; ask the owner how the voice, music level and sound effects actually sound before trusting them.

## Environment (cloud container; everything outside git is wiped)
- Run `shorts/setup.sh` first (about 3 minutes; tested from scratch). It builds `~/vt`; use `~/vt/bin/python`.
- `media/` and `out/` are not in git. Re-fetch stills with `tools/fetch_rockstar_site.py`; file names carry hashes and may change when Rockstar redeploys, in which case re-pick clips.
- Network: the "Shorts video builder" environment allows rockstargames.com, YouTube page hosts and Hugging Face. **YouTube downloads do not work here** (bot check + video hosts not allowlisted). Trailers must come from the owner (Drive link set to "anyone with the link", then allow the Drive download host) or from their own PS5 capture.
- Article pages on news sites are blocked; research so far used search-result text only. Say so when quoting.
- GitHub push returned 403 on 16 Nov (app not connected). If the branch `claude/shorts-video-builder-0jfv3n` is missing `shorts/`, the owner has a zip backup.

## Known weak spots to fix next
1. Swap stills for real trailer or gameplay clips, pinned per claim (`tools/scenes.py` makes the pick sheets).
2. Item headers sometimes sit on a face; needs per-shot `fy` and zoom chosen from a contact sheet, not the automatic guess.
3. Script: only 42% of sentences say "you"; the brief wants almost all.
4. No map mock-up with real geography; `map` is a generic minimap.
5. Hook is 3.3 s; brief says 3.0.
