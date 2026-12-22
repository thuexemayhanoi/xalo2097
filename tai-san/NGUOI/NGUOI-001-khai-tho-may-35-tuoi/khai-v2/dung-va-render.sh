#!/bin/sh
# Rebuild original Khải and exactly three stills in a scratch directory.
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
REPO=$(git -C "$HERE" rev-parse --show-toplevel)
WORK=${1:-$(mktemp -d)}
mkdir -p "$WORK"; WORK=$(CDPATH= cd -- "$WORK" && pwd)
export XDG_CONFIG_HOME="$WORK/xdg"
export BLENDER_USER_CONFIG="$WORK/config"
export BLENDER_USER_EXTENSIONS="$WORK/config/extensions"
DATA="$BLENDER_USER_EXTENSIONS/.user/user_default/mpfb/data"
REV=3dd4b202ab5c2f1ac47e391d89302e0258ca3803
mkdir -p "$DATA" "$BLENDER_USER_EXTENSIONS/user_default"
if [ ! -d "$WORK/mpfb/.git" ]; then
    git init -q "$WORK/mpfb"
    git -C "$WORK/mpfb" remote add origin https://github.com/makehumancommunity/mpfb2.git
    git -C "$WORK/mpfb" fetch --depth=1 origin "$REV"
    git -C "$WORK/mpfb" checkout --detach "$REV"
fi
test "$(git -C "$WORK/mpfb" rev-parse HEAD)" = "$REV"
ln -sfn "$WORK/mpfb/src/mpfb" "$BLENDER_USER_EXTENSIONS/user_default/mpfb"
if [ ! -s "$WORK/mh-cc0.zip" ]; then
    curl -fLsS --retry 2 -o "$WORK/mh-cc0.zip.partial" https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip
    mv "$WORK/mh-cc0.zip.partial" "$WORK/mh-cc0.zip"
fi
printf '%s  %s\n' b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107 "$WORK/mh-cc0.zip" | sha256sum -c -
unzip -oq "$WORK/mh-cc0.zip" 'skins/middleage_asian_male/*' 'eyes/high-poly/*' 'eyes/materials/*' 'eyebrows/eyebrow001/*' 'eyelashes/eyelashes01/*' 'teeth/teeth_base/*' 'hair/short04/*' 'clothes/male_worksuit01/*' 'clothes/shoes04/*' -d "$DATA"
cp "$REPO/tai-san/MAY/MAY-001-trau-sat-dang-goc-xe-tai-doi-1998/v3/MAY-001.blend" "$WORK/trau.blend"
cp "$REPO/tai-san/CANH/CANH-001-gara-ngoai-o/v3/CANH-001.blend" "$WORK/gara.blend"
blender -b -t 4 --factory-startup --python-exit-code 1 --python "$HERE/build.py" -- --repo "$REPO" --out "$WORK/out"
for shot in can-mat toan-than gara; do
    blender -b "$WORK/out/Khai.blend" -t 4 --python-exit-code 1 --python "$HERE/render.py" -- "$WORK/out" "$shot" 1920
done
# Optional: same CPU denoising used on the review JPGs (requires numpy and Pillow).
if [ -n "${OIDN_DENOISE:-}" ]; then
    for shot in can-mat toan-than gara; do
        python "$HERE/oidn_post.py" "$OIDN_DENOISE" "$WORK/out/$shot.jpg" "$WORK/out/$shot-qa.jpg"
    done
fi
printf 'Output: %s/out\n' "$WORK"
