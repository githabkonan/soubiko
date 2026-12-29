#!/usr/bin/env python3
"""ミリタリーバンク(アプリストア)を作る。python3 build.py
名前と価格は App Store の実データ(iTunes Lookup)から毎回取る。手で書かない。1本でも取れなければ何も書かずに止まる。"""
import json, html, os, urllib.request
D = os.path.dirname(os.path.abspath(__file__))
apps = json.load(open(f"{D}/apps.json", encoding="utf-8"))
ids = ",".join(str(a["id"]) for a in apps)
res = json.load(urllib.request.urlopen(f"https://itunes.apple.com/lookup?id={ids}&country=jp", timeout=30))["results"]
live = {r["trackId"]: r for r in res}
miss = [a["key"] for a in apps if a["id"] not in live]
if miss: raise SystemExit(f"App Store に無いアプリ: {miss}")
e = html.escape
BASE = "https://githabkonan.github.io/soubiko/"  # 公開先を移したらここだけ直す
for a in apps:
    r = live[a["id"]]; a["name"] = r["trackName"]; a["price"] = r["formattedPrice"]
    a["url"] = f"https://apps.apple.com/jp/app/id{a['id']}?pt=128934847&amp;ct=soubiko&amp;mt=8"
by = {a["key"]: a for a in apps}
slots = "\n".join(f'<li class="k-{a["key"]}"><a class="slot" href="{a["url"]}"><span class="well"><img src="icons/{a["key"]}.jpg" width="180" height="180" alt=""></span><span class="tag">{e(a["slot"])}</span><span class="sr">　{e(a["name"])}をApp Storeで開く</span></a></li>' for a in apps)
def item(a):
    sp = "".join(f"<li>{e(s)}</li>" for s in a["spec"])
    return f'''<li class="item"><a href="{a["url"]}"><span class="well"><img src="icons/{a["key"]}.jpg" width="180" height="180" alt="" loading="lazy"></span>
<div class="txt"><h3>{e(a["name"])}</h3><p>{e(a["for"])}</p><ul>{sp}</ul></div>
<div class="buy"><span class="price">{e(a["price"])}</span><span class="get">App Storeで入手</span></div></a></li>'''
def grp(g): return "\n".join(item(a) for a in apps if a["group"] == g)
t = open(f"{D}/template.html", encoding="utf-8").read()
for k, v in {"SLOTS": slots, "ENLIST": grp("enlist"), "NCO": grp("nco"), "OFFICER": grp("officer"), "LANG": grp("lang"),
             "BASE": BASE, "KEIEI_URL": by["keiei"]["url"], "KEIEI_PRICE": e(by["keiei"]["price"])}.items():
    t = t.replace("{{" + k + "}}", v)
assert "{{" not in t
open(f"{D}/index.html", "w", encoding="utf-8").write(t)
print("OK", len(apps), "本", [(a["slot"], a["price"]) for a in apps])
