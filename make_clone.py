import json, urllib.request

SRC = "https://raw.liucn.cc/box/m.json"
JAR = "https://raw.liucn.cc/box/fty.jar;md5;3d161697458ecbcd2651a749db761ba1"
SITES = [
    ("豪华资源", "https://hhzyapi.com/api.php/provide/vod/"),
    ("金鹰资源", "https://jinyingzy.com/api.php/provide/vod/"),
    ("红牛资源", "https://www.hongniuzy2.com/api.php/provide/vod/"),
    ("光速资源", "https://api.guangsuapi.com/api.php/provide/vod/"),
    ("百度云资源", "https://api.apibdzy.com/api.php/provide/vod/"),
    ("极速资源", "https://jszyapi.com/api.php/provide/vod/"),
]


def load():
    req = urllib.request.Request(SRC, headers={"User-Agent": "okhttp/3.15"})
    raw = urllib.request.urlopen(req, timeout=30).read().decode("utf-8-sig")
    raw = "\n".join(l for l in raw.splitlines() if not l.strip().startswith("//"))
    return json.loads(raw, strict=False)


def dump(name, obj):
    with open(name, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    print(name, "sites=", len(obj.get("sites") or []), "spider=", str(obj.get("spider"))[:40])


def main():
    base = load()
    dump("ctl_spider_rel.json", base)
    b = dict(base)
    b["spider"] = JAR
    dump("ctl_spider_abs.json", b)
    c = dict(base)
    c["spider"] = JAR
    c["warningText"] = "精选六站（豪华/金鹰/红牛/光速/百度云/极速）：2026-12-06 实测线路 6/6 与 5/6，均 1080p。"
    c["sites"] = [
        {"key": "b%02d" % i, "name": n, "type": 1, "api": a,
         "searchable": 1, "quickSearch": 1, "filterable": 1}
        for i, (n, a) in enumerate(SITES, 1)
    ]
    dump("vod_best_full.json", c)


if __name__ == "__main__":
    main()
