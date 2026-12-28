"""Build the separate, public, non-commercial link index. Never reads a private snapshot."""
from __future__ import annotations
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
import hashlib, json, re, sys, shutil
from .config import FEEDS, MARKETS, CATEGORIES
from .core import gather, get_market, dedup, dt, CONTEXT

# Explicit independent public endpoints only. No account-specific feeds or credentials.
HOSTS = {
    "Fed": {"www.federalreserve.gov", "federalreserve.gov"},
    "ECB": {"www.ecb.europa.eu", "ecb.europa.eu"},
    "ECB Statistics": {"www.ecb.europa.eu", "ecb.europa.eu"},
    "BIS": {"www.bis.org", "bis.org"},
    "Financial Times": {"www.ft.com", "ft.com"},
    "FT Markets": {"www.ft.com", "ft.com"},
    "FT Global Economy": {"www.ft.com", "ft.com"},
    "BBC Business": {"www.bbc.com", "bbc.com", "www.bbc.co.uk", "bbc.co.uk"},
    "BBC World": {"www.bbc.com", "bbc.com", "www.bbc.co.uk", "bbc.co.uk"},
}
PUBLIC_FEEDS = [f for f in FEEDS if f[0] in HOSTS]

def article_link(source, value):
    try:
        p = urlsplit(value)
        if p.scheme != "https" or p.hostname not in HOSTS.get(source, set()):
            return ""
        if p.username or p.password or p.port is not None or not p.path:
            return ""
        if p.hostname in {"www.ft.com", "ft.com"} and not re.fullmatch(r"/content/[0-9a-fA-F-]{36}/?", p.path):
            return ""
        # Drop all query and fragment fields, including referral and session tokens.
        return urlunsplit(("https", p.hostname, p.path, "", ""))
    except (ValueError, TypeError):
        return ""

def public_article(source, a):
    url = article_link(source, a["url"])
    if not url or a.get("category") not in CATEGORIES:
        return None
    return {
        "id": hashlib.sha256(url.encode()).hexdigest()[:14],
        "title": a["title"][:300], "url": url, "source": source,
        "official": source in {"Fed", "ECB", "ECB Statistics", "BIS"},
        "published": a.get("published"), "summary": "",
        "category": a["category"], "tags": [x for x in a.get("tags", []) if x in CATEGORIES],
        "score": a["score"], "watch": CONTEXT[a["category"]],
    }

def build(now=None):
    now = now or datetime.now(timezone.utc)
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda f:gather(f, now), PUBLIC_FEEDS))
        markets = list(pool.map(lambda f:get_market(f, now, hosted=True), MARKETS))
    articles, sources = [], []
    for feed, (items, health) in zip(PUBLIC_FEEDS, results):
        safe = [a for item in items if (a := public_article(feed[0], item)) is not None]
        articles.extend(safe)
        # Reconstruct health status without raw error strings or URLs.
        sources.append({"name":feed[0], "ok":bool(health["ok"]), "count":len(safe)})
    if not any(s["ok"] for s in sources):
        raise RuntimeError("No public source available")
    articles = dedup(articles)[:60]
    chosen, counts = [], {}
    for a in articles:
        when = dt(a.get("published"))
        if not when or (now-when).total_seconds() >= 48*3600:
            continue
        category = a["category"]
        if counts.get(category, 0) >= 3:
            continue
        chosen.append(a["id"]); counts[category] = counts.get(category, 0)+1
        if len(chosen) == 8: break
    # FRED DGS10, DGS2 and DEXUSEU: Board of Governors public domain, citation requested.
    # Proprietary SP500, HY and VIX are link-only, with no numerical values.
    safe_markets = []
    for m in markets:
        allowed = {"id", "label", "category", "source", "url", "ok", "link_only"}
        if m["id"] in {"US10Y", "US2Y", "EURUSD"}:
            allowed |= {"value", "unit", "change", "change_unit", "date", "previous_date", "series"}
        safe_markets.append({k: v for k,v in m.items() if k in allowed})
    return {"version":1,"hosted_mode":True,"public_demo":True,"updated_at":now.isoformat(),
            "articles":articles,"top_ids":chosen,"markets":safe_markets,"sources":sources,
            "quality":"live" if all(x["ok"] for x in sources+safe_markets) else "partial",
            "summary_mode":"rules","note":"Projet non commercial ; titres et liens vers les éditeurs."}

def publish_to_directory(destination, snapshot, source=Path("web")):
    destination=Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    (destination/"data").mkdir(exist_ok=True)
    html = (source/"index.html").read_text(encoding="utf-8")
    html = html.replace("VEILLE PERSONNELLE · MARCHÉS & MACRO", "VEILLE PUBLIQUE · MARCHÉS & MACRO")
    html = html.replace("MARKET BRIEF / VEILLE PERSONNELLE", "MARKET BRIEF / PROJET PUBLIC")
    html = html.replace("Veille personnelle marchés, macroéconomie et risque.", "Veille publique de finance de marché : titres, liens et données macro.")
    html = html.replace("Les faits à retenir, les liens avec les marchés et les sources à lire.", "Titres sélectionnés et liens directs vers les éditeurs. Les abonnements éventuels sont gérés par chaque éditeur.")
    html = html.replace("L’IA facultative ne s’active qu’après configuration côté serveur.", "Recherche locale uniquement : aucune clé ni compte requis.")
    html = html.replace("Usage personnel.", "Projet non commercial. Aucun texte intégral ni extrait; les éditeurs déterminent l’accès aux articles.")
    html = re.sub(r'<details id="ai-settings">.*?</details>', "", html, count=1, flags=re.S)
    meta = '<meta name="referrer" content="no-referrer"><meta property="og:title" content="Market Brief — La séance en perspective"><meta property="og:description" content="Veille macro et marchés, liens directs vers les éditeurs."><meta http-equiv="Content-Security-Policy" content="default-src \'self\'; style-src \'self\'; script-src \'self\'; connect-src \'self\'; img-src \'self\' data:; object-src \'none\'; base-uri \'self\'">'
    html=html.replace('</head>',meta+'</head>',1)
    (destination/"index.html").write_text(html,encoding="utf-8")
    js=(source/"app.js").read_text(encoding="utf-8")
    # Keep the existing interface, but remove the optional server model path
    # and access-code handler entirely from the publicly hosted asset.
    js=re.sub(r'^\$\("useAI"\)\.onclick=.*$',"",js,count=1,flags=re.M)
    js=re.sub(r'^if\(aiToken\)\{.*?\}\s*$',"",js,count=1,flags=re.M)
    assert '/api/ask' not in js and 'Bearer ' not in js
    js=js.replace('bottom.append(el("small",null,a.source+" · "+dt(a.published)),star)',
                  'bottom.append(el("small",null,a.source+" · "+dt(a.published)),link("Lire l’article ↗",a.url),star)')
    (destination/"app.js").write_text(js,encoding="utf-8")
    shutil.copyfile(source/"style.css",destination/"style.css")
    (destination/"data"/"latest.json").write_text(json.dumps(snapshot,ensure_ascii=False,indent=2),encoding="utf-8")
    (destination/".nojekyll").write_text("",encoding="utf-8")
    assert set(p.relative_to(destination).as_posix() for p in destination.rglob("*") if p.is_file()) == {"index.html","app.js","style.css","data/latest.json",".nojekyll"}

if __name__=="__main__":
    path=Path(sys.argv[1] if len(sys.argv)>1 else "public-site")
    snap=build()
    publish_to_directory(path,snap)
    print(f"{len(snap['articles'])} public headline links, {sum(x['ok'] for x in snap['sources'])}/{len(snap['sources'])} public sources")
