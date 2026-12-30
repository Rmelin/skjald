#!/usr/bin/env bash
# Install only the pinned upstream release into a new directory.
set -euo pipefail
dest=${1:?Usage: bash scripts/install-blood.sh NEW_DIRECTORY}
version=0.0.26
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64)
    target=macos-arm64
    digest=d057a989731a975d68da322a5cee546b72dff5a0553ae9a7df0bf3cdbe2bf028 ;;
  Linux-x86_64)
    target=linux-x86_64
    digest=48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6 ;;
  Linux-aarch64|Linux-arm64)
    target=linux-arm64
    digest=5dfb7513c951b806aa32caf6c2bfedefd07e509571634624f5f27062ad219870 ;;
  *) echo "Unsupported platform. See Blood's installation guide." >&2; exit 1 ;;
esac
if [[ -e "$dest" || -L "$dest" ]]; then
  echo "Destination already exists: $dest" >&2
  exit 1
fi
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
url="https://github.com/anomalyco/blood/releases/download/v$version/blood-$version-$target.tar.gz"
curl --proto '=https' --fail --location --retry 3 --silent --show-error "$url" -o "$work/archive"
if command -v sha256sum >/dev/null; then
  sum=$(sha256sum "$work/archive")
else
  sum=$(shasum -a 256 "$work/archive")
fi
if [[ "${sum%% *}" != "$digest" ]]; then
  echo "Blood archive failed SHA-256 verification." >&2
  exit 1
fi
mkdir -p -- "$(dirname "$dest")"
mkdir -- "$dest"
tar -xzf "$work/archive" -C "$dest"
"$dest/blood" --version
