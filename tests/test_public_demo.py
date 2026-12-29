import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from datetime import datetime, timezone
from marketbrief.public_demo import article_link, public_article, build, publish_to_directory, PUBLIC_FEEDS
from marketbrief.core import get_market
from marketbrief.config import MARKETS
NOW=datetime(2026,12,28,12,tzinfo=timezone.utc)
FT='https://www.ft.com/content/12345678-1234-1234-1234-123456789abc'

class PublicTests(unittest.TestCase):
    def test_strict_outbound_links(self):
        self.assertEqual(article_link("Financial Times", FT+"?token=secret#x"), FT)
        for url in ("http://www.ft.com/content/x", "https://x@www.ft.com/content/x", "https://www.ft.com.evil.example/content/x", "https://www.ft.com:8443/content/x", "https://www.ft.com/myft", "javascript:alert(1)"):
            self.assertEqual(article_link("Financial Times", url), "")
        self.assertEqual(article_link("Unknown", FT), "")
    def test_whitelist_and_scrubbing(self):
        def fake(f, now):
            return ([dict(title="Fed rate decision",url=FT+"?secret=123",published=NOW.isoformat(),category="rates",score=7,tags=["rates"],summary="Private text",ai_note="secret",cookie="token")],
                    {"ok":True,"error":"private URL"})
        def fake_market(cfg, now, hosted=False):
            return dict(id=cfg[0],label=cfg[1],category=cfg[2],source=cfg[6],url="https://fred.stlouisfed.org/series/"+cfg[3],ok=True,value=123,series=[123],error="private")
        with patch("marketbrief.public_demo.gather",fake),patch("marketbrief.public_demo.get_market",fake_market):
            s=build(NOW)
        self.assertEqual(len(s["articles"]),1)
        self.assertEqual(s["articles"][0]["summary"],"")
        raw=json.dumps(s)
        for forbidden in ("secret","Private text","cookie","private URL","ai_note","token","?secret"):
            self.assertNotIn(forbidden,raw)
        self.assertEqual(len(s["markets"]),6)
        for m in s["markets"]:
            if m["id"] in ("SP500","HY","VIX"):
                self.assertNotIn("value",m); self.assertNotIn("series",m)
        self.assertNotIn("MarketWatch",[f[0] for f in PUBLIC_FEEDS])
    def test_public_artifact_isolated(self):
        with tempfile.TemporaryDirectory() as d:
            publish_to_directory(d,{"articles":[]})
            html=(Path(d)/"index.html").read_text()
            js=(Path(d)/"app.js").read_text()
            self.assertNotIn('type="password"',html)
            self.assertNotIn('/api/ask',js)
            self.assertIn('Read article',js)
            self.assertIn('<html lang="en">',html)
            self.assertIn('PUBLIC BRIEF · MARKETS & MACRO',html)
            self.assertIn('Local search only: no API key or account required.',html)
            self.assertNotIn('Optional AI is enabled',html)
            self.assertIn('Watch:',public_article('Financial Times',dict(title='Fed decision',url=FT,category='rates',score=7))['watch'])
            self.assertNotIn('À surveiller',js)
            self.assertEqual(json.loads((Path(d)/"data/latest.json").read_text()),{"articles":[]})
