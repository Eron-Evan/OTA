#!/bin/bash
# Usage: ./OTA_Update.sh --<device>
# Only writes builds/<device>.json from the newest build. No git commands.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"
CODENAME=${1:---rodin}
export CODENAME=${CODENAME#--}
export OUT=${OUT:-../out/target/product/$CODENAME}
[ -f "$OUT/$CODENAME.json" ] || { echo "ERROR: $OUT/$CODENAME.json not found, build first" >&2; exit 1; }
mkdir -p builds

python3 - <<'PY'
import hashlib, json, os, re

c, out = os.environ["CODENAME"], os.environ["OUT"]
d = json.load(open(f"{out}/{c}.json"))
e = d["response"][0]
e.update({
    "maintainer": "ERON",
    "currently_maintained": True,
    "oem": "Xiaomi",
    "paypal": "https://paypal.me/ttletaklee",
    "github": "Eron-Evan",
})
if c == "rodin":
    e.update({"device": "POCO X7 Pro", "firmware": "OS4.0.2.0.XOJMIXM"})
e["download"] = re.sub(r"/projects/[^/]+/files/", "/projects/evo-unofficial/files/", e["download"])
e["download"] = re.sub(r"/(\d+)/(?:gapps/)?", r"/\1/gapps/", e["download"])
with open(f"builds/{c}.json", "w") as f:
    json.dump(d, f, indent=2)
    f.write("\n")
print(f"Wrote builds/{c}.json: {e['filename']}")

zip_path = f"{out}/{e['filename']}"
if os.path.isfile(zip_path):
    h = hashlib.md5()
    with open(zip_path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    print("zip md5 matches" if h.hexdigest() == e["md5"] else "WARNING: zip md5 does not match the json")
PY
