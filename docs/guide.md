# skjald user guide

[Project overview](../README.md) · [Installation](install.md) · [Keyboard shortcuts](#keyboard-shortcuts)

| Task | Topics |
| --- | --- |
| Get started | [Try the demo](#build-and-try-it) · [Register a site](#register-a-site) · [Custom draft fields](#custom-draft-fields) |
| Navigate | [Dashboard](#interactive-dashboard) · [Search](#quick-actions-and-search) · [Favorites and sites](#favorites-and-site-overview) · [CLI](#explore-from-the-cli) |
| Manage posts | [Write and edit](#write-and-edit) · [Metadata](#edit-metadata) · [Categories and tags](#categories-and-tags) · [Folders and Trash](#open-a-post-folder-or-move-a-post-to-trash) |
| Work with notes | [Import](#import-notes-and-images) · [Sync](#synchronize-an-existing-pair) |
| Manage images | [Media library](#media-library) · [Previews](#preview-pane) · [Image audit](#image-audit) · [Quarantine](#quarantine-and-restore) |
| Publish | [Calendar](#calendar-and-scheduling) · [Warnings](#fix-warnings) · [Preview, build and publish](#preview-build-and-publish) · [Statistics](#publishing-statistics) |

<details>
<summary>Watch a 12-second tour: dashboard → reader → calendar → statistics</summary>

![Four terminal views of the fictional Coastal Journal site](tour.gif)

Still images: [Dashboard](dashboard.svg) · [Reader](reader.svg) · [Calendar](calendar.svg) ·
[Statistics](statistics.svg)

</details>

**Private preview.** The [alpha.1 downloads](https://github.com/Rmelin/skjald/releases/tag/v0.1.0-alpha.1)
are unsigned. [Verify the checksums](install.md#install-a-release) before use.
Build **alpha.2** from source for interactive setup and faster startup.
Start with a test site or a clean working tree. Only open trusted projects:
Hugo templates, editors and deployment scripts run with your permissions.

## Build and try it

Install Clang and [Blood 0.0.26](https://github.com/anomalyco/blood/releases/tag/v0.0.26).
Keep `package.lock` with the source. The [installation guide](install.md)
covers macOS and Linux, a verified toolchain download and optional tools.

```sh
blood pkg fetch
blood test
blood check
blood lint
blood build -o skjald
./skjald --version
python3 scripts/demo.py
```

The demo opens a temporary site with sample posts, its own configuration
and no deployment target. Press `C` for Calendar, `T` for Statistics or
`q` to quit. The temporary directory and edits disappear on exit.
Run `./skjald --help` to explore the CLI.

## Register a site

Run `skjald` in a terminal to start the first-run guide. Enter a site name,
then the Hugo root (absolute or `~/…`). Press Enter on the root to look for
sections under `content/` and one language directory below it. Check the
suggestions, especially for multilingual sites. Tab past the root to keep
your own paths. Section paths can be relative to the root. Leave Microposts
empty to disable it.

Use Tab or ↑/↓ to move, ←/→ to choose, Ctrl-U to clear text and PgUp/PgDn
to switch sections. For example, enter `group=news; category!` in Article
fields to set a default group and require a category. Use a JSON list for
an editor with arguments, e.g. `["code", "--wait"]`.

Press Enter outside the root field to validate and review, then `y` to save
and activate the site. Esc returns from review or cancels the form. Saving
does not run Git, publish or edit content. Before replacing a configuration,
the guide saves a private copy under `backups/` in the configuration directory.
If another process changes the file during editing, reopen the guide.

Open Settings or press `A` to add another site and `E` to edit the active
one. `skjald setup` opens the guide directly, even if a site folder has moved.

For non-interactive registration, use the CLI:

```sh
./skjald init
root="$HOME/sites/example"
./skjald site add example "$root" "$root/content/danish/blog" "$root/content/danish/microposts"
./skjald site list
./skjald site use example
./skjald status
./skjald doctor
```

Use existing absolute paths. For a site with only `content/blog`, use
`./skjald site add example "$root"`. The first site becomes active.
Article and micropost directories should be separate, non-overlapping trees.
They can live outside the Hugo root. Registration alone does not import content.

For a second site with news articles and no microposts, omit the last path:

```sh
news="$HOME/sites/news"
./skjald site add news "$news" "$news/content/news"
./skjald site use news
./skjald status
./skjald site use example
```

Configuration lives in `~/.config/skjald/config.json`. Set `SKJALD_HOME`
to an absolute directory to isolate a different configuration. `init` preserves
an existing file. To edit paths, change the corresponding `root`, `articles`
or `micro` string in `sites`. Use `""` for a disabled micropost directory.
This hides the dashboard section, counters and creation shortcuts, including
in Media and Calendar. The CLI keeps its existing output columns for scripts;
`list --micro` is empty and `micro` refuses to write on an article-only site.
The `active` string must match a site name. Keep only documented fields:
when saving, skjald serializes the known configuration fields.

## Custom draft fields

Add these properties to an individual site in `config.json`. This example
uses an article section for news with a singular `category` label.

```json
{
  "article_fields": [
    {"key": "group", "value": "news"},
    {"key": "category", "required": true}
  ],
  "micro_fields": [
    {"key": "channel", "value": "notes"}
  ]
}
```

In the dashboard press `n`, then Tab through the extra fields. Enter
checks required values before review. Use `j` / `k` to scroll a long review.
In the CLI, repeat `--field KEY=VALUE` to override defaults for one draft:

```sh
./skjald new "Open day" --field category=EVENTS --field group=news
```

Only configured keys are accepted. Use up to 64 ASCII letters, digits,
underscores or hyphens, beginning with a letter. Names must be unique
ignoring case, and overrides must use the configured spelling. Built-in
fields such as `draft`, `title`, `date` and `publishDate` are reserved.
Values are single-line strings written as quoted YAML. Empty optional values
are omitted. Defaults apply to new drafts only. Existing posts, imports and
other sites keep their own metadata.

## Write and edit

These commands write to the active site's configured content directories.
Check `./skjald status` before creating your first draft.

```sh
./skjald new "Æbler på Østerbro" --tags "Mad, København" --edit
./skjald new "Weekend" --slug weekend-i-aarhus --categories Rejser --description "A weekend away"
./skjald micro "På vej til Aarhus" --expires 7d
./skjald micro "Ved havet" --image ./photo.jpg
./skjald new "Min have" --image ./cover.jpg
./skjald edit aebler-paa-oesterbro
```

`new` creates `<articles>/<slug>/index.md`. The slug lowercases ASCII,
converts æ/ø/å to ae/oe/aa and joins groups of letters or digits with `-`.
`micro` creates `<micro>/YYYY-MM-DD-HHMMSS.md` or a timestamped page bundle
when a photo is supplied. It chooses the next number
above existing `Microposts #N` and `Korte noter #N` titles. A path collision
stops creation. Both commands set `draft: true`, including when `--publish`
is supplied. `--publish` and `--expires` accept RFC 3339 timestamps such as
`2027-06-10T09:00:00+02:00`. Relative expiry such as `7d` means seven
24-hour periods from creation. These options only set metadata.

`edit` accepts an exact title, bundle directory name, single-file name or
absolute path from `list`. Resolve ambiguous names with the absolute path.
Existing files go directly to the editor so unknown fields and comments
stay under your control. `--edit` opens a newly created draft. If the
editor fails, the draft remains on disk.

Optional fields inside each object in `sites`:

```json
{
  "editor": ["nvim"],
  "timezone": "Europe/Copenhagen",
  "author": "Example Author",
  "image": "/images/image-placeholder.png"
}
```

Use an IANA timezone available in the system zoneinfo database. The default
is `Europe/Copenhagen`. Author and image default to empty strings for articles.
`editor` is a trusted executable and argument array. Use `["vim"]`,
`["code"]` (adds `--wait`), `["system"]`, `["obsidian"]` (for files already
inside a vault), or a custom array like `["nvim", "--clean"]`. The file path
is appended as a single argument. With no editor configured, skjald tries
`VISUAL`, `EDITOR`, then `nvim`. Environment values split on spaces; use the
array for arguments with spaces. No shell is invoked. For GUI openers that
return immediately, press `r` after saving.

## Import notes and images

The default `source` is `hugo`. To enable imports, add these fields to the
site in `config.json`, substituting your own absolute directories:

```json
{
  "source": "obsidian",
  "notes": "/path/to/vault/Blog",
  "assets": "/path/to/vault/Assets",
  "image_format": "webp",
  "image_width": 2048,
  "image_quality": 85
}
```

Use `"source": "markdown"` for ordinary Markdown and omit `assets` if photos
live beside notes. Keep the notes tree separate from the Hugo destination.
Source selection does not change the editor. New posts still go directly to
the configured Hugo directories.

```sh
./skjald source list
./skjald sync
./skjald sync "Trips/Ærø.md" --dry-run
./skjald sync "Trips/Ærø.md" --apply
```

`sync` lists notes. Supply an exact relative note name to preview one
operation. In the dashboard press `i`, select a note and press Enter.
Scroll with `j` / `k`, jump with `g` / `G`, or cancel with Esc.
Lowercase `y` imports a new note only.

| Status | Meaning |
| --- | --- |
| `new` | No matching destination. Preview checks metadata and images. |
| `untracked` | Both files exist without a recorded baseline. Compare them first. |
| `source` / `hugo` | Only the named side changed since the last sync. |
| `conflict` | Both sides changed. Review both before choosing a direction. |
| `clean` | Neither side changed since the last accepted pair. |
| `review` / `blocked` | Resolve duplicate titles, ambiguous slugs, missing files or other issues manually. |

### Synchronize an existing pair

The review shows both files and the proposed result. Choose one action:

| Action | Dashboard during review | CLI preview |
| --- | --- | --- |
| Keep both as the new baseline | `l` | `./skjald sync "Note.md" --link` |
| Replace the Hugo article with a draft | Default | `./skjald sync "Note.md"` |
| Replace the source note with Markdown from Hugo | `r` | `./skjald sync "Note.md" --reverse` |

Confirm the displayed choice with uppercase `Y`. On the CLI, repeat the
preview command with `--apply --approve TOKEN`, using the token printed for
that direction and version pair. Changed files require a new review. To merge
manually, edit the files first, then review and link the finished versions.

**Forward sync sets `draft: true` even for a published article.** This
excludes it from the next production build until you change the flag.
Reverse sync keeps Hugo's draft setting, uses Markdown image links and
copies recognized local images beside the note. It does not reconstruct
Obsidian embeds. Replacement saves the previous Markdown under `backups/`
beside `config.json`. To undo, inspect that copy, restore its contents in
your editor and review the pair again. Protect this directory as private.
Existing image files are retained. Sync never publishes or propagates deletions.

Imports support plain UTF-8 Markdown and YAML front matter. The note path
determines the bundle name. Existing `draft` is replaced with `true` in
the imported copy. Local Markdown images, simple YAML `image` and `images`
fields, and Obsidian `![[photo.jpg|Caption]]` embeds become bundle resources.
Use `![[photo.jpg|cover]]` for a cover without an inline copy. A first
embedded photo can replace the default placeholder. HTTP(S) Markdown
links and site `/images/` paths stay external. No remote images are fetched.

Install ImageMagick 7 (`magick`) for WebP conversion. By default, photos
are auto-oriented, shrunk to fit 2048 × 2048 without enlargement, stripped
of metadata and encoded at quality 85. Set `image_width` (1–16384) and
`image_quality` (1–100) per site. `image_format: "original"` copies files
unchanged. GIFs are always copied to preserve animation. Unconverted files
may include location metadata. Original files always remain at their source.
`--image` accepts one local file per new post, used as an article cover or
inline micropost image. Imports may include multiple images.

### Media library

Press `M` for images in the configured article, micropost, note and asset
folders and the site's `static/` and `assets/` trees. Search with `/`,
finish the query with Enter and select with `j` / `k`. Press `n` or `m`
to start an article or micropost with the selected path in its Image field.
Saving uses the site's copy or WebP settings. The original remains in place.
`./skjald media` or `./skjald media "photo"` lists origin, bytes and path.

## Publishing statistics

Press `T` or open **Statistics**. Use `[` and `]` to change the chart year,
`j` / `k` to select a month or event, Tab to switch between the chart and
upcoming events, and Enter to open the calendar. `t` selects the current
month. `r` reloads the site.

```sh
./skjald stats
./skjald stats 2025
```

Only the monthly chart and annual totals follow the selected year. Current
status, upcoming events and the comparison of the last 30 calendar days
(including today) with the preceding 30 use the site's local date.
Each post counts once, on `publishDate` or `date`, including posts that
later expired. Drafts and future posts are excluded from publication counts.
Missing or invalid timing and unusable metadata appear under Unknown.
Statistics use local content, so they cannot confirm a deployment or measure
visits. Opening statistics never runs a build or schedules a job.

## Calendar and scheduling

Press `C` for a Monday-first calendar in the active site's timezone. The
agenda shows articles, microposts and expiry events. `•` marks one event,
`+` marks several. On a short terminal the agenda takes priority over the grid.
Press `r` to refresh the clock and reread the site.

| Key | Action |
| --- | --- |
| `h` / `l`, `j` / `k` | Move a day or a week; arrow keys also work |
| `[` / `]`, `t` | Previous / next month, today |
| Tab, Enter | Select the next event, open details |
| `n` / `m` | Create an article or micropost draft with the selected day at 09:00 |
| `D` | Pick an existing draft for the selected date |
| `S` | Schedule or move a draft or future post; sets `draft: false` |
| `U` | Remove the publication time and return to draft |
| `X` / `R` | Set or remove expiry; removing expiry may restore an expired post |

Scheduling keys also work on focused post lists. In the time field, Tab
clears the suggestion. Enter a local `YYYY-MM-DD HH:MM` or RFC 3339 timestamp.
For repeated times when summer time ends, supply an explicit offset.
Nonexistent local times are rejected. Press Enter to review the diff,
`y` to save or Esc to cancel. New drafts stay private until scheduled.

```sh
./skjald schedule list
./skjald schedule set example '2030-07-02 09:00'
./skjald schedule set example '2030-07-02 09:00' --apply --approve TOKEN
./skjald schedule expire example '2030-07-12 23:59'
./skjald schedule clear example
./skjald schedule cancel example
```

Each CLI change defaults to preview. Repeat it with the approval token
for that change. Scheduling shares backups, history and undo with `fix`.
Use `./skjald fix --history` or `./skjald fix --undo` to review them.
Edits support simple YAML front matter. Use your editor for other formats.

Calendar status is inferred from `draft`, `publishDate` (falling back to
`date`) and `expiryDate`. It does not verify the live site or custom Hugo
date mappings. Match the Hugo timezone to the site setting for local dates.
Undated or invalid timestamps are counted separately. **Rebuild and deploy
manually at publication and expiry.** No background scheduler is installed.

## Fix warnings

Press `W` to open Warnings. Use `j` / `k` to select a post. The panel
shows its highest-priority finding and suggests a repair. After each change
skjald scans the site again, which may uncover another issue on the same post.

| Key in Warnings | Action |
| --- | --- |
| `f` | Preview a repair for the selected post |
| `F` | Review all automatic repairs across the site, including outside a search |
| `e` | Open the original in your editor for manual work |
| `i` | Review ignoring this finding until the content changes |
| `L` | View repair history and backup paths |
| `u` | Preview undo of the most recent active batch or ignore action |

Review additions in green and removals in red. Scroll with `j` / `k`.
In a single metadata review, `e` opens a temporary suggestion in a waiting
editor such as Neovim. Save, exit the editor, and check the new diff.
Press `y` to confirm or Esc to cancel. Editing the original directly with
`e` outside review bypasses the repair backup and undo mechanism.

```sh
./skjald warnings
./skjald fix --dry-run
./skjald fix raspberry-pi
./skjald fix raspberry-pi --apply --approve TOKEN
./skjald fix --all
./skjald fix example --image /absolute/path/photo.jpg
./skjald fix example --ignore
./skjald fix --history
./skjald fix --undo
```

By default the CLI previews changes. Repeat the same operation with
`--apply --approve TOKEN` using the token from that preview. Use `--all`
explicitly to apply a batch. No repairs trigger Git or publishing.

- New headers for empty or headerless posts set `draft: true`. Dates come
  from a valid leading `YYYY-MM-DD` or the last modification in the site's
  timezone. Check the date before approval.
- Simple YAML titles, dates, invalid draft flags and duplicate draft slugs
  can be repaired. Ambiguous headers, invalid text, conflicts between
  published slugs and complex metadata need manual review.
- For a missing local image in a page bundle, `f` opens Media with matching
  filenames first. Select a replacement with Enter and review the new link.
  Only single, simple filename references are eligible. Undo restores the
  Markdown and keeps copied images.
- Errors block builds and cannot be ignored. Warnings are shown during
  publication review. Info includes missing dates. Ignores are local to the
  site and exact file contents. History and backups are beside `config.json`.
  Undo stops if a repaired file has since changed. A batch writes one file
  at a time; check history after any interruption.

## Preview, build and publish

```sh
./skjald preview
./skjald build
./skjald publish --dry-run
./skjald deploy --dry-run
./skjald history
```

`preview` runs Hugo on 127.0.0.1:1313 with drafts. Press Enter in the
terminal to stop it. `build` creates a fresh minified site under `builds/`
beside `config.json` and prints its path. Remove old builds manually.
Production builds exclude drafts, future and expired posts. To release a
draft, edit its front matter first. Publishing leaves draft flags unchanged.

Add a `publishing` object to the site in `config.json`. For example:

```json
{
  "publishing": {
    "branch": "main",
    "commit": true,
    "push": true,
    "remote": "origin",
    "method": "rsync",
    "target": "user@example.org:~/website",
    "port": 22,
    "delete": false,
    "required": ["index.html", "sitemap.xml"],
    "preview_port": 1313
  }
}
```

`publish` checks Git, builds from the working tree, checks required files
and shows planned transfers. After approval it runs the enabled steps in
order: commit, push, deploy. `deploy` skips Git writes. Both commands with
`--dry-run` stop before approval. **An rsync dry-run contacts the destination**
and requires an authenticated SSH connection with a known host key. Hugo
may update caches, and skjald records the result locally.

For a live run use `./skjald publish` or `./skjald deploy`. Type `git example`
to approve the planned Git changes and `deploy example` to approve the
transfer or deployment script, replacing `example` with the exact site name.
Only planned steps prompt. All approvals are collected before the first
Git write or deployment. Enter alone at either prompt cancels both.
Skjald highlights changed Markdown drafts it can identify. Review the
whole file list: other formats, assets and drafts from earlier commits
can also be exposed by a push, even when excluded from the built site.
A failure stops subsequent steps. Inspect `history`
before retrying: completed commits, pushes and transfers are not rolled back.

- Git writes default to off and require a branch. Automatic commits include
  **all** changes in `content/`, including drafts and deletions. Already staged
  content blocks automatic commits. Other staged paths stay staged. Push
  sends the branch to the named remote, including earlier unpushed commits.
- `method` defaults to `none` (Git only). `local` uses rsync to an existing
  absolute directory outside the site. `rsync` uses SSH. Only enable `delete`
  for a dedicated remote directory: extra files are removed, with deletion
  protection for `.well-known/acme-challenge/`.
- For `script`, supply `script` as an argument array starting with an
  absolute executable path. The temporary build directory is appended as
  the last argument. Scripts are skipped during dry-run. Use trusted scripts.
- `required` defaults to `["index.html"]`. Optional `layout_dir` replaces
  Hugo's project layout directory for preview and build. Theme layouts still
  apply. Check for project templates before enabling this override.

## Interactive dashboard

After registering a site, run `./skjald` in a terminal. With redirected input
or output it prints usage instead. The dashboard shows the active site,
Git branch and working tree state, post counts and a list ordered by the
front matter date string. `D` means draft, `µ` marks a micropost and `!`
indicates a warning. A warning takes precedence over other markers.

### Quick actions and search

Press `Ctrl+P`, type part of a command such as `calendar` or `new`, then
press Enter. Use ↑/↓ to select or Esc to close. Commands follow the same
review and confirmation steps as their keyboard shortcuts.

The dashboard shows up to two upcoming publication or expiry events.
Press `o` to sort by file modification time and show the edit dates.
Press it again for front matter dates. Modification times are read on
first use and cached until the site reloads. `r` reloads from disk.

Press `/` to search the current section. Combine a text phrase with
filters in any order, or use the same query on the command line:

```sh
./skjald search 'tag:travel date:2026-03 coast'
./skjald search 'category:"Open Day" status:draft'
./skjald search 'author:"Anne B" status:scheduled'
```

`tag:`, `category:` and `author:` match whole values, including entries
in lists. Use quotes for spaces. Repeat a tag to require both tags.
`date:` matches the start of the post's `date` string. `status:` accepts
`draft`, `published`, `scheduled`, `expired`, `unknown` or `warning`.
Publication status follows the local calendar, not deployment history.
Use Enter to keep a filter or Esc to clear it.

### Edit metadata

Select a post and press `a`. Tab through title, slug, author, tags,
categories, draft status and image reference. Use Ctrl-U to clear a text
field, commas for lists and ←/→ to change draft status. The image field
changes the reference only. Removing draft status can make a post eligible
for the next Hugo build.

Enter shows the diff. Press `y` to save or Esc to cancel. The original is
backed up under `backups/` in the configuration directory. To review undo
of the **latest** change in the site's shared repair history, press `W`
then `u`. A changed file stops the write or undo. Use `e` for TOML, JSON,
complex YAML or comments on the edited field.

### Categories and tags

Select **Categories** below **Drafts** in the sidebar and press Enter,
or use `c` for Categories and `K` for Tags. Both use the current site's
indexed articles, drafts and microposts. Select **Uncategorized** or
**Multiple** with ↑/↓, then Tab to the posts. `/` searches posts.
Space toggles a post, `A` adds all visible results, and `0` clears the
selection. Selected posts stay selected across filters.

- `a` adds names without removing existing values. Choose with Space or
  press `n` to enter a new name. `r` removes names. `p` replaces the list.
- `m` renames or merges names **across the entire site**, regardless of
  the post selection. Mark source names with Space, press Enter, then
  enter the target. Capitalization is preserved.
- In Tags, `v` moves chosen tags to categories on selected posts. It removes
  those tags and keeps unrelated tags and existing categories.

Enter starts review. Scroll with `j`/`k`, then press `y` to save or Esc to
cancel. `W` then `u` reviews undo for the latest batch. Writes use local
backups. Complex YAML, TOML and JSON can
appear in the overview but require manual editing. A scalar `category`
can hold one value. A blocked change stops the proposal before approval.

Press `E`, then PgUp for **Taxonomies**. Defaults enable both fields and
allow multiple categories. Each site can hide either field, require a
category, limit categories to one and prefill new drafts. Disabled fields
remain in existing posts. These settings do not change Hugo configuration.

#### Save categories to Hugo and notes

On sites with Obsidian or Markdown notes, **Category sync** under
`E` → PgUp → **Taxonomies** controls category changes from Categories,
quick categorization, tag conversion and the metadata editor:

- **Ask every time** (default): `b` for both files or `h` for Hugo only.
- **Hugo and Obsidian** (or **Hugo and notes**): review both together.
- **Hugo only**: leave notes unchanged.

Check the destination and file paths above each diff before pressing `y`.
Only categories are mirrored. Each file keeps its own body, tags, links,
line endings and existing simple YAML list style. Empty lists use `[]`.
Both originals are backed up before paired edits. Each replacement is atomic
individually; after an interruption check both files and repair history.

Paired edits require an unambiguous source note and Hugo `index.md` bundle
using the same mapping as note sync. Mismatched categories or conflicting
edits stop the operation. For standalone Hugo posts, choose Hugo only.

**Already added a category in Hugo?** In Categories, mark the post with
Space, press `b`, select the missing category with Space and press Enter.
Review the note diff and press `y`. This explicit copy adds only the
chosen categories already present in each selected Hugo post. It preserves
other categories and leaves Hugo untouched. It never resolves outstanding
full-note sync differences automatically.

#### Preview and suggestions

At 108 columns, Categories shows groups, posts and a Markdown preview side
by side. At 19 rows or more, local covers can appear above the text. Press
`P` for a wider preview, including on small screens. Press `?` for help
with the current view and `Esc` to return.

Press `s` in Categories for up to three suggestions. The first request
indexes words from categorized posts on the current site. Titles and tags
carry more weight than body text. Shared words appear beside each suggestion.
Existing tags can inform suggestions even if the Tags field is hidden.
The index stays in memory. Nothing is sent to a service.

When creating an article or micropost, type part of a category name.
Prefix matches come first, followed by other matches. Use ↑/↓ to select,
Tab to insert the original spelling, or → to keep what you typed and move
on. Type a comma to start another category.

#### Quick categorization

1. Press `c`, then `q`. The queue includes uncategorized posts in the
   current results. If you selected posts, only matching selections enter
   the queue. Create a first category with `n` if the site has none.
2. Press a displayed number to assign one category and advance. Most-used
   categories come first. Use `[` / `]` for more, `s` to take the top
   suggestion, → to skip, ← to go back and `0` to clear the current choice.
3. Enter reviews all pending changes. Esc from review returns to the queue
   with your choices intact. Press `y` in review to save the batch with
   backups. From the dashboard, `W` then `u` reviews undo.

To leave the queue without saving, press Esc and confirm discarding any
pending choices. No posts are published.

#### Category health and statistics

In Categories, `H` shows missing and multiple categories, posts with
tags but no categories, categories used once and possible spelling
variants. Inspect these before using `m` to merge. The checks never merge
names automatically.

`T` ranks categories by post count and shows their share and latest
dated post. Use `[` / `]` to cycle through years. Counts include drafts
and microposts. Each category counts once per post, so percentages may
overlap. Undated posts count only in **All years**. An **inactive** label
means the latest recorded post date is more than 365 days old.

### Open a post folder or move a post to Trash

Focus a post list with `l` or Enter and select a draft, article or micropost.
Press `O` (capital O) to reveal the Markdown file in Finder on macOS, or
open its folder with `xdg-open` on Linux. Press `r` after manual changes.

Press `x` to review a move to the system Trash. For a standalone `.md`
file, only that file moves. For a Hugo leaf bundle, the **entire folder**
moves, including `index.md` and the listed images. Use ↑/↓ to review the
files. Esc cancels. Type `TRASH` and press Enter to confirm. If the files
change during review, the move stops. Inspect complex bundles, linked files
or oversized files manually with `O`.

This requires macOS 15+ (`/usr/bin/trash`) or Linux with `gio trash`.
There is no permanent deletion fallback. Restore from the system Trash.
This only affects local Hugo content. A separate Obsidian source remains,
and removing a published post from the live site requires a rebuild and
deployment.

### Favorites and site overview

Press `*` on a post to pin it at the top of the dashboard's date view.
Press `z` to show only favorite posts, then `z` again to return. In Sites
(`s`), `*` pins a site. Favorites use post paths and registered site names
in the private `favorites.json` file. Re-pin after moving a file or renaming
a site.

Press `B` for counts and Git status across registered sites. The active
site uses its loaded snapshot; other sites are scanned on demand. Totals
exclude unreadable sites. Use ↑/↓ to select, Space for details and Enter
to switch sites. Esc returns without switching.

### Image audit

Press `I` from the dashboard or Media to scan. Use ↑/↓ to select and
Space to preview an image. The report lists possible unused images,
matches same-size files by SHA-256 and flags empty Markdown alt text.
It skips hard-linked images and images larger than 64 MiB.

Duplicate counts are split between **Hugo**, **Obsidian** (or **Notes**)
and **Shared**. For example, two identical files on each side count as
one Hugo copy, one notes copy and one shared copy. These byte totals
describe duplication. **Potential** counts only eligible Hugo files, once
per path, excluding shared copies and external notes. It estimates logical
file sizes; actual disk savings depend on the filesystem and backups.

Treat **No reference** as a prompt to investigate. The scan checks
filenames in local content, configuration, theme and layout files, styles,
data and configured notes. It cannot reliably detect generated names,
template globs, external sites or every shortcode. Reused filenames can
hide unused copies. No remote images are downloaded.

### Quarantine and restore

1. Select a **No reference** candidate. Press `x`, review the path, type
   `MOVE` and press Enter. The scan runs again before moving the file.
2. Check the site with a local preview or build. Open quarantine with `Q`.
   To restore a file press `r`, type `RESTORE` and press Enter. Restore
   requires the original folder and refuses to overwrite an existing path.
3. Quarantine still uses disk space. Only after checking your backups,
   press `D` on a quarantined file, type `DELETE` and press Enter to
   permanently remove that one file. This cannot be undone. Esc cancels
   any confirmation. `Q` switches between quarantine and the audit.

Keep the configuration directory outside your site and notes, on the same
filesystem as the images. Keep the private `quarantine-*` directories and
their JSON receipts together. If a move is interrupted, inspect both paths
before removing anything. No automatic cleanup runs.

### Preview pane

The right pane follows the selected post or image. At 100 columns and 13
rows you can see navigation, list and preview together. At 72–99 columns,
press `l` to focus the post list and make room for the preview. Press
Space to hide or restore the pane. In Media (`M`), Enter opens a larger
preview even on narrow screens. Move with `j` / `k` while enlarged.

Post previews preserve paragraphs and format common Markdown headings,
lists, emphasis, links, quotes and code. Press `PgDn` from the dashboard
or Enter in a focused post list to read the full text. Scroll with ↑/↓,
`j`/`k` or PgUp/PgDn. Use `g`/`G` for the start/end, Tab for the file path
and scheduling details, and Esc to go back.

With at least 19 rows, a local `image` or first simple inline photo
beside the post can appear above the text. Use `v` to see the Hugo theme,
shortcodes and full site layout. Image previews require ImageMagick 7 (`magick`) and show the
first frame. Remote images are never downloaded.

Kitty, Ghostty and Rex use the Kitty Graphics Protocol when detected in a
direct terminal session. The Media pane shows `Kitty` when using this mode.
Previews are sent as PNGs up to 1440 × 1100 pixels. Press Enter to enlarge.
Other terminals and multiplexers such as tmux default to colored cells,
with text shading in monochrome. If detection fails, run directly in a
compatible terminal and select the renderer explicitly:

```sh
SKJALD_GRAPHICS=kitty ./skjald
SKJALD_GRAPHICS=cells ./skjald
```

### Keyboard shortcuts

Press uppercase `V` on the dashboard or choose **User guide** from `Ctrl+P`.
Use `/` to search chapter titles and text, arrows to select and Enter to read.
Use `[` and `]` for the previous or next result. Esc returns to the list.
The [English](manual-en.md) and [Danish](manual-da.md) chapters are bundled
in the executable. Lowercase `v` still starts the Hugo preview.

| Key | Action |
| --- | --- |
| `j` / `k` or ↓ / ↑ | Move between sections, posts or settings |
| `l` / `h` or → / ← | Enter the selected panel or go back |
| `Enter` | Focus a panel, read a selected post or change a setting |
| `PgDn` | Open the reader directly or move down one page |
| `n` / `m` | Start an article or micropost |
| `e` | Open the selected post in your configured editor |
| `O` / `x` | Reveal the selected post in the file manager / review moving it to Trash |
| `i` / `M` | Compare and sync notes / browse the media library |
| `C` / `T` | Open the calendar / publishing statistics |
| `W` | Open Warnings and review repairs |
| `Space` | Toggle the preview pane for this session |
| `Enter` in Media | Enlarge the selected image or return to the list |
| `v` / `b` | Preview with drafts / build locally |
| `d` / `p` | Review a dry-run / start publication review; Enter continues |
| `H` | Open deployment history; Enter shows details |
| `/` | Search within the section; use Dashboard to search everything |
| `Ctrl+P` | Find a command |
| `V` / `Ctrl+L` | Open the offline guide / change language |
| `a` | Edit selected post metadata |
| `c` / `K` | Open Categories / Tags |
| `*` / `z` | Pin a post or site / toggle favorite posts |
| `B` / `I` | All sites / image audit |
| `Q` | Open image quarantine |
| `o` | Toggle recently edited / latest by date on the dashboard |
| `Esc` | Cancel search, dismiss details, clear a filter or go back |
| `s` | Choose a site with ↑ / ↓ and Enter; saves the active site |
| `A` / `E` | Add a site / edit the active site |
| `r` | Reload posts and Git information from disk |
| `?` / `q` | Toggle help / quit (outside text input) |

In the draft form, type the article title or micropost text. The optional
Image field takes a local path without shell quotes. Use Tab or
↑ / ↓ to change fields. Press Enter to review, then Enter to save or `e`
to save and open the editor. Esc returns from review or discards the
unsaved form. Fields are single-line; use your editor for the article body
and longer text. Newlines in pasted form values become spaces.

Below 66 columns or 13 rows, the sidebar collapses. Use `h` to return
to section navigation, then `j` / `k` to change the section. The minimum
size is 32 × 8. Use a larger window to see more of the help or preview.

Choose **Settings → Language** and press Enter to switch between English
(default) and Danish. `Ctrl+L` also switches languages on the dashboard
and during initial setup. Exit normally to save dashboard preferences;
in setup, save the site to keep the choice. `skjald language da` and
`skjald language en` save immediately, even before first use. The choice
applies to all sites in the same `SKJALD_HOME` via `appearance.json`.
Shortcuts, CLI syntax, search operators and typed confirmations stay the same.
Some diagnostics and command output remain in English.

Settings offers Catppuccin Mocha (default), Catppuccin Latte and Nord.
Disable the sidebar icons if your terminal font lacks Nerd Font glyphs.
Changes are saved on exit, reload or site switch in `appearance.json` beside
`config.json`, for example `{"theme":"mocha","icons":false}`. A non-empty
`NO_COLOR` disables colors.

## Explore from the CLI

```sh
./skjald list
./skjald list --drafts
./skjald list --micro
./skjald search "raspberry"
./skjald search "blåbær" --micro --drafts
```

Rows are tab-separated: kind, flag (`draft`, `!` for a warning, or `-`),
date, title and absolute path. Search covers raw Markdown (including metadata)
and file or bundle names, ignoring case for ASCII and Æ, Ø, Å.
Results are ordered by path. `status` counts files, including those with
warnings. Drafts are a subset of those counts. A missing draft flag does
not establish that a post is live.

`doctor` prints warning paths and returns 1 for content warnings, missing
tools or a missing Git branch. It checks Hugo and Git versions and reads
the current branch. It does not validate the site's rendered output.

See [architecture and limitations](architecture.md), the
[roadmap](../ROADMAP.md), [contributing guide](../CONTRIBUTING.md) and
[security policy](../SECURITY.md). Licensed under [MIT](../LICENSE).
