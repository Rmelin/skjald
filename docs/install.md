# Install skjald

## Install a release

Choose the archive matching `uname -s` and `uname -m`, plus `SHA256SUMS`
from the same GitHub release. The Linux archives target Ubuntu 24.04
on x86-64 or ARM64. The macOS archive targets Apple Silicon on macOS 15.
The binaries are unsigned and the macOS binary is not notarized. If local
security policy prevents execution, use the source build below.

From the download directory, set `platform` to `macos-arm64`, `linux-arm64`
or `linux-x86_64`. This verifies the selected archive before extraction
and refuses to reuse an existing destination directory.

```sh
platform=macos-arm64
version=0.1.0-alpha.1  # Match the downloaded release.
name="skjald-$version-$platform"
(
  set -eu
  awk -v file="$name.tar.gz" '$2 == file' SHA256SUMS | shasum -a 256 -c -
  mkdir "$name"
  tar -xzf "$name.tar.gz" -C "$name" --strip-components=1
  "./$name/skjald" --version
)
```

On Linux you can substitute `sha256sum -c -` for `shasum -a 256 -c -`.
Checksums detect corrupted downloads. They cannot authenticate the publisher
if both downloads are compromised. Use the binary in the extracted directory
or copy it using step 3 below. Skip to step 4 for runtime tools.

## Build from source

Run these commands from the root of a trusted source checkout. No system
installation is needed. The executable runs independently of the compiler.

## 1. Prepare the host

- **Apple Silicon, macOS 15 or later:** install Xcode Command Line Tools
  with `xcode-select --install`. Git, curl and Clang must be on your path.
- **Ubuntu 24.04, x86-64 or ARM64:** install the build tools and timezone database:

  ```sh
  sudo apt update
  sudo apt install clang git curl ca-certificates tar python3 tzdata
  ```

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

Continue with [Register a site](guide.md#register-a-site). Keep
`SKJALD_HOME` outside site repositories. To remove a local installation,
remove only the executable and the dedicated compiler directory you created.
Keep your settings, repair backups and sync history until you have reviewed them.
