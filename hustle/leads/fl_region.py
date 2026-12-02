import csv, re, sys, time, threading
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse, urljoin
import requests
from bs4 import BeautifulSoup

OUTDIR, TAG, CITYARG = sys.argv[1], sys.argv[2], sys.argv[3]
CITIES = [c for c in CITYARG.split("|") if c]
SLEEP = float(sys.argv[4]) if len(sys.argv) > 4 else 2.5
UA_NOM = "small-business-site-audit/1.0"
UA_WEB = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"
CATS = ["hairdresser","beauty salon","bakery","cafe","restaurant","florist","car repair","dentist","veterinary","jewelry","bicycle shop","pharmacy","tattoo","optician","hardware store"]

def nominatim():
    seen = {}
    s = requests.Session(); s.headers["User-Agent"] = UA_NOM
    for city in CITIES:
        for cat in CATS:
            try:
                r = s.get("https://nominatim.openstreetmap.org/search", params={"q": f"{cat} in {city}", "format": "jsonv2", "extratags": 1, "addressdetails": 1, "limit": 50}, timeout=30)
                items = r.json() if r.ok else []
            except Exception:
                items = []
            for x in items:
                t = x.get("extratags") or {}
                site = t.get("website") or t.get("contact:website") or t.get("url")
                if not site or not x.get("name"):
                    continue
                if not site.startswith("http"):
                    site = "http://" + site
                host = urlparse(site).netloc.lower().removeprefix("www.")
                if not host or host in seen:
                    continue
                if any(b in host for b in ["facebook.com","instagram.com","yelp.com","google.","linktr.ee","square.site","booksy.com","vagaro.com","styleseat.com","twitter.com","tiktok.com"]):
                    continue
                a = x.get("address") or {}
                seen[host] = {"name": x["name"], "category": cat, "city": city, "state": a.get("state",""), "website": site, "phone": t.get("phone") or t.get("contact:phone") or "", "osm_email": t.get("email") or t.get("contact:email") or ""}
            time.sleep(SLEEP)
        print(f"[{TAG}] {city}: {len(seen)}", flush=True)
    return list(seen.values())

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
BAD_EMAIL = ["sentry","wixpress","example.","domain.com","yourname","youremail","email.com","godaddy","schema.org","@2x","noreply","no-reply","wordpress","jquery","bootstrap","user@","name@","test@","png","jpg","jpeg","gif","webp","svg","font"]
YEAR_RE = re.compile(r"(?:©|&copy;|copyright)[^0-9]{0,40}((?:19|20)\d\d)(?:\s*[-–]\s*((?:19|20)\d\d))?", re.I)
PARKED = ["domain is for sale","buy this domain","this domain may be for sale","domain has expired","hugedomains","sedoparking","is for sale!","domain name is for sale","account suspended","website coming soon","under construction"]

def emails_from(html):
    out = []
    for m in EMAIL_RE.findall(html or ""):
        e = m.strip(".").lower()
        if any(b in e for b in BAD_EMAIL):
            continue
        if e not in out:
            out.append(e)
    return out

def audit(lead):
    s = requests.Session(); s.headers["User-Agent"] = UA_WEB
    res = dict(lead); res.update({"final_url":"","status":"","https":"","viewport":"","copyright_year":"","builder":"","load_s":"","emails":"","score":0,"issues":""})
    issues, score = [], 0
    def fetch(url):
        t0 = time.time(); r = s.get(url, timeout=15, allow_redirects=True); return r, time.time()-t0
    try:
        r, dt = fetch(lead["website"])
    except Exception:
        try:
            r, dt = fetch(lead["website"].replace("http://","https://"))
        except Exception:
            res["status"] = "down"
            if lead["osm_email"]:
                res["emails"] = lead["osm_email"]; res["score"] = 6; res["issues"] = "website does not load"
            return res
    ct = r.headers.get("content-type","html")
    html = r.text[:800000] if "html" in ct else ""
    low = html.lower()
    res["final_url"] = r.url; res["status"] = r.status_code; res["load_s"] = round(dt,1)
    if r.status_code >= 400:
        issues.append(f"website returns an error ({r.status_code})"); score += 6
    if any(p in low for p in PARKED) and len(low) < 60000:
        issues.append("domain looks parked or under construction"); score += 6
    https = r.url.startswith("https://"); res["https"] = https
    if not https:
        issues.append("no HTTPS, so browsers label it 'Not secure'"); score += 3
    soup = BeautifulSoup(html,"html.parser") if html else None
    vp = bool(soup and soup.find("meta", attrs={"name": re.compile("^viewport$", re.I)})); res["viewport"] = vp
    if html and not vp:
        issues.append("not mobile-friendly (no responsive layout)"); score += 4
    years = [int(b or a) for a,b in YEAR_RE.findall(html)]
    yr = max(years) if years else None; res["copyright_year"] = yr or ""
    if yr and yr <= 2016: issues.append(f"footer still says {yr}"); score += 3
    elif yr and yr <= 2020: issues.append(f"footer still says {yr}"); score += 2
    elif yr and yr <= 2022: score += 1
    gen = ""
    if soup:
        g = soup.find("meta", attrs={"name": re.compile("^generator$", re.I)}); gen = (g.get("content") or "") if g else ""
    b = ""
    for key,name in [("wix.com","Wix"),("squarespace","Squarespace"),("shopify","Shopify"),("godaddy","GoDaddy builder"),("weebly","Weebly"),("wp-content","WordPress"),("duda","Duda"),("webflow","Webflow"),("frontpage","FrontPage"),("dreamweaver","Dreamweaver")]:
        if key in low or key in gen.lower(): b = name; break
    res["builder"] = b
    if b in ("Wix","Squarespace","Shopify","Webflow","Duda"): score -= 1
    if b in ("FrontPage","Dreamweaver"): issues.append(f"built with {b} (very old tooling)"); score += 2
    old = 0
    if ".swf" in low or "shockwave" in low: issues.append("uses Flash, which no browser runs anymore"); old += 2
    if "<frameset" in low or "<font " in low or "<marquee" in low: old += 1
    if low.count("<table") >= 3 and not vp: old += 1
    score += min(old,3)
    if dt > 5: issues.append(f"slow to load ({round(dt)}s)"); score += 1
    ems = emails_from(html)
    if soup and not ems:
        links = []
        for a in soup.find_all("a", href=True):
            h = a["href"]; txt = (a.get_text() or "").lower()
            if h.startswith("mailto:"): continue
            if "contact" in h.lower() or "contact" in txt or "about" in h.lower():
                u = urljoin(r.url, h)
                if urlparse(u).netloc == urlparse(r.url).netloc and u not in links: links.append(u)
        for u in links[:2]:
            try:
                r2,_ = fetch(u); ems = emails_from(r2.text[:500000])
            except Exception: pass
            if ems: break
    if lead["osm_email"] and lead["osm_email"].lower() not in ems: ems.insert(0, lead["osm_email"].lower())
    res["emails"] = "; ".join(ems[:3]); res["score"] = score; res["issues"] = "; ".join(issues)
    return res

def main():
    leads = nominatim()
    cols = ["score","name","category","city","state","website","final_url","status","https","viewport","copyright_year","builder","load_s","emails","phone","issues"]
    done = []; lock = threading.Lock()
    def work(l):
        try: x = audit(l)
        except Exception: x = dict(l, status="error", score=0, issues="", emails="")
        with lock: done.append(x)
    with ThreadPoolExecutor(16) as ex:
        list(ex.map(work, leads))
    done.sort(key=lambda d: -int(d.get("score") or 0))
    with open(f"{OUTDIR}/{TAG}_audited.csv","w",newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(done)
    hot = len([d for d in done if int(d.get("score") or 0) >= 4 and d.get("emails")])
    print(f"[{TAG}] DONE leads={len(done)} hot={hot}", flush=True)

main()
