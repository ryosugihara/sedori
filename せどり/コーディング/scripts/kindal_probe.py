# -*- coding: utf-8 -*-
"""KINDALを『お店全体の新着1ページ』で見張れるかの確認（2026-12-14）
少ない読み込み(約8回)で、並び順・ブランド表記(vendor)・新着の速さ・売り場との対応を調べる。"""
import json, time, urllib.request, urllib.error, collections
SHOP = "https://shop.kind.co.jp"
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
     "Accept": "application/json,text/plain,*/*", "Accept-Language": "ja,en;q=0.9"}
out = []
def get(url):
    t = time.time()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=30) as r:
            body = r.read()
            out.append(f"GET {url} -> {r.status} {len(body)//1024}KB {time.time()-t:.2f}s cache={r.headers.get('cf-cache-status')}")
            return json.loads(body.decode("utf-8")).get("products", [])
    except urllib.error.HTTPError as e:
        out.append(f"GET {url} -> HTTP {e.code} retry-after={e.headers.get('retry-after')}")
        return None
allp = get(f"{SHOP}/products.json?limit=250&page=1")
time.sleep(3)
if allp:
    out.append(f"\n[お店全体の新着] {len(allp)}件")
    for p in allp[:15]:
        out.append(f"  {p.get('published_at')} | created {p.get('created_at')} | {p.get('vendor')} | {p.get('product_type')} | {p.get('title')[:40]}")
    out.append(f"  ... 最後: {allp[-1].get('published_at')} / {allp[-1].get('created_at')}")
    pubs = [p.get("published_at") or "" for p in allp]
    out.append(f"  published_at が新しい順か: {pubs == sorted(pubs, reverse=True)}")
    crs = [p.get("created_at") or "" for p in allp]
    out.append(f"  created_at が新しい順か: {crs == sorted(crs, reverse=True)}")
    vc = collections.Counter(p.get("vendor") for p in allp)
    out.append("  vendor 上位: " + ", ".join(f"{k}:{v}" for k, v in vc.most_common(40)))
ids_all = {p["id"] for p in (allp or [])}
for col in ["saint-laurent-paris", "yves-saint-laurent", "undercover", "dior-homme", "balmain"]:
    ps = get(f"{SHOP}/collections/{col}/products.json?limit=10&page=1")
    time.sleep(3)
    if ps is None:
        continue
    out.append(f"\n[売り場 {col}] 先頭10件")
    for p in ps:
        out.append(f"  {'全体の新着に有' if p['id'] in ids_all else '全体には無  '} | {p.get('published_at')} | {p.get('vendor')} | {p.get('title')[:40]}")
# 同じURLをもう一度読んで中身が変わるか（キャッシュの有無）
time.sleep(5)
again = get(f"{SHOP}/products.json?limit=5&page=1")
if again and allp:
    out.append(f"\n5秒後の先頭: {[p['id'] for p in again]} / 最初: {[p['id'] for p in allp[:5]]}")
open("せどり/データ/recon/KINDAL_PROBE.txt", "w", encoding="utf-8").write("\n".join(out))
print("\n".join(out))
