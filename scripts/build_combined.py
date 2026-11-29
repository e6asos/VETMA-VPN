#!/usr/bin/env python3
"""Build one Happ subscription with manual nodes and two isolated AUTO modes."""
import json
import sys
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_autoselect import convert

root = Path("subscriptions")
regular_data = json.loads((root / "regular-auto.json").read_text(encoding="utf-8"))
whitelist_data = json.loads((root / "whitelist-auto.json").read_text(encoding="utf-8"))

if not isinstance(regular_data, list) or len(regular_data) != 1:
    raise SystemExit("regular-auto.json must contain exactly one Happ/Xray profile")
regular = regular_data[0]
if not isinstance(whitelist_data, dict):
    raise SystemExit("whitelist-auto.json must contain one Happ/Xray profile")

regular["remarks"] = "⚡ VETMA | ОБЫЧНЫЕ + AUTO"
regular.setdefault("meta", {})["serverDescription"] = "Ручные обычные серверы и отдельный обычный AUTO"
whitelist_data["remarks"] = "⚪ VETMA | БС + AUTO"
whitelist_data.setdefault("meta", {})["serverDescription"] = "Ручные серверы белого списка и отдельный AUTO БС"

def add_manual(profile, filename, tag_prefix, limit=15):
    # Keep manual entries visible even when the same endpoint is also in AUTO.
    # Deduplicate only repeated entries inside the manual source list.
    existing = set()
    added = 0
    skipped = 0
    for line in (root / filename).read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "://" not in line:
            continue
        try:
            name, outbound = convert(line)
            fingerprint = json.dumps(outbound, sort_keys=True)
            if fingerprint in existing:
                continue
            existing.add(fingerprint)
            outbound["tag"] = f"{tag_prefix}{added + 1:03d} | {name[:90]}"
            profile["outbounds"].insert(-2 if len(profile["outbounds"]) >= 2 else len(profile["outbounds"]), outbound)
            added += 1
            if added >= limit:
                break
        except Exception as exc:
            skipped += 1
            print(f"Skipping manual node from {filename}: {exc}")
    if added != limit:
        raise SystemExit(f"Expected {limit} manual nodes from {filename}, got {added}; refusing to publish an incomplete profile")
    return added, skipped

regular_manual, regular_skipped = add_manual(
    regular, "regular.txt", "vetma-manual-", 15
)
white_manual, white_skipped = add_manual(
    whitelist_data, "whitelist.txt", "⚪ VETMA | БС | Ручной | ", 15
)

profiles = [regular, whitelist_data]
for profile in profiles:
    if not profile.get("outbounds") or not profile.get("routing", {}).get("balancers"):
        raise SystemExit("A profile is missing outbounds or its AUTO balancer")

(root / "vetma.json").write_text(json.dumps(profiles, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
regular_auto = len([x for x in regular["outbounds"] if str(x.get("tag", "")).startswith("vetma-node-")])
white_auto = len([x for x in whitelist_data["outbounds"] if str(x.get("tag", "")).startswith("⚪ VETMA | БС | Узел ")])
print(f"One Happ subscription: {regular_manual} regular manual + {regular_auto} regular AUTO nodes; {white_manual} white-list manual + {white_auto} white-list AUTO nodes.")
print(f"Skipped unsupported/duplicate manual lines: regular={regular_skipped}, white-list={white_skipped}")
