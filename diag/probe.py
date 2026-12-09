"""진단용(임시): 코나아이(052400)·카페24(042000) 종가를 출처별로 비교.
정답(거래소 정규장) 코나아이: 12/2=19360, 12/3=25150, 12/4=24050"""
import json, re, requests
from datetime import datetime, timezone, timedelta
UA = {"User-Agent": "Mozilla/5.0", "Referer": "https://m.stock.naver.com/"}
out = []
def log(*a): out.append(" ".join(str(x) for x in a))
def get(name, url):
    try:
        r = requests.get(url, headers=UA, timeout=20)
        log(f"## {name} [{r.status_code}] {url}")
        return r
    except Exception as e:
        log(f"## {name} ERROR {e}")
for code, sfx in [("052400", "KQ"), ("042000", "KQ")]:
    log(f"\n==================== {code}")
    r = get("fchart", f"https://fchart.stock.naver.com/sise.nhn?symbol={code}&timeframe=day&count=8&requestType=0")
    if r: log("\n".join(re.findall(r'data="([^"]+)"', r.content.decode("euc-kr", "replace"))))
    r = get("m-price", f"https://m.stock.naver.com/api/stock/{code}/price?pageSize=6&page=1")
    if r: log(r.text[:2500])
    for q in ["", "&marketType=KRX", "&exchangeType=KRX", "&market=KRX"]:
        r = get("api-chart" + q, f"https://api.stock.naver.com/chart/domestic/item/{code}/day?startDateTime=202611280000&endDateTime=202612092359{q}")
        if r: log(r.text[:1500])
    for p in ["integration", "basic"]:
        r = get("m-" + p, f"https://m.stock.naver.com/api/stock/{code}/{p}")
        if r: log(r.text[:1500])
    r = get("yahoo", f"https://query1.finance.yahoo.com/v8/finance/chart/{code}.{sfx}?range=1mo&interval=1d")
    if r:
        try:
            j = r.json()["chart"]["result"][0]
            c = j["indicators"]["quote"][0]["close"]
            log([(datetime.fromtimestamp(t, timezone(timedelta(hours=9))).strftime("%m-%d"), x)
                 for t, x in zip(j["timestamp"], c)][-8:])
        except Exception as e:
            log("yahoo parse", e, r.text[:300])
open("diag/out.txt", "w").write("\n".join(out))
print("\n".join(out))
