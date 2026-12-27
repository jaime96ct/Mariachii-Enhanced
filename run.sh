#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
cd "$(dirname "$0")"
case ${1:-test} in test|base|p99) mode=${1:-test};; *) exit 2;; esac
kit=$PWD
mkdir -p work
cd work
src=Mariachii-Source.tar.gz
if [[ ! -f $src ]]; then
 curl -fLSs --retry 3 https://github.com/mihawk-99/PS5_Mariachii/releases/download/01.000.004/Mariachii-Source.tar.gz -o "$src.download"
 mv "$src.download" "$src"
fi
echo "3e6cc7b9ca66e273ccaaef7dd31de8a7d449631030ce5e108943f6e1d35f482e  $src" | sha256sum -c -
out=$(mktemp -d "$PWD/$mode.XXXXXX")
echo "$out"
tar xzf "$src" --strip-components=1 -C "$out"
cd "$out"
sha256sum --quiet -c SOURCE.sha256
if [[ $mode == test ]]; then python3 "$kit/compare.py" --sanitize; fi
if [[ $mode != base ]]; then
 patch --fuzz=0 -p1 < "$kit/p99.patch"
 python3 "$kit/test.py"
fi
python3 -B -m unittest discover -s tools -p 'test_*.py'
if [[ $mode == test ]]; then exit 0; fi
missing=0
for exe in clang clang++ llvm-config ld.lld cmake ninja nasm meson glslangValidator glslc spirv-val; do
 command -v "$exe" || { echo "Falta $exe" >&2; missing=1; }
done
if ((missing)); then exit 1; fi
export JOBS=${JOBS:-4}
./tools/prepare-source.sh
./tools/build-media.sh --prepare
./tools/build-media.sh --build
./tools/build.sh -j"$JOBS"
python3 -B tools/package_homebrew.py --check
sha256sum dist/Mariachii-PS5.zip
