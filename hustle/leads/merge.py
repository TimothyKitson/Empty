import csv, glob, re, os
from urllib.parse import urlparse

LEADDIR = "/home/user/Empty/hustle/leads"
FILES = glob.glob(f"{LEADDIR}/regions/*_audited.csv") + [f"{LEADDIR}/all_audited.csv"]

sent_hosts = set()
if os.path.exists(f"{LEADDIR}/SENT.csv"):
    for r in csv.DictReader(open(f"{LEADDIR}/SENT.csv")):
        e = (r.get("email") or "").split("@")[-1].lower()
        if e: sent_hosts.add(e)

def host(u):
    return urlparse(u or "").netloc.lower().removeprefix("www.")

best = {}
for f in FILES:
    for r in csv.DictReader(open(f)):
        h = host(r.get("website"))
        if not h: continue
        try: sc = int(r.get("score") or 0)
        except: sc = 0
        if h not in best or sc > int(best[h].get("score") or 0):
            best[h] = r

PLURAL = {"hairdresser":"hair salons","beauty salon":"beauty salons","bakery":"bakeries","cafe":"cafes","restaurant":"restaurants","florist":"florists","car repair":"auto repair shops","dentist":"dental offices","veterinary":"vet clinics","jewelry":"jewelers","bicycle shop":"bike shops","pharmacy":"pharmacies","tattoo":"tattoo shops","optician":"opticians","hardware store":"hardware stores","barber":"barbershops"}
FOOTER = "Timothy Kitson\nWebsitely\n47 Magnolia Ave, Englewood FL 34223\nIf you'd rather not hear from me, reply \"no thanks\" and I won't email again."

def problem(issues, year):
    i = (issues or "").lower()
    if "does not load" in i or "returns an error" in i: return "your website isn't loading right now, so anyone who clicks through from Google hits a dead end"
    if "parked" in i: return "your domain is showing a placeholder page instead of your business"
    if "flash" in i: return "parts of it use Flash, which no browser can run anymore, so visitors see blank spaces"
    bits = []
    if "not mobile-friendly" in i: bits.append("it doesn't resize for phones, so people on mobile have to pinch and zoom to read it")
    if "no https" in i: bits.append("Chrome shows a \"Not secure\" warning next to the address")
    if "footer still says" in i and year: bits.append(f"the footer still says {year}, which can make people wonder if you're still open")
    if "slow to load" in i: bits.append("it takes a while to load on a phone")
    if "old tooling" in i: bits.append("it's built on very old software that phones struggle with")
    if not bits: return None
    return bits[0] if len(bits) == 1 else bits[0] + ", and " + bits[1]

def city_short(c):
    return c.replace(" Florida","").strip()

hot = []
for h, r in best.items():
    if h in sent_hosts: continue
    try: sc = int(r.get("score") or 0)
    except: sc = 0
    if sc < 4: continue
    email = (r.get("emails") or "").split(";")[0].strip()
    if not email or "@" not in email: continue
    p = problem(r.get("issues"), r.get("copyright_year"))
    if not p: continue
    r["_p"] = p; r["_email"] = email; r["_sc"] = sc
    hot.append(r)

hot.sort(key=lambda r: -r["_sc"])

cols = ["score","name","category","city","email","website","issues"]
with open(f"{LEADDIR}/hot_leads.csv","w",newline="") as f:
    w = csv.writer(f); w.writerow(cols)
    for r in hot:
        w.writerow([r["_sc"], r["name"], r["category"], city_short(r["city"]), r["_email"], r.get("final_url") or r.get("website"), r.get("issues")])

md = [f"# Florida hot leads: {len(hot)} ready to email", "", "Deduped across all regions, already-sent removed, ranked by how much their site needs help. Each has a real problem and a reachable email.", ""]
for n, r in enumerate(hot, 1):
    city = city_short(r["city"])
    cat = PLURAL.get(r["category"], r["category"]+"s")
    subj = f"quick question about {r['name']}'s website"
    body = (f"Hi there,\n\nI came across {r['name']} while looking at {cat} in {city} and checked out your website. I noticed {r['_p']}.\n\n"
            f"I build simple, modern websites for local businesses. I'd be glad to put together a free preview of a refreshed homepage for {r['name']} so you can see what it could look like. No cost, no strings.\n\n"
            f"If you like it, it's $249 for the finished website, or $299 if you'd like me to handle the whole setup and take it live for you. Either way, you only pay after you approve it.\n\nWant me to make one?\n\n{FOOTER}")
    md += [f"## {n}. {r['name']} ({city}, {r['category']}, score {r['_sc']})", f"- To: {r['_email']}", f"- Found: {r.get('issues')}", f"- Subject: {subj}", "", "```", body, "```", ""]
open(f"{LEADDIR}/first-batch.md","w").write("\n".join(md))
print(f"total_unique={len(best)} hot_ready={len(hot)}")
for r in hot[:12]:
    print(f"  {r['_sc']} | {r['name'][:30]:30} | {city_short(r['city'])[:16]:16} | {r['_email']}")
