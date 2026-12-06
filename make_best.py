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
MIN = 10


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


PRI = ["国产剧", "大陆剧", "内地剧", "国产动漫", "中国动漫", "大陆综艺", "国产电影",
       "短剧", "爽文短剧", "古装仙侠", "现代都市", "穿越年代", "年代穿越", "言情总裁",
       "重生民国", "反转爽剧", "脑洞悬疑", "擦边短剧", "AI漫剧", "漫剧"]


def domestic_first(cats):
    real = [c for c in cats if c != "其它"]
    dom = [c for c in real if any(k in c for k in PRI)]
    rest = [c for c in real if c not in dom]
    return dom + rest + ["其它"] * cats.count("其它")


if __name__ == "__main__":
    print("巡检开始")
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        res = [r for r in ex.map(probe, CAND) if r]

    sites = [{"key": "b%02d" % i, "name": n, "type": 1, "api": a,
              "searchable": 1, "quickSearch": 1, "filterable": 1, "categories": cats}
             for i, (n, a, _, cats) in enumerate(res, 1)]

    cfg = {
        "spider": JAR,
        "wallpaper": "https://raw.liucn.cc/box/img/bg.jpg",
        "warningText": "自动巡检 %s：%d 站在线；tags 按站点真实分类 id 对齐，只留有片的分类。"
                       % (time.strftime("%Y-%m-%d %H:%M", time.gmtime(time.time() + 8 * 3600)), len(sites)),
        "sites": sites,
        "parses": [], "doh": [], "rules": [], "lives": [],
    }
    with open("best.json", "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=1)

    cn = dict(cfg)
    cn["warningText"] = "国内分类置顶版 %s：%d 站；标签顺序按国内优先重排（实验版，某标签为空则改用 best.json）。" % (
        time.strftime("%Y-%m-%d %H:%M", time.gmtime(time.time() + 8 * 3600)), len(sites))
    cn["sites"] = [dict(s, categories=domestic_first(s["categories"])) for s in sites]
    with open("best_cn.json", "w", encoding="utf-8") as f:
        json.dump(cn, f, ensure_ascii=False, indent=1)

    with open("best_report.txt", "w", encoding="utf-8") as f:
        for n, a, total, cats in res:
            f.write("%s\t%d\t%s\n" % (n, total, " / ".join(c for c in cats if c != "其它")))
    print("完成：%d 站" % len(sites))
