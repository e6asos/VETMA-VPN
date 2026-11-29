#!/usr/bin/env python3
"""Refresh the separate Happ white-list candidate pool from its upstream project."""
import json
import urllib.request
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

JSON_URL = "https://raw.githubusercontent.com/igareck/vpn-configs-for-russia/main/Export/Happ/GLOBAL/Vless-Reality-White-Lists-Rus-Mobile-Happ-global.json"
TXT_URL = "https://raw.githubusercontent.com/igareck/vpn-configs-for-russia/main/Vless-Reality-White-Lists-Rus-Mobile.txt"
OUT = Path("subscriptions")
OUT.mkdir(parents=True, exist_ok=True)

def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": "VETMA-VPN-updater"})
    with urllib.request.urlopen(request, timeout=40) as response:
        return response.read().decode("utf-8-sig")

cfg = json.loads(download(JSON_URL))
if not isinstance(cfg, dict):
    raise SystemExit("Expected one Happ/Xray JSON profile")
nodes = [x for x in cfg.get("outbounds", []) if str(x.get("tag", "")).startswith("igareck-node-")]
if len(nodes) < 20:
    raise SystemExit(f"Only {len(nodes)} upstream white-list nodes; refusing publication")

tag_prefix = "⚪ VETMA | БС | Узел "
tag_map = {}
for item in nodes:
    old = item["tag"]
    tag_map[old] = f"{tag_prefix}{len(tag_map)+1:03d}"
    item["tag"] = tag_map[old]

balancer = next((x for x in cfg.get("routing", {}).get("balancers", []) if x.get("tag") == "igareck-auto"), None)
if not balancer or balancer.get("strategy", {}).get("type") != "leastPing":
    raise SystemExit("Upstream white-list profile has no leastPing selector")
fallback = balancer.get("fallbackTag")
balancer["selector"] = [tag_prefix]
balancer["fallbackTag"] = tag_map.get(fallback, next(iter(tag_map.values())))
balancer["tag"] = "vetma-whitelist-auto"
for rule in cfg.get("routing", {}).get("rules", []):
    if rule.get("balancerTag") == "igareck-auto":
        rule["balancerTag"] = "vetma-whitelist-auto"

obs = cfg.setdefault("observatory", {})
obs["subjectSelector"] = [tag_prefix]
obs["probeUrl"] = "https://cp.cloudflare.com/generate_204"
obs["probeInterval"] = "1m"
obs["enableConcurrency"] = True
cfg["remarks"] = "⚪ VETMA | АВТО БС"
cfg.setdefault("meta", {})["serverDescription"] = "VETMA VPN • авто выбор белого списка"
cfg.setdefault("_meta", {})["name"] = "⚪ VETMA | АВТО БС"
cfg["_meta"]["generator"] = "VETMA VPN • upstream Igareck"
cfg["_meta"]["notes"] = [
    f"{len(nodes)} white-list candidate nodes",
    "Separate leastPing selector; candidates are not guaranteed to bypass every ISP restriction"
]
Path("subscriptions/whitelist-auto.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

raw = download(TXT_URL)
seen = set()
out = [
    "#profile-title: ⚪ VETMA | БС",
    "#profile-update-interval: 1",
    "#profile-web-page-url: https://github.com/e6asos/VETMA-VPN"
]
translations = {
    "Germany":"Германия","Netherlands":"Нидерланды","France":"Франция",
    "Sweden":"Швеция","United Kingdom":"Великобритания","United States":"США",
    "Finland":"Финляндия","Poland":"Польша","Switzerland":"Швейцария",
    "Canada":"Канада","Japan":"Япония","Singapore":"Сингапур","Turkey":"Турция",
    "Russia":"Россия","Austria":"Австрия","Belgium":"Бельгия","Czechia":"Чехия",
    "Denmark":"Дания","Estonia":"Эстония","Spain":"Испания","Italy":"Италия",
    "Latvia":"Латвия","Lithuania":"Литва","Norway":"Норвегия","Romania":"Румыния",
    "Ukraine":"Украина","Australia":"Австралия","Brazil":"Бразилия","Ireland":"Ирландия",
    "Albania":"Албания","Bulgaria":"Болгария","Croatia":"Хорватия","Greece":"Греция",
    "Hungary":"Венгрия","Iceland":"Исландия","Israel":"Израиль","Mexico":"Мексика",
    "Moldova":"Молдова","Portugal":"Португалия","Serbia":"Сербия","Slovakia":"Словакия",
    "South Korea":"Южная Корея","Taiwan":"Тайвань","Turkey":"Турция","Ukraine":"Украина"
}
country_flags = {
    "Germany":"🇩🇪","Netherlands":"🇳🇱","France":"🇫🇷","Sweden":"🇸🇪",
    "United Kingdom":"🇬🇧","United States":"🇺🇸","Finland":"🇫🇮","Poland":"🇵🇱",
    "Switzerland":"🇨🇭","Canada":"🇨🇦","Japan":"🇯🇵","Singapore":"🇸🇬",
    "Turkey":"🇹🇷","Russia":"🇷🇺","Austria":"🇦🇹","Belgium":"🇧🇪",
    "Czechia":"🇨🇿","Denmark":"🇩🇰","Estonia":"🇪🇪","Spain":"🇪🇸",
    "Italy":"🇮🇹","Latvia":"🇱🇻","Lithuania":"🇱🇹","Norway":"🇳🇴",
    "Romania":"🇷🇴","Ukraine":"🇺🇦","Australia":"🇦🇺","Brazil":"🇧🇷",
    "Ireland":"🇮🇪","Albania":"🇦🇱","Bulgaria":"🇧🇬","Croatia":"🇭🇷",
    "Greece":"🇬🇷","Hungary":"🇭🇺","Iceland":"🇮🇸","Israel":"🇮🇱",
    "Mexico":"🇲🇽","Moldova":"🇲🇩","Portugal":"🇵🇹","Serbia":"🇷🇸",
    "Slovakia":"🇸🇰","South Korea":"🇰🇷","Taiwan":"🇹🇼"
}
# The two oldest endpoints had their country removed from upstream labels;
# keep their known country markers instead of publishing flagless names.
host_flags = {
    "sw-api.telemetryapi.org": "🇩🇪",
    "files-qzgs.login.opendns.stream": "🇫🇷"
}
counts = {}
for line in raw.splitlines():
    line = line.strip()
    if not line.lower().startswith(("vless://", "trojan://")):
        continue
    uri = line.split("#", 1)[0]
    if uri in seen:
        continue
    try:
        p = urlsplit(uri)
        if not p.hostname or not p.port or not (1 <= p.port <= 65535):
            continue
    except ValueError:
        continue
    seen.add(uri)
    old_name = unquote(line.split("#", 1)[1]) if "#" in line else ""
    country = next((name for name in translations if name in old_name), None)
    flag = next((
        old_name[i:i+2] for i in range(len(old_name) - 1)
        if 0x1F1E6 <= ord(old_name[i]) <= 0x1F1FF
        and 0x1F1E6 <= ord(old_name[i+1]) <= 0x1F1FF
    ), "")
    flag = flag or (country_flags.get(country, "") if country else "") or host_flags.get(p.hostname, "🌐")
    if country:
        counts[country] = counts.get(country, 0) + 1
        label = f"{flag} VETMA | БС | {translations[country]} {counts[country]:02d}"
    else:
        label = f"{flag} VETMA | БС | Сервер {len(seen):03d}"
    out.append(uri + "#" + quote(label, safe=""))

if len(seen) < 20:
    raise SystemExit(f"Only {len(seen)} manual white-list candidates; refusing publication")
Path("subscriptions/whitelist.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
print(f"Built separate white-list pool: {len(nodes)} AUTO candidates, {len(seen)} manual candidates.")
