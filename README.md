> **📦 This project has moved.** The canonical version now lives at
> [zytelabs/scraping-the-absurd-way](https://github.com/zytelabs/scraping-the-absurd-way).
> This repository is kept as an archive of the original work.

# Scraping the absurd way

A web scraper built entirely out of HTML `<form>` tags. No JavaScript. No client-side code. One button click per page.

Then the same URL, sent through Zyte API. One call. Zero clicks.

The point of the contrast is to walk every honest failure mode the manual scraper hits in production. Read the [blog post](./blog-post.md) for the full story.

## Setup

```bash
pip install -r requirements.txt
export ZYTE_API_KEY=your_key_here   # get one at https://app.zyte.com (free tier)
python app.py
```

Open http://localhost:5055

`ZYTE_API_KEY` is optional. Without it, the `/compare` route falls back to honest demo mode (matched data only for `books.toscrape.com`, an explicit "won't pretend" message for everything else).

## What's in here

| File | What it does |
|---|---|
| `app.py` | Flask server with two routes: `/scrape` (HTML-form scraper) and `/compare` (Zyte API) |
| `zyte_compare.py` | The 20-line standalone Zyte version. Same job, no UI |
| `blog-post.md` | The tutorial walkthrough |

## How `/scrape` works

```
Browser → [submit form] → Flask → fetch URL → BeautifulSoup → return next HTML page
```

Repeat until done or you lose the will to live. Capped at 10 pages so the demo lands without testing the audience's patience.

## The four honest outcomes

The scraper is deliberately fragile so each failure mode is visible. Try different URLs and watch the screen change:

| URL type | What happens |
|---|---|
| `books.toscrape.com` | Works. Click 10 times. "Dignity: GONE." |
| Site that blocks bots | `BLOCKED` screen. HTTP 403 in 600ms. |
| Site that returns 200 but isn't books.toscrape | `EXTRACTION FAILED`. Selectors are site-specific. |
| Anything → `/compare` with key set | Real Zyte response in 10–40s. |
| Category hub URL → `/compare` | `NO MATCH`. Zyte ran, page isn't a product. |
| Anything → `/compare` without key | `NOT RUN`. Honest mode: no key, no fake data. |

## The thesis

The HTTP request was always easy. Reliability has always been the work.

Bans, custom parsers per site, page-type detection, JS rendering, localization. That's what Zyte API absorbs.

## Run the standalone Zyte version

```bash
export ZYTE_API_KEY=your_key_here
python zyte_compare.py
```

That's the entire script. Twenty lines. Returns 20 structured products from `books.toscrape.com` with no setup.

## License

MIT. Do whatever.
