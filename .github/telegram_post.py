import html
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone

json_path, log_path = sys.argv[1], sys.argv[2]
dry = os.environ.get("DRY_RUN") == "1"
token = os.environ.get("TG_BOT_TOKEN", "")
chat = os.environ.get("TG_CHAT_ID", "")
sha = os.environ.get("GITHUB_SHA", "cnb")
repo = os.environ.get("GITHUB_REPOSITORY", "Eron-Evan/OTA")
LIMIT = 3800

d = json.load(open(json_path, encoding="utf-8"))["response"][0]
codename = os.path.basename(json_path).split(".")[0]
if d.get("github") != "Eron-Evan":
    print("Skipping", codename, "(not my device)")
    sys.exit(0)
NAMES = {"rodin": "POCO X7 PRO / REDMI TURBO 4"}
name = html.escape(NAMES.get(codename) or d["device"].upper())
build_date = datetime.fromtimestamp(d["timestamp"], tz=timezone.utc).strftime("%d/%m/%Y")
size = f'{d["size"] / 1024 ** 3:.2f} GB'

date = datetime.fromtimestamp(d["timestamp"], tz=timezone.utc).strftime("%d/%m/%Y")
version = html.escape(d["version"])
android = d["filename"].split("-")[1].split(".")[0]
path = f"credits/{codename}_credits.txt"
credits = ""
if os.path.exists(path):
    with open(path, encoding="utf-8") as f:
        body = f.read().strip()
    if body:
        credits = f"<b>Credits:</b>\n{html.escape(body, quote=False)}\n\n"
text = (
    f'<b>#EvolutionX v{version} for {name} - Android {android} | UNOFFICIAL</b>\n'
    f'<b>Date:</b> {date}\n\n'
    f'▫️ <b>Maintainer:</b> <a href="https://t.me/eronX_projects">{html.escape(d["maintainer"])}</a>\n'
    f'▫️ <b>Variant:</b> <code>GAPPS (Google Apps Included)</code>\n'
    f'▫️ <b>File:</b> <code>{html.escape(d["filename"].removesuffix(".zip"))}</code>\n'
    f'▫️ <b>Size:</b> <code>{d["size"] / 1024 ** 3:.2f} GiB</code>\n'
    f'▫️ <b>MD5:</b> <code>{d["md5"]}</code>\n\n'
    f'{credits}'
    f'#KeepEvolving #Android{android} #Xiaomi #{codename} #unofficial'
)
dt = datetime.fromtimestamp(d["timestamp"], tz=timezone.utc)
suffix = "th" if 10 < dt.day < 14 else {1: "st", 2: "nd", 3: "rd"}.get(dt.day % 10, "th")



raw = f"https://raw.githubusercontent.com/{repo}/{sha}"
buttons = [[{"text": "📥 Download", "url": d["download"]}],
           [{"text": "Recovery", "url": f"https://sourceforge.net/projects/evo-unofficial/files/{codename}/{android}/recovery/"},
            {"text": "Changelogs", "url": f"{raw}/changelogs/{codename}.txt"}]]
if d.get("paypal"):
    buttons.append([{"text": "Donate", "url": d["paypal"]}])


payload = {
    "chat_id": chat,
    "photo": "https://ogpreview.serverhive.in/api/generate?title=Evolution%20X&avatar=https%3A%2F%2Fgithub.com%2FEvolution-X.png%3Fsize%3D200&theme=midnightBloom&bio=Maintainer%3A%20ERON%20%7C%20Device%3A%20" + codename + "&version=6",
    "caption": text,
    "parse_mode": "HTML",
    "reply_markup": json.dumps({"inline_keyboard": buttons}),
}

if dry:
    print(text)
    print("\nBUTTONS:", buttons)
    print("\nLEN:", len(text))
    sys.exit(0)

req = urllib.request.Request(
    f"https://api.telegram.org/bot{token}/sendPhoto",
    data=urllib.parse.urlencode(payload).encode(),
)
try:
    with urllib.request.urlopen(req) as r:
        print("Telegram:", r.status)
except urllib.error.HTTPError as e:
    print("Telegram error:", e.code, e.read().decode())
    sys.exit(1)
