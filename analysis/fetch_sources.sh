#!/usr/bin/env bash
# Clone the three source repositories at the frozen commits into sources/.
# Usage: bash analysis/fetch_sources.sh   (needs git and python3)
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p sources
python3 - <<'PY' | while read -r name url commit; do
import json; d=json.load(open("analysis/sources.json"))
for s in d["sources"]: print(s["name"], s["url"], s["commit"])
PY
  if [ ! -d "sources/$name/.git" ]; then GIT_LFS_SKIP_SMUDGE=1 git clone -q "$url" "sources/$name"; fi
  git -C "sources/$name" checkout -q "$commit"
  echo "sources/$name @ $(git -C "sources/$name" rev-parse --short HEAD)"
done
