# Install skjald from source

Run these commands from the root of a trusted source checkout. No system
installation is needed. The executable runs independently of the compiler.

## 1. Prepare the host

- **Apple Silicon, macOS 15 or later:** install Xcode Command Line Tools
  with `xcode-select --install`. Git, curl and Clang must be on your path.
- **Ubuntu 24.04, x86-64:** install the build tools and timezone database:

  ```sh
  sudo apt update
  sudo apt install clang git curl ca-certificates tar python3 tzdata
  ```

Linux ARM64 has an upstream compiler archive but has not been tested here.
See [Blood's host requirements](https://github.com/anomalyco/blood/tree/v0.0.26#get-started)
for supported CPUs. Native Windows builds are untested.

## 2. Install Blood 0.0.26

If `blood --version` already reports 0.0.26, skip this step. The helper
downloads the official archive, verifies its pinned SHA-256 digest, and
extracts it into a **new** directory. It leaves shell startup files alone.

```sh
tools="$HOME/.local/share/skjald/blood-0.0.26"
bash scripts/install-blood.sh "$tools"
export PATH="$tools:$PATH"
blood --version
```

In another shell, repeat the `tools=` and `export` lines to use that copy.
You can also install [Blood directly](https://github.com/anomalyco/blood/releases/tag/v0.0.26).

## 3. Build and verify

```sh
blood pkg fetch
blood check
blood test
blood build -o skjald
./skjald --version
python3 tests/install.py
```

`tests/install.py` copies the binary to a temporary directory, creates a
test site, checks draft creation and removes the test files. For an
interactive tour with sample content, run `python3 scripts/demo.py`.

To run `skjald` from any directory, first check whether an older copy
exists. The following commands skip an existing executable or symbolic link:

```sh
mkdir -p "$HOME/.local/bin"
dest="$HOME/.local/bin/skjald"
if [ ! -e "$dest" ] && [ ! -L "$dest" ]; then
  install -m 755 ./skjald "$dest"
fi
export PATH="$HOME/.local/bin:$PATH"
skjald --version
```

## 4. Choose runtime tools

| Feature | Tools |
| --- | --- |
| Site diagnostics, local preview and builds | Git and Hugo (use Extended if the site needs it) |
| Editor | A configured editor, `VISUAL`, `EDITOR`, or `nvim` |
| Image conversion and previews | ImageMagick 7 with `magick` and the required codecs |
| Remote transfers | rsync and SSH, only if configured |
| Demo and integration tests | Python 3, Git, tmux for terminal tests, plus the tools exercised |

On macOS with Homebrew, `brew install hugo imagemagick tmux rsync`
provides the integration tools. On Linux check `magick -version`: some
distributions package ImageMagick 6 without the `magick` executable.

Continue with [Register a site](../README.md#register-a-site). Keep
`SKJALD_HOME` outside site repositories. To remove a local installation,
remove only the executable and the dedicated compiler directory you created.
Keep your settings, repair backups and sync history until you have reviewed them.
