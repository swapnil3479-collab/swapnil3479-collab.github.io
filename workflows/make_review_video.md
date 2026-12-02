# Make a Book Video (YouTube): plot video or review video

## Objective
Turn a published review into a short, animated, narrated, spoiler-free video plus a thumbnail and ready-to-use YouTube metadata. Nothing is uploaded automatically.

## Video types
- **Plot video (the user's default, set 2026-10-30):** a spoiler-free story video. Covers the world, the protagonist and the opening premise only (first act / publisher-blurb level). **No rating, no verdict, no pros and cons.** Set `"mode": "plot"` and `"tag": "THE STORY  ·  NO SPOILERS"` in the script. Output: `<slug>_plot.mp4`, `<slug>_plot_thumbnail.png`, `<slug>_plot_youtube.json`.
- **Review video:** the old format with pros/cons scale and star rating; only make it if the user asks. Output: `<slug>.mp4`.

## Inputs
- The slug of a published review in `content/posts/` (the review is the single source of truth for facts and opinion).

## Requirements (one-time)
- **Python environment lives OUTSIDE the project:** `~/.venvs/honest-shelf` (create with `python3 -m venv ~/.venvs/honest-shelf && ~/.venvs/honest-shelf/bin/pip install -r requirements.txt`). The Desktop is synced to iCloud; a venv inside it (or large video files) made Python imports take minutes and froze renders. `.tmp` is `.tmp.nosync` (symlinked) for the same reason. Keep large/generated files out of iCloud-synced folders.
- `brew install ffmpeg` (the pip-bundled ffmpeg hung on this Mac).
- `~/.venvs/honest-shelf/bin/pip install -r requirements.txt` (Pillow, edge-tts, etc.).
- Narration uses edge-tts (free Microsoft online voices, needs internet; falls back to macOS `say`). Default voice `en-GB-RyanNeural` (male; other male options: en-US-AndrewNeural, en-US-GuyNeural, en-GB-ThomasNeural); change with `--voice`.

## Steps
0. Animated art scenes (`tools/art.py`, `tools/art_chars.py`, characters in `tools/chars.py`): `castle` (night skyline, birds), `castle_hero` (heroine on a hill; `art_args: {"hero_x": 0.5}`), `mines` (prisoner swinging a pickaxe, guard), `hall` (torch-lit hall: prince offers a scroll to the prisoner), `arena` (sword duel with cheering crowd), `corridor` (heroine with torch, shadowy watcher with glowing eyes), `sky` (starry sky), plus `scale` (pros/cons, review videos only). Characters (`heroine`, `prisoner`, `prince`, `soldier`) are original rigs with faces, hair, outfits and props; add presets in `chars.PRESETS` for new books. Never draw a book's characters from official art; keep them generic/original. Pick the art per scene to match the story beat (use `{"type": "art", "art": "<name>", "label": "SHORT LABEL", ...}`); reuse art across scenes if no better fit, and add new art functions to `tools/art.py` for new settings (ocean, desert, library, etc.).
1. **Write the scene script** to `.tmp/<slug>_video.json`. Condense the published review; never add new facts, and apply the same spoiler rules as the review (for sequels, nothing that reveals earlier books). Target 2-3 minutes (~300-450 spoken words). Format:
   ```json
   {"voice": "en-GB-RyanNeural", "scenes": [
     {"type": "title",    "chapter": "Intro",   "narration": "..."},
     {"type": "points",   "chapter": "Setup",   "heading": "The setup", "bullets": ["short line", "..."], "narration": "..."},
     {"type": "proscons", "chapter": "Review",  "pros": ["..."], "cons": ["..."], "narration": "..."},
     {"type": "rating",   "chapter": "Verdict", "text": "one-line verdict", "narration": "..."},
     {"type": "outro",    "chapter": "Full review", "heading": "Read the full review", "narration": "..."}
   ]}
   ```
   - Bullets are 4-10 words, 3-4 per scene (4 max per column in proscons). Write numbers as words in `narration` (e.g. "four point one eight") so TTS reads them well.
   - Rating, Goodreads score, cover, title and series come from the post's front matter.
2. **Preview:** `~/.venvs/honest-shelf/bin/python tools/make_video.py <slug> --script .tmp/<file>.json --res 360 --max-seconds 25` (fast, low-res). Check frames and audio.
3. **Full render:** `~/.venvs/honest-shelf/bin/python tools/make_video.py <slug> --script .tmp/<file>.json --res 1080` (about 10 minutes; run in the background and watch the log). Output goes to `.tmp/videos/<slug>/`: `<slug>.mp4`, `<slug>_thumbnail.png`, `<slug>_youtube.json` (title, description with chapters, tags; privacy defaults to private).
4. Report the paths and duration. Do **not** upload.

## Plot-video spoiler rules
- Only use what the first chapters / publisher blurb establish. Do not hint at twists, deaths, betrayals, identities or the ending, and do not say 'but things are not what they seem'-style teasers that imply a twist.
- For sequels: do NOT summarise the plot at all beyond a one-line 'where the series stands' that spoils nothing from earlier books; prefer a themes/world video, and ask the user.
- Never copy the publisher blurb verbatim; paraphrase.

## Rules
- Same originality rules as the written review: no quoting reviews, no copying text.
- The cover image appears for review purposes; the description says so.
- No background music unless the user supplies a royalty-free track (copyright claims).
- Upload to YouTube is a separate, user-approved step (needs Google OAuth and publishes publicly). Not built yet.

## Learnings
- Animation quality: silhouettes read as 'no characters'. Use the rigged characters (faces, hair, outfits, props, walk/strike/gesture poses) with story beats, not backdrops alone.
- Use `art_args`/`hero_x` to keep characters from overlapping title text.
- imageio-ffmpeg's bundled binary hung at launch on macOS after the first run; use system ffmpeg.
- Python.org builds lack SSL certs for urllib; use `requests` for downloads.
- Rendering is CPU-bound in Pillow, roughly real-time at 720p; do a `--max-seconds` preview before a full render.
- Long commands get moved to the background after 120 s: run renders in the background and watch the log instead of waiting.
