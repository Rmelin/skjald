# Skjald · User guide

Press `V` on the dashboard to open this guide. Search with `/`, select a chapter with the arrow keys and press `Enter`. `Esc` goes back. Press `?` in the dashboard for shortcuts specific to the current view.

## Get started

Find your existing Hugo site folder. It usually contains your Hugo configuration and `content/`.

1. Start `skjald`. Press `Ctrl+L` to change language. Enter a site name such as Travel and press `Tab`.
2. Enter the Hugo root, for example `~/sites/travel`. Press `Enter` to detect sections. Check the language if the site has several.
3. Choose the article directory, for example `content/en/blog`. Leave Microposts blank to disable them. Set a timezone such as `Europe/London`.
4. Press `Enter` outside the Hugo root field. Review the paths and press `y` to save. `Esc` goes back.

Use the arrow keys to select a post and `Enter` to read it. Setup leaves posts untouched and publishes nothing.

## Installation and updates

Run `uname -s` and `uname -m`. Select the archive for Apple Silicon on macOS 15+ or Ubuntu 24.04 on ARM64 or x86-64. Download `SHA256SUMS` from the same release.

Verify the archive before extraction. Run `shasum -a 256 FILENAME` on macOS or `sha256sum FILENAME` on Linux. Compare the entire digest with the line for your archive. Stop if they differ.

Extract into a new directory and run `./skjald --version` there. The executables are unsigned. Follow your computer's security policy. Use `./skjald` in place of `skjald` if the executable is outside your PATH.

Hugo powers previews and builds. Image previews require ImageMagick 7 (`magick`). Git provides repository status. Keep the previous executable until you have tested the update.

## Sites, language and appearance

`A` adds a site. `E` edits the active site. Use `Tab` between fields, `←` and `→` to choose, `Ctrl+U` to clear text and `PgUp` or `PgDn` to switch sections.

Press `s` to list sites and `Enter` to switch. `B` shows post counts, drafts, warnings and Git status across sites.

In Settings, `Enter` changes theme, icons or language. Disable icons if you see squares. `Ctrl+L` switches between Danish and English. Quit normally with `q` to save.

In the terminal, `skjald language da` and `skjald language en` save immediately. The language applies to all sites sharing this configuration.

## Write and edit a post

1. Press `n` for an article or `m` for a micropost if enabled.
2. Enter a title or text. `Tab` advances. Separate tags and categories with commas. Pick a category suggestion with the arrows and `Tab`, or press `→` to keep what you typed.
3. Optionally enter a local image path without quotes. Press `Enter` to review.
4. Press `Enter` to save or `e` to save and open your editor. Write the article body there.

On an existing post, `e` opens the original file. `a` edits metadata such as title, slug, author and draft status. Press `Enter` for a diff and `y` to save. Turning off draft status can include a post in the next build.

## Search, read and mark favorites

Press `/` on the dashboard to search all posts. Try `category:"Open Day" status:draft` or `tag:travel date:2026-03`. Operators such as `author:`, `date:` and `status:` are the same in both languages. `Enter` keeps the filter. `Esc` clears it.

`o` switches between recently modified and front matter dates. `*` pins a favorite, `z` shows only favorites. Press again to return. `r` reloads from disk.

`Space` toggles the preview pane. `PgDn` opens the full reader. Scroll with `j` and `k`, page with `PgUp` and `PgDn`, and use `Tab` for file details. `O` reveals the file in your file manager.

## Categories and tags

Open Categories with `c` or Tags with `K`. Choose a group such as Uncategorized. `Tab` moves to posts. `Space` selects one post, `A` selects all visible results and `0` clears the selection. Selections persist across filters.

`a` adds, `n` creates, `r` removes and `p` replaces the list. Select names with `Space`. Press `Enter`, review the changes and confirm with `y`. `m` renames or merges across the entire site, including outside your selection.

Try `s` for local suggestions or `q` for quick assignment to uncategorized posts. Pick a number, `→` to skip or `←` to go back. `Enter` reviews the batch. `P` expands the preview.

`H` shows possible duplicates. `T` shows statistics by year. In Tags, `v` moves chosen tags to categories and removes them from the tag list.

## Obsidian and Markdown

Press `E`. Choose `obsidian` or `markdown` under Source. Set the notes directory and optionally a separate assets directory. Keep notes separate from Hugo content. Drafts created with `n` still go directly to Hugo.

Press `i` on the dashboard. Select a note and press `Enter`. Check paths, text and images. Lowercase `y` imports a new note as a draft.

If both files exist, choose the direction. The default replaces the Hugo article with a draft, even if it was published. `r` replaces the note with Markdown from Hugo. `l` keeps both files and records them as the new comparison baseline.

Check the direction before confirming with uppercase `Y`. For conflicts, `Esc` lets you cancel, merge manually and review again.

## Copy only categories to notes

Example: Hugo has Python and Software. The note only has Python. You want to add Software without changing the note body.

1. Press `c`, move to the post with `Tab` and select it with `Space`.
2. Press `b`, select Software with `Space`, then press `Enter`.
3. Check that the diff shows only the intended change to the note. Press `y` to save.

Under `E` → `PgUp` → Category sync, choose whether to ask each time, save to both locations or update Hugo only. When prompted, `b` selects both and `h` selects Hugo only.

The note and Hugo `index.md` bundle must match unambiguously. Each file is saved separately. After an interruption check both files and the repair history.

## Images and quarantine

`M` opens the media library. Search with `/`, preview with `Space` and enlarge with `Enter`. `I` audits images. Shared copies in Hugo and Obsidian may be needed for synchronization.

No reference means Skjald found no link. A theme or external site might still use the image. Check the path manually.

1. Select an eligible Hugo file, press `x`, type `MOVE` and press `Enter`.
2. Check the local site with `v`. `Q` opens quarantine. To restore, press `r`, type `RESTORE` and press `Enter`.
3. Quarantine still uses disk space. After checking your backup, permanently remove one file with `D`, `DELETE` and `Enter`. This cannot be undone.

## Calendar, scheduling and statistics

`C` opens the calendar. Arrow keys move by day or week. `[` and `]` change months. `t` returns to today. `Tab` cycles through events on the selected day.

Press `D` from the calendar to choose a draft. On a selected post, `S` opens scheduling. Enter a future local time such as `2030-05-01 09:00`. Check the timezone. Review with `Enter` and save with `y`. This sets `draft: false`.

`U` cancels scheduling and returns the post to draft. `X` sets expiry. `R` removes expiry and can make a post visible again.

`T` shows statistics based on local metadata. Change years with `[` and `]`. Skjald does not run scheduled builds. Build and deploy manually at publication and expiry.

## Warnings, backups and undo

Open Warnings with `W`. Select a post and press `f`. Check removed and added lines. `y` confirms, `Esc` cancels. Uppercase `F` reviews all automatic fixes, even outside a search filter.

In Warnings, `L` shows history and backup paths. `u` previews undo for the latest action. Check which changes are included. `y` confirms. If files have changed since then, the operation stops.

Skjald stores backups under `backups/` in its configuration directory. Direct edits with `e` are outside this history.

On a dashboard post, `x` opens Trash review. The entire post folder may be included. Type `TRASH` and press `Enter` to confirm. Restore from the system Trash. A separate source note stays in place.

## Preview and publish

Press lowercase `v` to preview the site with drafts. Open the address printed by Hugo and press `Enter` to stop. `b` builds locally without drafts, future or expired posts.

Check the Git branch, destination and deployment method under `E`. Start with `d` and `Enter` for a dry run. An rsync dry run may connect over SSH.

`p` opens publication review. Check files and remote deletions. Git can include drafts and images even when Hugo leaves them out of the site. A push can also share earlier commits.

For a site called Travel, type `git Travel` to approve Git operations and `deploy Travel` to approve deployment. Only planned steps prompt. Press `Enter` without typing at either prompt to cancel both before any Git write or deployment. `H` shows history.

If a draft is missing from the built site, check draft status, publication date, expiry and timezone with `Tab` in the reader.

## Keyboard shortcuts

- `V` guide · `?` help · `Ctrl+P` commands · `Ctrl+L` language
- `↑↓` move · `→` open · `←` back · `Esc` cancel · `q` quit
- `n` article · `m` micropost · `e` editor · `a` metadata
- `/` search · `o` sort · `*` favorite · `z` favorites · `r` reload
- `Space` preview · `PgDn` read · `O` folder · `x` review Trash
- `c` categories · `K` tags · `i` notes · `M` media
- `I` image audit · `Q` quarantine · `W` warnings
- `C` calendar · `T` statistics · `S` schedule · `X` expiry
- `s` switch site · `B` all sites · `A` add · `E` edit
- `v` preview site · `b` build · `d` dry run · `p` publish · `H` history

These are dashboard shortcuts. Other views may assign different actions to the same keys. Check the bottom line or press `?`.

## Terminal commands

Run commands in your terminal. `skjald --help` lists the options. These examples leave posts unchanged:

```sh
skjald --version
skjald site list
skjald status
skjald doctor
skjald list --drafts
skjald search 'category:"Open Day"'
skjald source list
skjald schedule list
skjald stats 2026
skjald warnings
skjald history
```

To create a draft, first check the active site with `skjald status`. Then try `skjald new "My first trip" --categories Travel --edit`.

## Questions and troubleshooting

**Where is the menu?** Below 66 columns or 13 rows, the sidebar collapses. Press `h` then `j` or `k` to switch sections. Minimum size is 32 × 8.

**Where are my posts?** Clear search with `Esc`, toggle off favorites with `z` if active and press `r`. Check the active site and article folder with `E`. If a folder moved, run `skjald setup`.

**Why are images missing?** Check `magick -version` and the local path. Make the window taller. Try `SKJALD_GRAPHICS=cells skjald` for terminal graphics issues.

**Where are settings stored?** The default is `~/.config/skjald`. `SKJALD_HOME` can point to another absolute path. Keep this folder private and separate from Hugo and notes.

## Screenshots

![Dashboard with posts and preview](dashboard.svg)

[Reader](reader.svg) · [Calendar](calendar.svg) · [Statistics](statistics.svg) · [Short tour](tour.gif)

[Installation and source builds](install.md) · [Detailed reference](guide.md) · [Dansk](manual-da.md)
