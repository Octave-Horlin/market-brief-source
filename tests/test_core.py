import unittest
from unittest.mock import patch
from datetime import datetime,timezone
from marketbrief.core import parse_feed,rank,dedup,market_summary,canonical,dt,get_market
NOW=datetime(2026,12,26,12,tzinfo=timezone.utc)
class Tests(unittest.TestCase):
    def test_selects_macro(self):
        r=rank("Fed cuts interest rates as inflation slows","", "",False,NOW,NOW)
        self.assertIsNotNone(r)
        self.assertEqual(r[0],"macro")
    def test_noise(self):
        self.assertIsNone(rank("Celebrity influencer owns a stock market business","stocks","",False,NOW,NOW))
        self.assertIsNone(rank("3 reasons this is a great time to buy stocks","equities","",False,NOW,NOW))
    def test_rss_and_untrusted_url(self):
        xml=b'''<rss><channel><item><title>Fed policy decision after inflation</title><link>https://example.org/a?utm_source=x</link><pubDate>Sat, 26 Dec 2026 10:00:00 GMT</pubDate><description><![CDATA[<b>Central bank</b> policy]]></description></item><item><title>Fed inflation policy</title><link>javascript:alert(1)</link></item></channel></rss>'''
        out=parse_feed(xml,"Fed","https://example.org/rss","macro",True,NOW)
        self.assertEqual(len(out),1);self.assertEqual(out[0]["url"],"https://example.org/a");self.assertEqual(out[0]["summary"],"Central bank policy")
    def test_atom(self):
        xml=b'''<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Basel capital requirements for banks</title><link href="https://example.org/b"/><updated>2026-12-26T10:00:00Z</updated></entry></feed>'''
        self.assertEqual(len(parse_feed(xml,"BIS","https://example.org/rss","regulation",True,NOW)),1)
    def test_commercial_description_not_stored(self):
        xml=b'''<rss><channel><item><title>Fed policy decision after inflation</title><link>https://example.org/a</link><description>commercial excerpt</description><pubDate>Sat, 26 Dec 2026 10:00:00 GMT</pubDate></item></channel></rss>'''
        self.assertEqual(parse_feed(xml,"Press","https://example.org/rss","",False,NOW)[0]["summary"],"")
    def test_market_bp(self):
        raw=b"observation_date,DGS10\n2026-12-22,4.0\n2026-12-23,.\n2026-12-24,4.05\n2026-12-28,9\n"
        m=market_summary("US10Y","Treasury","rates","DGS10","%","bp","Fed",raw,NOW)
        self.assertEqual(m["date"],"2026-12-24");self.assertEqual(m["change"],5)
    def test_market_percent(self):
        m=market_summary("FX","FX","fx","ABC","","%","Fed",b"DATE,ABC\n2026-12-22,1.0\n2026-12-23,1.01\n",NOW)
        self.assertEqual(m["change"],1)
    def test_dedup(self):
        data=[{"url":"https://a.com/x","title":"Fed cuts policy rates inflation slows","score":8,"official":True,"published":"2026-12-26"},{"url":"https://b.com/y","title":"Fed cuts policy rates as inflation slows","score":7,"official":False,"published":"2026-12-26","source":"B"}]
        out=dedup(data);self.assertEqual(len(out),1);self.assertEqual(out[0]["related"][0]["source"],"B")
    def test_hosted_restricted_market_links_without_fetch(self):
        from marketbrief.config import MARKETS
        for cfg in MARKETS:
            if cfg[3] not in {"SP500", "BAMLH0A0HYM2", "VIXCLS"}:continue
            with patch("marketbrief.core.fetch") as fetch:
                card=get_market(cfg,NOW,hosted=True)
                fetch.assert_not_called()
                self.assertTrue(card["link_only"])
                self.assertTrue(card["ok"])
                self.assertNotIn("value",card)
                self.assertNotIn("series",card)
    def test_invalid_date(self):self.assertIsNone(dt("nondate"))
    def test_urls(self):
        self.assertEqual(canonical("https://example.org/x?a=1&utm_source=test#foo"),"https://example.org/x?a=1")
        self.assertEqual(canonical("javascript:alert(1)"),"")
if __name__=="__main__":unittest.main()
