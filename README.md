# Market Brief

A personal market intelligence project. Get a quick overview of macroeconomics, rates, credit, equities, FX, regulation, geopolitics and technology before the trading day begins.

**[Open the public dashboard](https://octave-horlin.github.io/market-brief-source/)**

## How it works

- Collects public RSS feeds, ranks headlines by topical relevance and recency, groups near-duplicates and identifies institutional sources.
- Market dashboard and up to eight priority stories, without padding quiet news days. Filters, search, a browser-local reading list, and light and dark themes.
- Delayed FRED data, with observation dates and changes from the preceding published observation, in explicitly configured percentages, basis points or points. Missing data is indicated.
- Commercial sources: headlines and direct links only. No paywall bypass or republication of full articles. Public watchpoints are reading prompts, not forecasts.
- Optional generative summaries and assistant are disabled unless an inference account is explicitly configured for a personal installation. The public dashboard uses rules and local search only, with no external model or account needed.

## Run locally

Python 3.12; the collector uses the standard library only.

```bash
python -m unittest discover -s tests -v
python -m marketbrief.public_demo public-site
python -m http.server 8765 --directory public-site
```

Open http://localhost:8765. Refresh reloads the latest available snapshot; it does not trigger a server-side collection. Local search does not send questions to external services.

For a separate personal installation, use `python -m marketbrief.core web/data/latest.json` and serve the `web` directory locally. Do not publish personal snapshots. To test its authentication gate, run `python -m marketbrief.fixture` and `node tests/gate.mjs`.

## Public demonstration and separate personal collector

The [public dashboard](https://octave-horlin.github.io/market-brief-source/) runs on GitHub Pages with an independent collector using publicly available RSS feeds. It displays attributed headlines, direct links and permitted market series. It does not publish articles, excerpts, tracking parameters or private subscriptions. Each link opens the publisher's site, where the publisher's subscription and access rules apply.

The personal collector, private Worker and secrets remain separate: the Pages workflow never accesses them. No key or sign-in is required for the public dashboard; search and the reading list stay in the browser. The DGS10, DGS2 and DEXUSEU figures are public Federal Reserve data through FRED, dated and attributed. Proprietary indices are links only. MarketWatch and TechCrunch are excluded from the public feed pending verification of redistribution rights.

GitHub Actions is scheduled to collect in the morning and evening, subject to runner availability.

## Sources

- [Federal Reserve RSS](https://www.federalreserve.gov/feeds/feeds.htm), [ECB RSS](https://www.ecb.europa.eu/home/html/rss.en.html), [BIS RSS](https://www.bis.org/rss)
- BBC and Financial Times: public RSS feeds, attributed headlines and links, non-commercial project. MarketWatch and TechCrunch are only available in the separate personal collector.
- [FRED](https://fred.stlouisfed.org/), with attribution to each series' provider (Federal Reserve, S&P Dow Jones Indices, ICE, Cboe). Redistribution rights vary: the public dashboard republishes only DGS10, DGS2 and DEXUSEU, identified as Public Domain: Citation Requested. Proprietary indices remain links. Data is delayed.
- [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions), [Cloudflare Pages limits](https://developers.cloudflare.com/pages/platform/limits/), [Workers AI pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/).

## Quality and limitations

The rule-based selection is deliberately explainable and is not a substitute for an analyst. A headline may span multiple categories, while some contextual stories may be excluded. Incomplete or unavailable data does not produce invented figures. A quiet news day is not evidence that markets did not move. Any optional generated notes should be checked against original sources. No investment advice.

## Testing

After collecting a local personal snapshot:

```bash
npm install
npm run test:worker
npm run test:dom
npx playwright install chromium
# Run python -m http.server 8765 --directory web in another terminal.
npm run test:ui
```

The optional assistant test uses a simulated model, not actual inference. Browser tests cover desktop and 390px mobile layouts, filters, search, reading list, sorting, theme, local search and failed refresh. Physical iPhone/Android tests and real inference are not verified. Scheduled refreshes are subject to GitHub runner availability.
