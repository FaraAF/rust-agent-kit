#!/usr/bin/env bash
# Vendor BeautifulRust's rust-best-practices and rust-review skills at one upstream commit.
# Usage: scripts/vendor.sh <full commit sha>. Mechanical only: no edits to skill text.
# Running it twice with the same sha changes nothing.
set -euo pipefail
sha="${1:?usage: scripts/vendor.sh <commit sha>}"
root="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
git -C "$tmp" init -q
git -C "$tmp" fetch -q --depth 1 https://github.com/morganlinton/BeautifulRust "$sha"
git -C "$tmp" checkout -q FETCH_HEAD
for name in rust-best-practices rust-review; do
  src="$tmp/skills/$name"
  grep -q "^name: $name\$" "$src/SKILL.md" || { echo "upstream skill $name not found" >&2; exit 1; }
  rm -rf "$root/skills/$name"
  mkdir -p "$root/skills/$name"
  # Copy everything except evals/ (benchmark material the agent never needs).
  (cd "$src" && find . -type f ! -path './evals/*' -print0 | while IFS= read -r -d '' f; do
     mkdir -p "$root/skills/$name/$(dirname "$f")"; cp "$f" "$root/skills/$name/$f"; done)
  cp "$tmp/LICENSE" "$root/skills/$name/LICENSE-BeautifulRust"
done
python3 - "$root" "$sha" <<'PY'
import json, sys, pathlib
root, sha = pathlib.Path(sys.argv[1]), sys.argv[2]
lock = {"skills": {n: {"repo": "morganlinton/BeautifulRust", "path": f"skills/{n}", "commit": sha}
                   for n in ("rust-best-practices", "rust-review")}}
(root / "vendor.lock.json").write_text(json.dumps(lock, indent=2) + "\n")
PY
echo "Vendored BeautifulRust $sha"
