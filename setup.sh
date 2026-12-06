#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
git submodule update --init --recursive
[ -d upstream/phases ] || { echo "Thiếu upstream/phases sau khi init submodule" >&2; exit 1; }
python3 -m unittest discover -s tests -q
head -1 PROGRESS.md
