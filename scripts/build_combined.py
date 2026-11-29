#!/usr/bin/env python3
"""Build one Happ subscription with manual nodes and two isolated AUTO modes."""
import json
import socket
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_autoselect import convert

root = Path("subscriptions")
regular_data = json.loads((root / "regular-auto.json").read_text(encoding="utf-8"))
whitelist_data = json.loads((root / "whitelist-auto.json").read_text(encoding="utf-8"))
if isinstance(whitelist_data, list) and len(whitelist_data) == 1:
    whitelist_data = whitelist_data[0]

if not isinstance(regular_data, list) or len(regular_data) != 1:
    raise SystemExit("regular-auto.json must contain exactly one Happ/Xray profile")
regular = regular_data[0]
if not isinstance(whitelist_data, dict):
    raise SystemExit("whitelist-auto.json must contain one Happ/Xray profile object")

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
    whitelist_data, "whitelist.txt", "vetma-bs-manual-", 15
)

def has_country_flag(value):
    return any(
        0x1F1E6 <= ord(value[i]) <= 0x1F1FF
        and 0x1F1E6 <= ord(value[i + 1]) <= 0x1F1FF
        for i in range(len(value) - 1)
    )

def country_flag_for_node(node):
    address = ""
    settings = node.get("settings", {})
    if settings.get("vnext"):
        address = settings["vnext"][0].get("address", "")
    elif settings.get("servers"):
        address = settings["servers"][0].get("address", "")
    if not address:
        return "🌐"
    try:
        try:
            ip = socket.gethostbyname(address)
        except OSError:
            ip = address
        with urllib.request.urlopen(f"https://api.country.is/{ip}", timeout=4) as response:
            country = json.loads(response.read().decode("utf-8")).get("country", "")
        if len(country) == 2 and country.isalpha():
            return "".join(chr(ord(letter.upper()) + 127397) for letter in country)
    except Exception as exc:
        print(f"Country flag lookup failed for {address}: {exc}")
    return "🌐"

def split_happ_entries(profile, manual_prefix, auto_prefix, auto_name):
    """Expose each manual outbound as its own Happ server; keep one isolated AUTO config."""
    outbounds = profile.get("outbounds", [])
    manual_nodes = [x for x in outbounds if str(x.get("tag", "")).startswith(manual_prefix)]
    auto_nodes = [x for x in outbounds if str(x.get("tag", "")).startswith(auto_prefix)]
    auxiliary = [x for x in outbounds if x not in manual_nodes and x not in auto_nodes]
    if len(manual_nodes) != 15 or not auto_nodes:
        raise SystemExit(f"Expected 15 manual nodes and a non-empty AUTO pool, got {len(manual_nodes)} and {len(auto_nodes)}")

    # Keep both AUTO profiles first in the single Happ subscription.
    auto_item = json.loads(json.dumps(profile))
    auto_item["remarks"] = auto_name
    auto_item["outbounds"] = auxiliary + auto_nodes
    entries = [auto_item]

    for node in manual_nodes:
        item = json.loads(json.dumps(profile))
        raw_tag = str(node.get("tag", "Manual server"))
        # Preserve the original share-link fragment, including its country flag.
        display_name = raw_tag.split(" | ", 1)[-1]
        if not has_country_flag(display_name):
            display_name = f"{country_flag_for_node(node)} {display_name}"
        item["remarks"] = display_name[:80]
        item["outbounds"] = auxiliary + [node]
        item.pop("observatory", None)
        item.pop("burstObservatory", None)
        routing = item.setdefault("routing", {})
        routing.pop("balancers", None)
        for rule in routing.get("rules", []):
            if "balancerTag" in rule:
                rule["outboundTag"] = node["tag"]
                rule.pop("balancerTag", None)
        entries.append(item)
    return entries

regular_entries = split_happ_entries(
    regular, "vetma-manual-", "vetma-node-", "⚡ VETMA | ОБЫЧНЫЙ AUTO"
)
whitelist_entries = split_happ_entries(
    whitelist_data, "vetma-bs-manual-", "⚪ VETMA | БС | Узел ", "⚪ VETMA | AUTO БС"
)
# Exact Happ order: both AUTO profiles first, then 15 whitelist manual,
# then 15 regular manual servers.
profiles = [regular_entries[0], whitelist_entries[0]]
profiles.extend(whitelist_entries[1:])
profiles.extend(regular_entries[1:])

if len(profiles) != 32:
    raise SystemExit(f"Expected 32 individually selectable Happ entries, got {len(profiles)}")

(root / "vetma.json").write_text(json.dumps(profiles, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
regular_auto = len([x for x in regular["outbounds"] if str(x.get("tag", "")).startswith("vetma-node-")])
white_auto = len([x for x in whitelist_data["outbounds"] if str(x.get("tag", "")).startswith("⚪ VETMA | БС | Узел ")])
print(f"One Happ subscription: {regular_manual} regular manual entries + 1 regular AUTO; {white_manual} white-list manual entries + 1 white-list AUTO.")
print(f"AUTO pools: {regular_auto} regular nodes; {white_auto} white-list nodes.")
print(f"Skipped unsupported/duplicate manual lines: regular={regular_skipped}, white-list={white_skipped}")
