#!/usr/bin/env bash
# Install tested upstream tools for the ephemeral Linux CI runner only.
set -euo pipefail
cd "${RUNNER_TEMP:?}"
case "$(uname -m)" in
  x86_64)
    hugo=amd64
    magick=x64
    hugo_sum=16439f42ec6eb3699bbb8bfdde29e18211c7287a096246136b0d50cccc0a7195
    magick_sum=e737c5e9e1ebf5a86e7b067be32cd4e27f99599985f0ba286542d80f645e473d ;;
  aarch64)
    hugo=arm64
    magick=arm64
    hugo_sum=95462a0013d65b6b149cd093eb0aa56889e08fc04e11736dea59cfaf756d29ee
    magick_sum=ae2a7cf5dd6524f514b49c2555766f91228d10ee45b8a39d98cca3fc6fb43c38 ;;
  *) exit 1 ;;
esac
mkdir tools
curl -fsSL --retry 3 "https://github.com/gohugoio/hugo/releases/download/v0.153.5/hugo_0.153.5_linux-$hugo.tar.gz" -o hugo.tar.gz
curl -fsSL --retry 3 "https://github.com/ImageMagick/ImageMagick/releases/download/7.1.2-39/ImageMagick-7.1.2-39-portable-Q16-linux-$magick.tar.xz" -o magick.tar.xz
echo "$hugo_sum  hugo.tar.gz" | sha256sum -c -
echo "$magick_sum  magick.tar.xz" | sha256sum -c -
tar -xJf magick.tar.xz --strip-components=1 -C tools
tar -xzf hugo.tar.gz -C tools/bin hugo
echo "$RUNNER_TEMP/tools/bin" >> "$GITHUB_PATH"
echo "MAGICK_HOME=$RUNNER_TEMP/tools" >> "$GITHUB_ENV"
