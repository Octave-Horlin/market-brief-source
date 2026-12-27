from __future__ import annotations
import csv, io, json, re, hashlib, math, html, os, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode, urljoin
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET
from pathlib import Path
from .config import FEEDS, MARKETS, CATEGORIES

UTC = timezone.utc
UA = "MarketBrief/1.0 (personal RSS reader)"
STOP=set("a an and the of to in as at is are was were for on with by from how why what it its this that new over after says said will more has have about de la le les un une des du en et pour au aux sur dans".split())
LOW = ("celebrity","influencer","reality tv","recipe","gift guide","harry potter","royal family","horoscope","smoke alarm","christmas blessing","stocks to buy","stocks that insiders love","best stocks","this is a great time to buy","tv prices")
TRIGGER = ("fomc","policy decision","interest rate decision","cpi","inflation","tariff","capital requirements","trade restrictions","yield curve","credit spread","nonfarm","rate cut","rate hike","central bank")
CONTEXT = {
 "macro":"À surveiller : anticipations de politique monétaire et croissance.",
 "rates":"À surveiller : évolution de la courbe, duration et attentes de taux.",
 "credit":"À surveiller : coût du financement, spreads et transfert de risque.",
 "equity":"À surveiller : révision des bénéfices, valorisations et appétit pour le risque.",
 "fx":"À surveiller : différentiels de taux et flux de capitaux.",
 "geo":"À surveiller : chaînes d’approvisionnement, prix et prime de risque.",
 "regulation":"À surveiller : exigences prudentielles et contraintes de bilan.",
 "tech":"À surveiller : investissements, marges et valorisations."
}
class Text(HTMLParser):
    def __init__(self): super().__init__(convert_charrefs=True); self.parts=[]
    def handle_data(self,d): self.parts.append(d)
def clean(s):
    p=Text();p.feed(str(s or ""));return " ".join(" ".join(p.parts).split())
def dt(s):
    try:
        try: d=parsedate_to_datetime(s)
        except (ValueError,TypeError):d=datetime.fromisoformat(s.replace("Z","+00:00"))
        return d.replace(tzinfo=UTC) if d.tzinfo is None else d.astimezone(UTC)
    except (ValueError,TypeError,AttributeError,OverflowError):return None
def canonical(url):
    try:
        p=urlsplit(url)
        if p.scheme not in ("https","http") or not p.hostname or p.username or p.password:return ""
        query=[(k,v) for k,v in parse_qsl(p.query) if not k.startswith("utm_") and k not in ("fbclid","gclid","ref","ocid")]
        return urlunsplit((p.scheme,p.netloc,p.path,urlencode(query),""))
    except ValueError:return ""
def words(text):return set(re.findall(r"\b[a-z0-9éèàçùê]{3,}\b",text.lower()))-STOP
def has(text,kw):return bool(re.search(r"(?<!\w)"+re.escape(kw)+r"(?!\w)",text,re.I))
def rank(title,summary,default,official,when,now):
    body=title+" "+summary
    scores={k:sum(3 if has(title,t) else 1 for t in tags if has(body,t)) for k,(_,tags) in CATEGORIES.items()}
    if default:scores[default]+=1
    category=max(scores,key=scores.get); raw=scores[category]
    if raw<2 or any(has(title,x) for x in LOW):return None
    if not official and raw<3:return None
    age=max(0,(now-when).total_seconds()/3600) if when else 84
    if age>168:return None
    trigger=sum(has(title,x) for x in TRIGGER)
    systemic = any(has(title,t) for t in ("china","us","u.s.","european union","global","central bank","federal reserve","ecb","fomc","market","markets","supply chains","economy","economic","capital requirements","bond yields","bank of england"))
    # Broad trade and macro events outrank individual retail/product stories.
    penalty = 1.1 if category in ("macro","geo","regulation") and not official and not systemic else 0
    score=min(10,max(0,2.5+min(4,raw*.55)+min(1.3,trigger*.65)+(0.8 if official else 0)+max(0,1.4-age/72)-penalty))
    if score<4.2:return None
    tags=[k for k,v in sorted(scores.items(),key=lambda x:-x[1]) if v>=3][:3]
    return category,round(score,1),tags or [category]
def parse_feed(raw, source, base, default, official, now):
    root=ET.fromstring(raw); out=[]
    for e in root.iter():
        if e.tag.split("}")[-1] not in ("item","entry"):continue
        fields={c.tag.split("}")[-1]:c for c in e}
        def value(*keys):
            for k in keys:
                if k in fields:
                    f=fields[k]
                    if k=="link" and f.attrib.get("href"):return f.attrib["href"]
                    if f.text:return f.text
            return ""
        title=clean(value("title"));link=canonical(urljoin(base,value("link")))
        if not title or not link or link==base:continue
        when=dt(value("pubDate","published","updated","date"))
        if when and when>now+timedelta(hours=2):continue
        desc=clean(value("description","summary"))
        r=rank(title,desc,default,official,when,now)
        if not r:continue
        category,score,tags=r
        # only institutional descriptions, and limited excerpts for private personal reader
        text=desc[:220] if official else ""
        out.append({"id":hashlib.sha256(link.encode()).hexdigest()[:14],"title":title[:300],"url":link,"source":source,
        "official":official,"published":when.isoformat() if when else None,"summary":text,"category":category,"tags":tags,
        "score":score,"watch":CONTEXT[category]})
    return out[:120]
def fetch(url,timeout=15):
    with urlopen(Request(url,headers={"User-Agent":UA,"Accept":"application/rss+xml, application/xml, text/xml, text/csv, */*;q=0.1"}),timeout=timeout) as r:
        data=r.read(3_000_001)
        if len(data)>3_000_000:raise ValueError("response too large")
        return data
def gather(feed,now):
    name,url,category,official=feed
    try:
        data=parse_feed(fetch(url),name,url,category,official,now)
        return data,{"name":name,"ok":True,"count":len(data)}
    except Exception as e:return [],{"name":name,"ok":False,"error":f"{type(e).__name__}: {str(e)[:90]}"}
def dedup(items):
    result=[];urls=set();titles=set()
    for x in sorted(items,key=lambda a:(a["score"],a["official"],a["published"] or ""),reverse=True):
        t=words(x["title"])
        if x["url"] in urls or x["title"].lower() in titles:continue
        matches=[]
        for i in result:
            other=words(i["title"]); common=t&other
            if len(common)>=3 and len(common)/max(1,len(t|other))>=.55:matches.append(i)
        if matches:
            a=matches[0]; a.setdefault("related",[]).append({"title":x["title"],"url":x["url"],"source":x["source"]});continue
        urls.add(x["url"]);titles.add(x["title"].lower());result.append(x)
    return result
def market_summary(code,label,category,series,unit,change_unit,provider,raw,now):
    rows=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))); obs=[]
    for r in rows:
        try:
            date=r.get("observation_date") or r.get("DATE") or r.get("date")
            value=float(r[series])
            if not date or not math.isfinite(value) or date>now.date().isoformat():continue
            obs.append((date,value))
        except (ValueError,KeyError,TypeError):continue
    obs=sorted(dict(obs).items())[-25:]
    if len(obs)<2:raise ValueError("insufficient observations")
    day,value=obs[-1];previous_day,prev=obs[-2]
    delta=(value-prev)*100 if change_unit=="bp" else ((value/prev-1)*100 if change_unit=="%" and prev else value-prev)
    return {"id":code,"label":label,"category":category,"value":value,"unit":unit,"change":round(delta,3),
            "change_unit":change_unit,"date":day,"previous_date":previous_day,"series":[{"date":d,"value":v} for d,v in obs],
            "source":provider,"url":f"https://fred.stlouisfed.org/series/{series}","ok":True}
LINK_ONLY_SERIES = {"SP500", "BAMLH0A0HYM2", "VIXCLS"}

def get_market(cfg,now,hosted=False):
    code,label,category,series,unit,change_unit,provider=cfg
    base={"id":code,"label":label,"category":category,"source":provider,"url":f"https://fred.stlouisfed.org/series/{series}","ok":False}
    if hosted and series in LINK_ONLY_SERIES:
        return {**base, "ok": True, "link_only": True}
    try:
        raw=fetch(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}&cosd={(now-timedelta(days=70)).date()}")
        return market_summary(*cfg,raw,now)
    except Exception as e:return {**base,"error":f"{type(e).__name__}: {str(e)[:90]}"}
def build(now=None,hosted=False):
    now=now or datetime.now(UTC)
    with ThreadPoolExecutor(max_workers=8) as pool:
        results=list(pool.map(lambda f:gather(f,now),FEEDS));markets=list(pool.map(lambda f:get_market(f,now,hosted=hosted),MARKETS))
    articles=dedup([x for items,_ in results for x in items])[:100]
    today=[x for x in articles if x["published"] and (now-dt(x["published"])).total_seconds()<48*3600]
    # Diversify the briefing across topics without filling empty slots with irrelevant stories.
    chosen=[]; bycat={}
    for a in today:
        if bycat.get(a["category"],0)>=3:continue
        chosen.append(a);bycat[a["category"]]=bycat.get(a["category"],0)+1
        if len(chosen)>=8:break
    # A quiet holiday can genuinely have no recent material; never backdate or invent news.
    return {"version":1,"hosted_mode":hosted,"updated_at":now.isoformat(),"articles":articles,"top_ids":[a["id"] for a in chosen],"markets":markets,
        "sources":[r[1] for r in results],"quality":"partial" if any(not a["ok"] for _,a in results) or any(not m["ok"] for m in markets) else "live",
        "summary_mode":"rules","note":"Tri par pertinence et fraîcheur, pas un signal d’achat/vente."}
def update(dest):
    path=Path(dest);snap=build(hosted=os.getenv("MARKET_BRIEF_HOSTED") == "1")
    # Do not destroy the previous usable snapshot during a complete outage.
    if not any(x["ok"] for x in snap["sources"]):
        print("All news sources failed; retaining prior snapshot",file=sys.stderr);return 1
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(".tmp");tmp.write_text(json.dumps(snap,ensure_ascii=False,indent=2),encoding="utf-8");tmp.replace(path)
    print(f"{len(snap['articles'])} articles, {sum(x['ok'] for x in snap['sources'])}/{len(snap['sources'])} feeds, {sum(x['ok'] for x in snap['markets'])}/{len(snap['markets'])} market series")
    return 0
if __name__=="__main__":sys.exit(update(sys.argv[1] if len(sys.argv)>1 else "web/data/latest.json"))
