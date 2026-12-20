# Intrinsic Gap: S&P 500 Valuation Website

**Live site:** [intrinsicgap.com](https://intrinsicgap.com)

![Intrinsic Gap](share-card.png)

A bilingual (English and Chinese) website for beginner investors. For every S&P 500 company it sets a dated reference value from the company's own 20-quarter valuation history and places it beside the latest closing price, so a reader can see whether a stock trades below its usual range.

**Tools:** Python, SQL, SEC XBRL data, Cloudflare, Supabase, built and maintained with AI coding agents (Claude Code, Codex)

## What I did

- **Data quality:** checked 20 quarters of third-party ratios for all 500 companies against SEC XBRL filings and found 1–14% errors at about 100 companies; quarters off by more than 15% are now excluded automatically.
- **Valuation by business type:** chose the multiple each kind of company is actually valued on (P/B for banks, P/S for cyclicals, FFO for REITs), because one method applied to every company gave numbers far from reality for some of them.
- **Testing the idea honestly:** ran point-in-time tests that use only data available at each date. "Cheap versus its own history" did not predict next-quarter returns, and the site says so in plain language.
- **For beginners:** after early users said a page full of data was hard to read, added a beginner's guide and reworked the layout and introductions.
- **Reach:** 53K+ page views since the November 2026 launch (Cloudflare server-side count).

The site's code is private; the live site shows the results and the method in plain language.
