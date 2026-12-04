#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""探测 maccms10 采集站接口，生成影视仓/TVBox 订阅用的 vod.json（纯 JSON 接口，不需要 jar）"""
import json, os, ssl, urllib.request, concurrent.futures, hashlib
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                    '(KHTML, like Gecko) Chrome/120.0 Safari/537.36'}
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE


def probe(api, timeout=12):
    base = api.split('?')[0]
    if not base.endswith('/'):
        base += '/'
    for suffix in ("?ac=detail&pg=1", "?ac=videolist&pg=1", "?ac=list"):
        try:
            req = urllib.request.Request(base + suffix, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
                d = json.loads(r.read().decode('utf-8', 'ignore'))
            total = int(d.get('total') or 0)
            lst = d.get('list') or []
            if lst or total:
                return {'ok': True, 'total': total, 'sample': (lst[0].get('vod_name') if lst else '') or ''}
        except Exception:
            continue
    return {'ok': False, 'total': 0, 'sample': ''}


def site(name, api):
    key = "cms_" + hashlib.md5(api.encode()).hexdigest()[:8]
    return {
        "key": key,
        "name": name,
        "type": 1,
        "api": api if '?' in api else api + '?ac=detail',
        "searchable": 1,
        "quickSearch": 1,
        "filterable": 1,
    }


def load_blocklist():
    """blocklist.json: {"names": [...], "apis": [...]}，命中的候选永不输出"""
    if not os.path.exists('blocklist.json'):
        return [], []
    try:
        b = json.load(open('blocklist.json', encoding='utf-8'))
    except Exception:
        return [], []
    return [x.strip() for x in b.get('names', []) if x], [x.strip() for x in b.get('apis', []) if x]


def main():
    cands = [(c['name'], c['api']) for c in json.load(open('candidates.json', encoding='utf-8'))]
    names_bl, apis_bl = load_blocklist()
    cands = [(n, a) for n, a in cands if n not in names_bl and a not in apis_bl]

    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        futs = {ex.submit(probe, api): (name, api) for name, api in cands}
        for f in concurrent.futures.as_completed(futs):
            name, api = futs[f]
            results[api] = f.result()

    ok_sites = [site(n, a) for n, a in cands if results[a]['ok']]
    all_sites = ok_sites + [site(n, a) for n, a in cands if not results[a]['ok']]

    for fn, sites in (('vod.json', ok_sites), ('vod_all.json', all_sites)):
        cfg = {"warningText": "资源来自公开采集站，仅供个人学习测试，请勿用于商业用途。", "sites": sites}
        with open(fn, 'w', encoding='utf-8') as fp:
            json.dump(cfg, fp, ensure_ascii=False, indent=1)
        print(f"{fn}: {len(sites)} 个站点")
    print("可用 %d/%d" % (len(ok_sites), len(cands)))


if __name__ == '__main__':
    main()
