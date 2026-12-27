# Publicly offered syndication feeds; commercial news remains a personal reading list.
FEEDS = [
    ("Fed", "https://www.federalreserve.gov/feeds/press_all.xml", "macro", True),
    ("ECB", "https://www.ecb.europa.eu/rss/press.html", "macro", True),
    ("ECB Statistics", "https://www.ecb.europa.eu/rss/statpress.html", "macro", True),
    ("BIS", "https://www.bis.org/doclist/all_pressrels.rss", "regulation", True),
    ("BBC Business", "https://feeds.bbci.co.uk/news/business/rss.xml", "", False),
    ("BBC World", "https://feeds.bbci.co.uk/news/world/rss.xml", "", False),
    ("Financial Times", "https://www.ft.com/?format=rss", "", False),
    ("FT Markets", "https://www.ft.com/markets?format=rss", "", False),
    ("FT Global Economy", "https://www.ft.com/global-economy?format=rss", "", False),
    ("MarketWatch", "https://feeds.content.dowjones.io/public/rss/mw_topstories", "", False),
    ("TechCrunch", "https://techcrunch.com/feed/", "", False),
]
# Market data attribution and restrictions: personal dashboard only. Never publish licensed
# index values publicly without permission. Official data no use as live trading quotes.
MARKETS = [
    ("US10Y", "Treasury 10 ans", "rates", "DGS10", "%", "bp", "Federal Reserve / FRED"),
    ("US2Y", "Treasury 2 ans", "rates", "DGS2", "%", "bp", "Federal Reserve / FRED"),
    ("EURUSD", "EUR/USD", "fx", "DEXUSEU", "", "%", "Federal Reserve / FRED"),
    ("SP500", "S&P 500", "equity", "SP500", "", "%", "S&P Dow Jones Indices / FRED"),
    ("HY", "US High Yield OAS", "credit", "BAMLH0A0HYM2", "%", "bp", "ICE Data Indices / FRED"),
    ("VIX", "VIX", "equity", "VIXCLS", "", "pts", "Cboe / FRED"),
]
CATEGORIES = {
    "macro": ("Macro & banques centrales", ["central bank","federal reserve","fed","ecb","bce","fomc","inflation","monetary policy","interest rate","cpi data","gdp","jobs report","nonfarm","employment","unemployment","cpi","pce","economic growth","economic outlook","recession","boj","bank of england"]),
    "rates": ("Taux", ["treasury","bond yields","yield curve","government bonds","rate cut","rate cuts","rate hike","rate hikes","sovereign debt","bund","gilt","swap rates","duration","fixed income"]),
    "credit": ("Crédit", ["credit risk","credit spread","securitisation","securitization","risk transfer","corporate debt","high yield","investment grade","default","bank capital","leveraged loan","private credit","credit markets","credit rating"]),
    "equity": ("Actions", ["stocks","equities","stock markets","share prices","stock market","s&p 500","nasdaq","earnings","ipo","share price","stock index","equity markets","market rally","market selloff","company shares"]),
    "fx": ("Devises", ["currency","exchange rate","forex","foreign exchange","dollar","yen","euro falls","euro rises","sterling","swiss franc","devaluation","fx"]),
    "geo": ("Géopolitique & commerce", ["tariff","tariffs","sanctions","chip controls","chip law","trade war","trade deal","export controls","trade restrictions","geopolitic","supply chain","oil price","opec","energy prices","commodity prices","strait of hormuz"]),
    "regulation": ("Régulation", ["basel","regulation","capital requirements","capital relief","financial stability","bank supervision","supervisory","prudential","securitisation","securitization","systemic risk","non-bank","sec rule","esma","market manipulation"]),
    "tech": ("Tech & IA", ["artificial intelligence","semiconductor","chipmaker","data center","ai investment","ai infrastructure","ai chips","nvidia","quantum computing","technology stocks","cloud computing","ai regulation"]),
}
