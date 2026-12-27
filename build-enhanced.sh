#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
cd "$(dirname "$0")"
kit=$PWD
case ${1:-} in
  prepare)
    mkdir -p work
    cd work
    test ! -e enhanced
    if [[ ! -f Mariachii-Source.tar.gz ]]; then
      curl -fLSs --retry 3 https://github.com/mihawk-99/PS5_Mariachii/releases/download/01.000.004/Mariachii-Source.tar.gz -o temp.tar.gz
      mv temp.tar.gz Mariachii-Source.tar.gz
    fi
    echo "3e6cc7b9ca66e273ccaaef7dd31de8a7d449631030ce5e108943f6e1d35f482e  Mariachii-Source.tar.gz" | sha256sum -c -
    mkdir enhanced
    tar xzf Mariachii-Source.tar.gz --strip-components=1 -C enhanced
    cd enhanced
    sha256sum --quiet -c SOURCE.sha256
    python3 -B tools/build_gpu_shaders.py --check
    python3 "$kit/compare.py"
    for f in p99.patch alloc.diff peak.diff perf04.diff; do patch --fuzz=0 -p1 < "$kit/$f"; done
    python3 "$kit/test.py"
    (cd "$kit" && python3 test03.py && python3 test04.py)
    python3 -B -m unittest discover -s tools -p 'test_*.py'
    ;;
  package)
    cd work/enhanced
    ./tools/build.sh -j"${JOBS:-4}"
    python3 -B tools/package_homebrew.py --check
    cd "$kit"
    mkdir -p salida/sources
    cp work/enhanced/dist/Mariachii-PS5.zip salida/Mariachii-Enhanced-PS5.zip
    cp work/Mariachii-Source.tar.gz salida/sources/
    cp p99.patch alloc.diff peak.diff perf04.diff test03.py test04.py README.md test.py compare.py build-enhanced.sh LICENSE salida/sources/
    
    cp .github/workflows/enhanced.yml salida/sources/
    cd salida
    sha256sum *.zip sources/* > SHA256SUMS
    ;;
  *) exit 2;;
esac
