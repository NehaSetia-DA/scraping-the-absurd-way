# I built a scraper out of HTML `<form>` tags. Here's where reality showed up.

I built a web scraper using exclusively HTML `<form>` tags. No JavaScript. No client-side code. One button click per page of results.

The browser was a dumb terminal. The user (me) was the scheduler.

It worked, for about ninety seconds. Then I pointed it at a real-world site and it stopped working in four different ways. None of those ways had anything to do with the HTTP request.

This is a tutorial about those four ways. It's also a story about why "scraping is just an HTTP request" has been a misleading framing for fifteen years, and what actually does the work in production.

Run time: three minutes on your laptop. The full code is at the end.

![The home page of the HTML-forms scraper. One input field, one button, a warning that each page of data costs exactly one button click.](./screenshots/01-home.png)

## What we're building

A two-route Flask app:

- `/scrape` is the HTML-form scraper. It fetches a URL, runs BeautifulSoup over the response, and returns a results page with a button that fetches the next page. The browser holds no state. Pagination is the user clicking.
- `/compare` is the same URL, sent through Zyte API instead. One call. No clicks.

The setup is deliberately stupid. The point isn't the stupidity. The point is to walk every honest failure mode the manual scraper hits in production, and watch what each one costs.

The safe demo site I'm using throughout this is books.toscrape.com. It has 1,000 books across 50 pages of pagination. The numbers in this post are real numbers from real test runs.

![Page 1 of the scraper output: 20 books with titles and prices, a button-clicks counter showing 1, a books-collected counter showing 20.](./screenshots/02-page1.png)

One click. Twenty books. So far so good. Now click again. And again. Watch the counter.

## Wall one: the site says no

I changed the target URL from books.toscrape.com to a product page on a large marketplace. Submitted the form. Got an HTTP 403 in 600ms.

That's the entire story of unblocking, in one screenshot. One request. One refusal. No captcha. No "are you a robot" page. Just a wall.

You can buy your way through this wall. You rotate residential proxies. You fingerprint your TLS handshake correctly. You manage cookies. You back off on a per-domain basis when something starts to look hostile.

None of that is hard to understand. All of it is annoying to maintain. The proxy pool you bought last month is on a blocklist this month. The fingerprint you cloned from real Chrome stopped working when the anti-ban vendor pushed an update.

This is the part that doesn't show up in tutorial code. It shows up in the post-mortem after a 2 AM page from your scraping pipeline.

## Wall two: the request worked. The parser didn't.

I routed the request through a proxy. Got a 200 back. 187,000 bytes of HTML. Ran my BeautifulSoup selectors over the response.

Zero products extracted.

The selectors I wrote for books.toscrape.com (`article.product_pod`, `.price_color`) only exist on books.toscrape.com. Every other site has its own HTML shape. Every site needs its own parser.

This is the wall nobody talks about because it's not glamorous. It isn't anti-ban management. It isn't browser rendering. It's just: someone has to write CSS selectors. For every site. Forever. And then someone has to maintain those selectors when the site ships a redesign in March.

When developers say "I scraped it in an afternoon," they mean one site. The afternoon scales linearly with site count. The maintenance scales linearly with site count multiplied by time.

## Wall three: the page isn't a product

This one was new to me.

I sent a request to a category landing URL on a large marketplace, expecting a list of products. The HTTP call succeeded. The browser rendered. My listing extractor found nothing.

The URL wasn't a product list. It was a browse hub: banners, recommendations, links into deeper categories. No product cards on the page itself.

When I sent the same URL through Zyte API, the response came back with `productList.products: []` and a `metadata.probability` of 0.48%. The API was telling me, in structured form: "I successfully fetched and rendered this page. It is not a product page. Don't pretend otherwise."

That last part matters more than it sounds. The honest empty result beats the fake success. If your scraper invents data when the page doesn't have any, you discover the bug three weeks later when somebody runs analytics on it.

## Wall four: the page works, in the wrong language

A regional subdomain of one site returned the data correctly. Name, price, availability. The data was real. It was also entirely in a script my downstream pipeline didn't speak.

Localization is a wall most tutorials skip because most tutorials use US-default English sites. Real production scraping crosses borders. The same product exists in twelve languages on twelve regional subdomains. Each one needs a slightly different request.

The fix in this case was a five-character URL parameter. Append `?language=en_IN` and the regional subdomain serves English instead of the local script. The fix is small. Knowing the fix exists is the entire job.

## Side by side

Same target. Two universes. Numbers from a real run against books.toscrape.com:

| | HTML forms scraper | Zyte API |
|---|---|---|
| Button clicks | 50 | 0 |
| HTTP calls | 50 | 1 (per page of results) |
| Lines of Python | ~150 | 5 |
| Products extracted | 1,000 | 1,000 |
| Time to last result | 6 minutes | 30 seconds |
| Anti-ban handling | None | Built in |
| Custom parser maintenance | Forever | None |
| Your dignity | GONE | INTACT |

Same problem, different shape of code.

After ten clicks, the manual scraper hands you a summary screen. The "your dignity" line is the comedy. It also happens to be true.

![SCRAPE COMPLETE summary box: total button clicks 10, books extracted 200, pages crawled 10, javascript used 0, lines of python (client-side) 0, your dignity GONE in red. A button below offers to try the Zyte way.](./screenshots/03-complete.png)

Now click "TRY THE ZYTE WAY" and watch the same target run through the API instead.

![The /compare split-screen: HTML FORMS column shows 10 clicks, 200 products, dignity QUESTIONABLE. ZYTE API column shows 0 clicks, 20 products, 8321ms, 20 lines, dignity INTACT. Below is a list of 10 books pulled live from Zyte API.](./screenshots/04-compare.png)

## The 20-line version

This is the entire Zyte side of the demo:

```python
import requests

API_KEY = "YOUR_KEY_HERE"

def scrape(url):
    response = requests.post(
        "https://api.zyte.com/v1/extract",
        auth=(API_KEY, ""),
        json={"url": url, "productList": True},
    )
    response.raise_for_status()
    return response.json()

data = scrape("https://books.toscrape.com")
products = data["productList"]["products"]

print(f"Got {len(products)} products")
for p in products[:5]:
    print(f"  {p['name']}  {p['price']}")
```

The API returns structured product data: name, price, availability, images, brand. No selectors. No proxies. No browser rendering setup. No retry logic in the client.

Zyte API runs all of those things on its side. You get the result.

## Three things that surprised me while building this

**The block isn't the hardest wall. The selector wall is.**

Anti-ban management is a problem you solve once, with the right tool. Custom selectors per site is a problem you solve forever, by paying engineers to maintain code that breaks on someone else's schedule.

**Page-type detection turned out to be useful.**

The fact that a structured extraction API can return "this URL fetched fine but is not a product page" is more useful than I expected. It catches a class of silent-failure bug where your pipeline ingests garbage because the URL technically returned 200.

**Browser rendering and HTTP requests don't share request options.**

When I tried to pass an `Accept-Language` header to Zyte's `browserHtml` extraction mode, the API rejected the call with HTTP 422. Browser-based extraction runs in its own request context. URL-level language hints, where the site supports them, are the cleaner path. I lost twenty minutes finding that out.

## From demo to production

The demo is two files. Production is the same shape, scaled out.

The HTML-form scraper does not scale. It can't. You hit one wall per site. Each wall costs engineering time you don't have.

The Zyte API call scales. The same five lines of Python that pulled 20 products from one URL run unattended across thousands of URLs. You add concurrency. You add retries on the API errors that matter. You stream the results into your warehouse.

The interface stays the same. The product extraction schema stays the same. Anti-ban management, browser rendering, and unblocking happen on Zyte's side. Paid for once. Maintained by people whose entire job is doing that.

That's what enterprise scraping pipelines look like in production at scale. They aren't collections of brittle parsers wrapped in proxy rotation logic. They're calls to a service that absorbs the unstable parts.

## Run the demo

The repo is at [GitHub link, to add]. Setup:

```bash
pip install flask requests beautifulsoup4
python3 app.py
```

Open `http://localhost:5055`. Pick a URL. Watch the manual scraper hit walls. Click through to `/compare` to see the same URL through Zyte API.

The Zyte side needs a free-tier API key from [app.zyte.com](https://app.zyte.com). Free credits cover thousands of URLs. Enough to feel the shape of the difference.

If you want to talk to other engineers doing this work, the [Extract Data Discord](https://discord.com/invite/zyte) is where they are. Most questions you have were asked there last week.

The HTTP request was always easy. Reliability has always been the work. That's what gets paid for.
