# Contributing to skjald

Start with the [installation guide](docs/install.md). For a larger change,
describe the user workflow and the expected result before opening a PR.
Keep the technical reference in English. Provide Danish and English
interface text and user guide chapters.

## Local checks

Run from the checkout root with Blood 0.0.26:

```sh
blood pkg fetch
blood check
blood lint
blood test
blood test --engine native
blood build -o skjald
python3 tests/install.py
python3 tests/sync.py
```

Run the integration tests for anything you change. With Hugo, ImageMagick 7,
tmux, Git, Python 3 and rsync installed:

```sh
python3 tests/preview.py
python3 tests/setup.py
python3 tests/workflow.py
python3 tests/taxonomy.py
python3 tests/category_sync.py
python3 tests/quarantine.py
python3 tests/kitty.py
python3 tests/repairs.py
python3 tests/schedule.py
python3 tests/publishing.py
```

The publishing tests use temporary directories, a local Git remote and
simulated SSH. Never use a live site, credentials or a real deployment
script in a test. Keep CLI and dashboard behavior in the same core functions.
Changes that replace content need tests for cancellation and intervening edits.

## Before submitting

- Include a regression test and mention the platforms and commands tested.
- Run `git diff --cached --check` and inspect the staged files, including
  generated assets. Exclude site settings, vaults, build output and backups.
- Use `python3 scripts/demo.py` for examples. After building, run
  `python3 -B scripts/capture.py --gif` to refresh the four screenshots
  and tour with tmux, rsvg-convert and ImageMagick. Omit `--gif` for SVG only.
  Update `docs/version.svg` alongside the source version.
- For security concerns, follow [SECURITY.md](SECURITY.md).

## User guides

Edit `docs/manual-da.md` and `docs/manual-en.md` together, then run
`python3 scripts/manual.py` to refresh `manual_text.blood` before building.
CI checks the embedded chapters with `python3 scripts/manual.py --check`.
