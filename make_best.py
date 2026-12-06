import json, time, urllib.request, concurrent.futures

CAND = [
    ("极速资源", "https://jszyapi.com/api.php/provide/vod/"),
    ("豪华资源", "https://hhzyapi.com/api.php/provide/vod/"),
    ("金鹰资源", "https://jinyingzy.com/api.php/provide/vod/"),
    ("红牛资源", "https://www.hongniuzy2.com/api.php/provide/vod/"),
    ("百度云资源", "https://api.apibdzy.com/api.php/provide/vod/"),
    ("光速资源", "https://api.guangsuapi.com/api.php/provide/vod/"),
    ("飞飞资源", "https://ffzy.tv/api.php/provide/vod/"),
    ("无尽资源", "https://api.wujinapi.com/api.php/provide/vod/"),
    ("闪电资源", "https://sdzyapi.com/api.php/provide/vod/"),
    ("魔都资源", "https://www.mdzyapi.com/api.php/provide/vod/"),
]

JAR = "https://raw.liucn.cc/box/fty.jar;md5;3d161697458ecbcd2651a749db761ba1"
UA = {"User-Agent": "okhttp/3.15"}
MIN = 10  # 分类首页少于这么多条，就当空分类


def get(url, limit=80000, timeout=12):
    req = urllib.request.Request(url, headers=UA)
    raw = urllib.request.urlopen(req, timeout=timeout).read(limit)
    body = raw.decode("utf-8", "ignore")
    return json.loads(body[body.find("{"):], strict=False)


def probe(item):
    name, api = item
    try:
        d = get(api + "?ac=list&pg=1", timeout=15)
        total = int(d.get("total") or 0)
        if total <= 0:
            return None
        classes = [(int(c["type_id"]), c["type_name"]) for c in (d.get("class") or [])]
    except Exception as e:
        print("  FAIL %-6s %s" % (name, type(e).__name__))
        return None

    def count(x):
        try:
            dd = get("%s?ac=list&pg=1&t=%d" % (api, x[0]))
            return x[0], len(dd.get("list") or [])
        except Exception:
            return x[0], 0

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        cnt = dict(ex.map(count, classes))

    maxid = max(t for t, _ in classes)
    cats = ["其它"] * maxid
    kept = []
    for tid, tname in classes:
        if cnt.get(tid, 0) >= MIN:
            cats[tid - 1] = tname
            kept.append(tname)
    print("  OK   %-6s total=%d 分类可用 %d/%d" % (name, total, len(kept), len(classes)))
    return name, api, total, cats


def main():
    print("巡检开始")
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        res = [r for r in ex.map(probe, CAND) if r]

    sites = [{"key": "b%02d" % i, "name": n, "type": 1, "api": a,
              "searchable": 1, "quickSearch": 1, "filterable": 1, "categories": cats}
             for i, (n, a, _, cats) in enumerate(res, 1)]

    cfg = {
        "spider": JAR,
        "wallpaper": "https://raw.liucn.cc/box/img/bg.jpg",
        "warningText": "自动巡检 %s：%d 站在线；标签页已按各站真实分类 id 对齐，只留有片的分类。"
                       % (time.strftime("%Y-%m-%d %H:%M", time.gmtime(time.time() + 8 * 3600)), len(sites)),
        "sites": sites,
        "parses": [], "doh": [], "rules": [], "lives": [],
    }
    with open("best.json", "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=1)

    with open("best_report.txt", "w", encoding="utf-8") as f:
        for n, a, total, cats in res:
            f.write("%s\t%d\t%s\n" % (n, total, " / ".join(c for c in cats if c != "其它")))
    print("完成：%d 站" % len(sites))


if __name__ == "__main__":
    main()
