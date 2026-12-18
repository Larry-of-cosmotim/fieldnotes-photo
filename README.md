# Fieldnotes Photo
A local photo browser with event search, favorites, caption corrections and optional caption-to-genre tagging. Originals are read-only. This is a development snapshot, not a hosted gallery or backup service.

## Run locally
Use Python 3.11+ and a fresh checkout per catalog. Keep photos and catalogs outside the checkout.
```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
export PHOTO_ROOT="/absolute/path/to/photos"
export PHOTO_CATALOG="/absolute/path/to/catalog.csv"
python app.py
```
Open http://127.0.0.1:8767 on the same computer. Do not expose the server publicly.
The UTF-8 CSV needs headers: `Original,Proposed only,Group,Source,Review,Direct caption`.
Original is a relative path under PHOTO_ROOT. Proposed only is a virtual year/event/filename path. Leave unused fields empty. Captions come from your own workflow; the app does not generate them. The index imports new and updated rows, not deletions.

The optional Tag 12 button sends caption text (including edits) to Ollama running gpt-oss:20b on localhost. Set OLLAMA_URL only for a trusted private endpoint. No photos are sent to the classifier.
The local SQLite database stores private paths, captions, and edits. Keep it private and backed up. Never commit photos, screenshots, catalogs, logs, or personal data.

## Experimental scene + tag lab
Run `python -m unittest discover -s lab` for synthetic tests. From lab/, run `python benchmark.py prepare` after indexing to sample 100 captioned JPEGs. Fill in local labels.csv with a scene and pipe-separated tags (use - for no tags). Keep test labels blind during tuning.
Pipe JSONL records with id, scene_scores and tag_scores into fusion.py. Score predictions with `python benchmark.py predictions.jsonl test`. Thresholds are illustrative. Places365 and Recognize Anything inference adapters and weights are not included.

## Builder workflow
See AGENTS.md and agents/ for the builder and tester roles. Generic genre names belong in code; real photo assignments and all generated records stay local.
Prompts caption-v1 through v4 document the baseline and three candidates, not production upgrades.
For a separate structured trial, set PHOTO_ROOT and run
`python lab/pilot.py /private/manifest.json /private/new-results.jsonl`.
Use a JSON array of 1–30 relative paths outside Git. Results use zero-based manifest positions.
This runs observe-v3 on local Ollama (gemma4:e4b) without importing the gallery or updating the catalog.

### Visual observations v3
Each private JSONL row holds a zero-based manifest index, prompt version, model and five visual fields. Keep the immutable manifest with its output. Join by manifest + index, never by row number across batches. Code, not the vision model, should resolve the photo ID, date, GPS and original path. Album membership is a downstream decision. Unknown fields do not invalidate other fields. The pilot accepts only localhost Ollama, rejects redirects and stops on invalid output. No cloud fallback.

### Organizer design (separate from the pilot)
Filter media type, dates and locations locally with code. Cache decisions by input and prompt version.
For ambiguous genres use organize-v3 with local GPT-OSS 20B and batches of temporary IDs plus visual fields.
Never send image bytes, filenames, paths, GPS, exact timestamps or user notes. Queue work if unavailable.
Cloud processing is disabled by default; require explicit approval and review of redacted text before any exception.

Keep the action column; use JSON null when no clear activity is visible. This is not a review flag.

V3 uses kind, scene, subjects (up to five distinct terms in descending prominence), and nullable action. No separate background field.
