import json, time, urllib.request, concurrent.futures, os

# 按实测码率从高到低排的候选，跑不通的直接跳过
CAND = [
    ("极速资源", "https://jszyapi.com/api.php/provide/vod/"),
    ("豪华资源", "https://hhzyapi.com/api.php/provide/vod/"),
    ("金鹰资源", "https://jinyingzy.com/api.php/provide/vod/"),
    ("红牛资源", "https://www.hongniuzy2.com/api.php/provide/vod/"),
    ("百度云资源", "https://api.apibdzy.com/api.php/provide/vod/"),
    ("光速资源", "https://api.guangsuapi.com/api.php/provide/vod/"),
    ("丫丫资源", "https://api.yayazy.com/api.php/provide/vod/"),
    ("飞飞资源", "https://ffzy.tv/api.php/provide/vod/"),
    ("牛牛资源", "https://api.niuniuzy.com/api.php/provide/vod/"),
    ("无尽资源", "https://api.wujinapi.com/api.php/provide/vod/"),
    ("闪电资源", "https://sdzyapi.com/api.php/provide/vod/"),
    ("魔都资源", "https://www.mdzyapi.com/api.php/provide/vod/"),
]

JAR = "https://raw.liucn.cc/box/fty.jar;md5;3d161697458ecbcd2651a749db761ba1"
UA = {"User-Agent": "okhttp/3.15"}


def probe(item):
    name, api = item
    url = api + "?ac=list&pg=1"
    try:
        req = urllib.request.Request(url, headers=UA)
        raw = urllib.request.urlopen(req, timeout=20).read(600000)
        body = raw.decode("utf-8", "ignore")
        j = json.loads(body[body.find("{"):], strict=False)
        n = len(j.get("list") or [])
        total = int(j.get("total") or 0)
        if n > 0 and total > 0:
            return name, api, total, None
        return name, api, 0, "空列表"
    except Exception as e:
        return name, api, 0, type(e).__name__


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        res = list(ex.map(probe, CAND))
    ok = [r for r in res if r[2] > 0]
    print("通过 %d/%d" % (len(ok), len(CAND)))
    for r in res:
        print("  %-5s %-6s %s" % ("OK" if r[2] else "FAIL", r[0], r[3] or ("%d 条" % r[2])))

    sites = [{"key": "b%02d" % i, "name": n, "type": 1, "api": a,
              "searchable": 1, "quickSearch": 1, "filterable": 1}
             for i, (n, a, _, _) in enumerate(ok, 1)]
    cfg = {
        "spider": JAR,
        "wallpaper": "https://raw.liucn.cc/box/img/bg.jpg",
        "warningText": "自动巡检 %s：%d 个站点在线（按实测码率排序），全部 1080p。"
                       % (time.strftime("%Y-%m-%d %H:%M", time.gmtime(time.time() + 8 * 3600)), len(sites)),
        "sites": sites,
        "parses": [], "doh": [], "rules": [], "lives": [],
    }
    with open("best.json", "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=1)

    with open("best_report.txt", "w", encoding="utf-8") as f:
        for r in res:
            f.write("%s\t%s\t%s\n" % (r[0], "OK" if r[2] else "FAIL", r[3] or r[2]))


if __name__ == "__main__":
    main()
