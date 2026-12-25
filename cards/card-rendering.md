# card-rendering

What `scripts/build.py` puts on each model card and section, and the limits it applies silently.

**Sections.** `GROUPS` in `build.py` lists every store type in page order with its heading, blurb and `tai` command. A store type missing from `GROUPS` is not rendered: the build prints `warning: <name> has type '<type>', which has no group in GROUPS`. When `tai download` shows a new type, add a `GROUPS` row (and a `USAGE` entry if `tai` can run it).

**One card, top to bottom:**
1. Name, an "Imported" chip when `models.json` has `imported: true`, licence chip (`hf.json` → `card.license`), store id.
2. `desc` and optional `note` from `data/models.json`.
3. Benchmarks: only the **first four** metrics with both `label` and `value`, plus a "Benchmarks: <host>" link to `source`. More than four in the data file are kept but not shown, so put the most telling ones first.
4. Samples (see below). A generating model with none gets "No samples on the model card".
5. "Try" example command, from `data/models.json` `usage` or the type default in `USAGE`.
6. Links (Hugging Face, or "Original on Hugging Face" when reached through an alias; `link` as "Demo page" or "Hugging Face (MLX)") and the copyable `tai download NAME` button, or `tai import <hf repo>` for an imported model.

**Imported models.** `tai models --json` also lists models pulled straight from Hugging Face with `tai import`. They have no store name (their `name` is the repo id), so `store.txt` uses the repo's short name, which `tai -m` still resolves as a substring. Mark them `imported: true` in `models.json` and say so in `note`. Searching for "imported" finds them.

**Generating models.** `GENERATORS` (Text-to-Image, Music Generation, Text-to-Speech, Image-to-3D) decides who gets a samples area. The same tuple is duplicated in `scripts/card_digest.py` (which prints media links only for those types); change both together. Text-to-Video is deliberately not in it: the page has no video samples, so video cards show no samples area.

**Samples on the page.** A sample shows only if `media/<slug>-<i>.jpg|mp3` exists, where `<i>` is its position in the `data/media.json` list and `slug` lowercases and turns non-alphanumerics into `-`. `captions[i]` in `models.json` pairs with the same position. Reordering or removing an item in `media.json` therefore shifts file names and captions: rerun `make media FORCE=1` (or rename the files) and fix `captions`.

**Search.** Each card carries `data-q` = name + store id + description, lowercased; the filter box matches against that only (not benchmarks or notes).

**Escaping.** Every data value goes through `esc()` (HTML-escaped, quotes included), so data files hold plain text, never HTML.

**Missing description.** A store model without a `models.json` entry still renders (empty description); `make check` / `make build` print it in `warning: no description …`.

**Update log.** The Updates button opens a native `<dialog>` filled by `updates_html()` from `data/updates.json`. It is hand-kept rather than read from git, so the build stays independent of git history. Names link to their card while the model is in `store.txt`, and turn into plain text once it leaves. Clicking one also clears the filter box, since the card could be hidden. Entries with only a date (a check that found nothing) are not shown, and the button carries the date of the newest shown entry. The build warns when the newest entry's date differs from the date in `store.txt`.

**Comparison tables.** `COMPARE` in `build.py` lists the tables after the sections (SWE-bench, Knowledge and reasoning), each with its own nav chip. `compare_html()` builds them from every store model's metrics, from all four metrics files and not only the first four shown on the card, so add extra benchmarks to the end of a model's list to put them in a table without changing its card. A column spec is either a regex, where each distinct matching label becomes a column, most common first (SWE-bench: "SWE-bench Pro" and "SWE-bench Pro v2" stay apart), or a list of (column title, full-match label regex), where variants share a column and the maker's label is shown under the score when it differs (Knowledge: "GPQA Diamond" and "GPQA (no tools)" both go under GPQA; with-tools variants deliberately don't match, and neither does a metric whose `note` says "with tools" or that tool use is not stated). Rows sort by the first column, then the next, using the number in `value`. The filter box hides rows by model name, just as it hides cards. Clicking a column title sorts the table in the page's script (`table.cmp` in `template.html`), using each cell's `data-v` number. Scores sort best-first and Model sorts A–Z, a second click flips the order, and missing scores stay last. Labels must match exactly, including case ("SWE-Bench" is a separate column from "SWE-bench").
