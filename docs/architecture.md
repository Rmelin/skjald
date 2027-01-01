# Architecture

## Current package

`package.blood` defines one executable package. The files share the
`skjald` namespace. Blood's service requirements make filesystem, process
and terminal access explicit.

| File | Responsibility |
| --- | --- |
| `main.blood` | Blood CLI arguments, command routing, diagnostics and terminal rendering |
| `config.blood` | Typed JSON registry, validation, active site and atomic file replacement |
| `setup.blood`, `setup_view.blood`, `tests/setup.py` | First run, section detection, site editing, review, backups and stale configuration checks |
| `commands.blood` | Context-sensitive command palette and dispatch to dashboard shortcuts |
| `metadata.blood` | Conservative YAML edits using the shared repair diff, backup and undo path |
| `taxonomy.blood` | On-demand counts, post selection, category and tag operations using one metadata repair batch |
| `category_preview.blood` | Responsive article previews and pending per-post choices in the quick queue |
| `category_hints.blood` | Draft completion and a local keyword index using tags, titles and up to 8 KiB of body per post |
| `category_reports.blood` | Category health checks, date-based statistics and contextual help |
| `category_sync.blood`, `tests/category_sync.py` | Category-only note edits, pair verification, backups and grouped undo |
| `favorites.blood` | Private favorites file, locked updates and site ordering |
| `overview.blood`, `audit.blood`, `references.blood` | On-demand site totals, Git state, local image references and duplicate groups |
| `quarantine.blood`, `tests/quarantine.py` | Per-site receipts, hash checks, guarded same-filesystem moves, restore and permanent deletion |
| `workflow_tests.blood`, `tests/workflow.py` | Metadata review, stale writes, undo, favorites, site switching and audit fixtures |
| `search.blood` | Shared CLI and dashboard filters for metadata, calendar status and text |
| `content.blood` | Read-only traversal, YAML/TOML/JSON parsing, search and post records |
| `calendar.blood` | Local time resolution, chronological events, monthly grid and agenda |
| `stats.blood`, `stats_tests.blood` | Read-only CLI and terminal statistics from calendar entries, monthly and rolling counts |
| `schedule.blood` | Shared scheduling plans, conservative YAML changes and CLI commands |
| `schedule_tests.blood`, `tests/schedule.py` | Date boundaries, terminal input, Copenhagen DST and Hugo clock tests |
| `warnings.blood` | Severity, local image checks, conservative YAML changes and suggested dates |
| `repairs.blood` | Duplicate checks, approval digests, backups, history, atomic writes and undo |
| `repair_cli.blood`, `repair_view.blood` | CLI review and dashboard diff, media picker and temporary editor |
| `repair_tests.blood`, `tests/repairs.py` | Policy tests and end-to-end CLI and terminal repair tests |
| `writing.blood` | Draft validation, timezone handling, slug generation, numbering and exclusive creation |
| `editor.blood` | Resolve indexed posts and launch editors with inherited terminal streams |
| `post_files.blood` | File manager integration and reviewed moves to the system Trash with bundle and content checks |
| `compose.blood` | TUI form, paste handling and draft confirmation |
| `sources.blood` | Source discovery, duplicate checks, Markdown and YAML transformations |
| `images.blood` | Image resolution records, conversion, temporary staging and exclusive bundle writes |
| `import_view.blood` | Note picker, preview and explicit approval |
| `sync.blood` | Pair comparison, direction-specific approval, backups and baseline storage |
| `media.blood` | Recursive image inventory, filtering and draft selection |
| `thumbnails.blood` | Background image decoding, bounded raster validation and terminal rendering |
| `kitty.blood` | Terminal detection, pixel geometry, Kitty image placement and cleanup |
| `import_tests.blood` | Source isolation, conflict, preview and image tests |
| `writing_tests.blood` | Format, creation, collision and editor tests |
| `tools.blood` | External program execution using argument vectors |
| `publish.blood` | Shared validation, build, approval, Git and deployment sequence |
| `release_tools.blood` | Hugo server, command execution, output checks and transfer arguments |
| `history.blood` | Atomic history storage and per-site filtering |
| `publish_tests.blood`, `tests/publishing.py` | Policy tests and isolated process integration tests |
| `dashboard.blood` | Terminal runtime, site loading, Git snapshot and preference persistence |
| `navigation.blood` | Keyboard input, selection, section filters and live search |
| `reader.blood` | Terminal Markdown formatting, word wrapping and full-post scrolling |
| `view.blood`, `theme.blood` | Responsive frames, shared colors and appearance settings |
| `dashboard_tests.blood` | Headless `tui.TestApp` rendering, resize and input tests |
| `skjald_tests.blood` | In-memory filesystem, captured output, CLI tests and parsing fixtures |

The CLI loads a site and calls `collect`. A scan returns transient records;
there is no persistent index. `_index.md`, dotfiles and symlink entries are
skipped. A directory with `index.md` is a leaf bundle: its other files are
resources. Each candidate gets a record even when metadata is missing.
Existing Markdown is never serialized by the scanner. The registry uses one file so site selection and
registration can be saved together.

## Integration boundaries

The current filesystem reader accepts directories independent of the Hugo
root. The TUI and CLI share `collect`, `summary` and the registry.
The TUI keeps a folded search string and the original-case Markdown body
per post. Preview layout is bounded by the viewport. The full reader caches
wrapped lines for the selected post and reflows on width changes.
Input callbacks only update memory. A site change or refresh exits
the terminal loop and reloads the snapshot before starting a fresh runtime.
Switching to a registered site saves the selection after the target scan
succeeds. The setup form validates paths before saving and activating a site.
One Git status process reads the branch and working tree state alongside
the content scan. It uses `--no-optional-locks` and a two-second timeout.
If Git fails, the dashboard displays the status as unavailable.

Search folds original-case metadata when matching filters. The taxonomy
browser retains distinct spellings and counts each term once per post.
Calendar entries supply publication status. The first request for recently
edited posts reads file modification times and builds an ordered list of
indices. The underlying post order stays stable for calendar references.
Reloading the site discards this list.

A scoped worker coalesces image requests during navigation. It reads a
regular local file up to 64 MiB into a temporary directory, runs ImageMagick
with a four-second timeout and produces either a P6 raster up to 160 × 128
or a PNG up to 1440 × 1100. The loop caches twelve cell previews or four
PNGs. In Kitty mode a dedicated runtime loop writes base64 chunks after
the text frame flush. It uses the layout's clipped canvas and deletes
only the application's image ID on selection changes, resize and exit.
`python3 tests/preview.py` exercises the fallback in tmux. `python3 tests/kitty.py`
checks graphics packets, placement and cleanup in a pseudo-terminal.

Source adapters are independent of editor launchers. Import builds a
`Bundle` in memory. Image references are resolved under the configured
notes or assets directories. The terminal checks the plan again at
confirmation. The CLI recomputes it on each invocation. ImageMagick
receives generated temporary filenames and an explicit decoder. Conversion
finishes before the destination is created. Assets are written before
`index.md`. A failed final write may leave a partial bundle.

`sync/` beside the registry stores one baseline per site, directory pair
and relative note path. Each side tracks a Markdown digest and recognized
image paths, sizes, modification and change timestamps. Image-only changes
can trigger a review. A rename or deletion requires manual reconciliation.
The inventory starts from source notes, so missing source notes disappear
from the list. Only matching `index.md` article bundles can be updated.

`--link` accepts both snapshots without changing content. Other updates
replace one whole file after approval. The CLI token binds the pair, action
and proposed text. Application shares the publish lock, rechecks both files,
stages images and verifies a Markdown backup before atomic replacement.
External editors do not participate in the lock. Avoid concurrent edits.
Image files use generated names and exclusive creation; a failed operation
may leave extra images or a backup. Baseline writes are separate from content
writes. Recheck both files after an interruption. Run `python3 tests/sync.py`
after building for an isolated exercise of both directions.

The inspected blog uses a local theme, YAML, article bundles and both flat
and bundled microposts. Its Obsidian template maps æ/ø/å to ae/oe/aa.
The existing micropost script triggers deployment. Both interfaces call
`create_draft` directly and never run that script. A new bundle uses an
exclusive directory creation and all new files use `CreateNew`. An I/O error
after creation may leave an empty directory or incomplete new file. Inspect
it before retrying. Numbering assumes a single writer.

The TUI exits the terminal loop before opening the editor. `spawn_io` passes
the terminal streams through and waits for the editor command to exit.
The next scan selects the same file when available. External editors control
all changes to existing metadata and Markdown.

## Repairs

The CLI and dashboard produce the same plan. Each change includes the
original and proposed Markdown. Approval covers both versions, operation,
paths and image selection. Apply acquires the publishing lock, rechecks
the current files and verifies content-addressed backups before replacement.
Paths must remain inside a configured content directory. Each Markdown
replacement is atomic. Logging is separate and a batch can complete partly.
The history file is scoped to the site and directories; undo checks the
current digest and the backup before restoring. Files over 8 MiB, symlinks
and hard-linked posts require manual handling. Run `python3 tests/repairs.py`
with the built executable, ImageMagick and tmux.

## Publishing

The dashboard leaves the terminal loop before running the same release
function as the CLI. A lock serializes releases sharing a configuration
directory. A run starts as `incomplete` in `history.json`; the final update
records its outcome and stage. The newest 200 entries across sites are kept.
Keep this file private: errors may contain paths or command output.

Git writes and deployment require separate confirmations, both before
any Git write or deployment. After approval, skjald rechecks the active
site settings, Git branch, HEAD, status and file
metadata under `content/`. This detects edits during review but does not
lock the working tree or remote. The transfer uses the verified temporary
build. A successful transfer means the external process returned zero;
there is no HTTP health check. An interrupted transfer may be partial.

After building the executable, run `python3 tests/publishing.py` on a Unix
host with Hugo, Git and rsync. It uses a temporary site, a local bare Git
remote, a pseudo-terminal for approval and a local stand-in for SSH.

## Limits

- Per-site `article_fields` and `micro_fields` apply only to new drafts.
  Both interfaces resolve defaults and requested values before writing.
  Custom fields are flat strings; nested values and typed lists are not supported.

- Import accepts individual notes up to 8 MiB and images up to 64 MiB each.
  It handles common inline links, single-line code spans, fenced code and
  simple YAML fields. Nested link syntax, reference-style images, complex
  YAML structures and arbitrary vault-wide filename lookup are unsupported.
  Preview the result. Unresolved recognized images block import.
- Supported local image extensions are JPG/JPEG, PNG, GIF, WebP, AVIF, HEIC
  and TIF/TIFF. Decoder availability depends on the local ImageMagick build.
  Converted images use the first frame. The original-copy mode does not
  decode or validate file contents.

- Blood is pre-alpha; `yaml` is marked early. Pin the toolchain and repeat
  parser and native tests before upgrades. No first-party front matter
  package was found. A delimiter reader handles `---` and `+++`; the JSON
  cursor consumes one object before the Markdown body. TOML is converted
  to JSON in memory for field lookup.
- Only UTF-8 `.md` files are interpreted. Calendar and statistics use
  `publishDate` (falling back to `date`), `expiryDate` and `draft` in
  the configured timezone. Hugo cascades and custom date precedence
  can produce different results. A build verifies the rendered output.
- Scans read whole files and run synchronously. Invalid UTF-8 and read
  failures are reported by `doctor`; unreadable files cannot be searched.
  Search does not perform full Unicode case folding.
- Configuration writes are atomic but concurrent writers are not coordinated.
  Use one writer at a time. Site paths are explicit; Hugo mounts are not
  discovered automatically.
- Network transfers use external Git, rsync and SSH executables.
