#!/usr/bin/env python3
"""Build one Happ subscription containing both VETMA connection modes."""
import json
from pathlib import Path

root = Path("subscriptions")
regular_data = json.loads((root / "regular-auto.json").read_text(encoding="utf-8"))
whitelist_data = json.loads((root / "whitelist-auto.json").read_text(encoding="utf-8"))

if not isinstance(regular_data, list) or len(regular_data) != 1:
    raise SystemExit("regular-auto.json must contain exactly one Happ/Xray profile")
regular = regular_data[0]
if not isinstance(whitelist_data, dict):
    raise SystemExit("whitelist-auto.json must contain one Happ/Xray profile")

regular["remarks"] = "⚡ VETMA | ОБЫЧНЫЙ AUTO"
regular.setdefault("meta", {})["serverDescription"] = "Обычные серверы • автоматический выбор по задержке"
whitelist_data["remarks"] = "⚪ VETMA | AUTO БС"
whitelist_data.setdefault("meta", {})["serverDescription"] = "Серверы белого списка • отдельный автоматический выбор"

profiles = [regular, whitelist_data]
for profile in profiles:
    if not profile.get("outbounds") or not profile.get("routing", {}).get("balancers"):
        raise SystemExit("A profile is missing outbounds or its AUTO balancer")

(root / "vetma.json").write_text(json.dumps(profiles, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
regular_nodes = len([x for x in regular["outbounds"] if str(x.get("tag", "")).startswith("vetma-node-")])
white_nodes = len([x for x in whitelist_data["outbounds"] if str(x.get("tag", "")).startswith("⚪ VETMA | БС | Узел ")])
print(f"Built one Happ subscription: {regular_nodes} regular AUTO nodes + {white_nodes} white-list AUTO nodes.")
