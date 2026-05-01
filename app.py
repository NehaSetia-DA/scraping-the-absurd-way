import os
import time
from flask import Flask, request
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

app = Flask(__name__)

BASE_URL = "https://books.toscrape.com"
ZYTE_API_KEY = os.environ.get("ZYTE_API_KEY", "")
MAX_PAGES = 10

DEMO_BOOKS = [
    {"title": "A Light in the Attic", "price": "£51.77"},
    {"title": "Tipping the Velvet", "price": "£53.74"},
    {"title": "Soumission", "price": "£50.10"},
    {"title": "Sharp Objects", "price": "£47.82"},
    {"title": "Sapiens: A Brief History of Humankind", "price": "£54.23"},
    {"title": "The Requiem Red", "price": "£22.65"},
    {"title": "The Dirty Little Secrets of Getting Your Dream Job", "price": "£33.34"},
    {"title": "The Coming Woman: A Novel Based on the Life of the Infamous Feminist", "price": "£17.93"},
    {"title": "The Boys in the Boat: Nine Americans and Their Epic Quest", "price": "£22.60"},
    {"title": "The Black Maria", "price": "£52.15"},
    {"title": "Starving Hearts (Triangular Trade Trilogy, #1)", "price": "£13.99"},
    {"title": "Shakespeare's Sonnets", "price": "£20.66"},
    {"title": "Set Me Free", "price": "£17.46"},
    {"title": "Scott Pilgrim's Precious Little Life", "price": "£52.29"},
    {"title": "Rip it Up and Start Again", "price": "£35.02"},
    {"title": "Our Band Could Be Your Life", "price": "£57.25"},
    {"title": "Olio", "price": "£23.88"},
    {"title": "Mesaerion: The Best Science Fiction Stories 1800-1849", "price": "£37.59"},
    {"title": "Libertarianism for Beginners", "price": "£51.33"},
    {"title": "It's Only the Himalayas", "price": "£45.17"},
]

STYLE = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=VT323&display=swap');
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: #0a0a0a; color: #00ff41;
    font-family: 'Share Tech Mono', monospace;
    min-height: 100vh; padding: 40px 20px;
    background-image: repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(0,255,65,0.015) 2px, rgba(0,255,65,0.015) 4px);
  }
  .terminal {
    max-width: 780px; margin: 0 auto;
    border: 1px solid #00ff41; padding: 40px;
    position: relative;
    box-shadow: 0 0 40px rgba(0,255,65,0.15), inset 0 0 40px rgba(0,0,0,0.5);
  }
  .terminal::before {
    content: '[ HTML-SCRAPER v0.0.1 ] [ NO JS ] [ ONE CLICK AT A TIME ]';
    position: absolute; top: -10px; left: 20px;
    background: #0a0a0a; padding: 0 10px;
    font-size: 11px; color: #00ff41; opacity: 0.7; letter-spacing: 1px;
  }
  .ascii-title {
    font-family: 'VT323', monospace; font-size: 52px; line-height: 1;
    color: #00ff41; text-shadow: 0 0 20px rgba(0,255,65,0.5);
    margin-bottom: 8px; letter-spacing: 2px;
  }
  .subtitle { font-size: 12px; opacity: 0.5; margin-bottom: 40px; letter-spacing: 2px; }
  .prompt { color: #00ff41; font-size: 14px; margin-bottom: 12px; opacity: 0.8; letter-spacing: 1px; }
  .prompt::before { content: '> '; opacity: 0.5; }
  input[type="text"] {
    width: 100%; background: transparent; border: none;
    border-bottom: 1px solid #00ff41; color: #00ff41;
    font-family: 'Share Tech Mono', monospace; font-size: 16px;
    padding: 10px 0; outline: none; margin-bottom: 32px; letter-spacing: 1px;
  }
  input[type="text"]::placeholder { color: #00ff4155; }
  input[type="text"]:focus { box-shadow: 0 2px 0 0 rgba(0,255,65,0.3); }
  .scrape-btn {
    display: block; width: 100%; padding: 20px;
    background: transparent; border: 1px solid #00ff41;
    color: #00ff41; font-family: 'VT323', monospace;
    font-size: 36px; letter-spacing: 6px; cursor: pointer; transition: all 0.1s;
  }
  .scrape-btn:hover { background: #00ff41; color: #0a0a0a; box-shadow: 0 0 30px rgba(0,255,65,0.4); }
  .scrape-btn:active { transform: scale(0.98); }
  .click-counter { text-align: center; font-size: 11px; opacity: 0.4; margin-top: 12px; letter-spacing: 2px; }
  .divider { border: none; border-top: 1px solid #00ff4133; margin: 32px 0; }
  .status-line { font-size: 12px; opacity: 0.6; margin-bottom: 10px; letter-spacing: 1px; }
  .status-line span { color: #00ff41; opacity: 1; }
  .book-row {
    display: flex; justify-content: space-between; align-items: baseline;
    padding: 10px 0; border-bottom: 1px solid #00ff4115; gap: 16px;
  }
  .book-title { font-size: 13px; flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; opacity: 0.85; }
  .book-price {
    font-family: 'VT323', monospace; font-size: 22px; color: #00ff41;
    white-space: nowrap; text-shadow: 0 0 8px rgba(0,255,65,0.4);
  }
  .next-btn {
    display: block; width: 100%; padding: 16px; background: transparent;
    border: 1px solid #00ff4166; color: #00ff41;
    font-family: 'VT323', monospace; font-size: 28px; letter-spacing: 4px;
    cursor: pointer; margin-top: 28px; transition: all 0.1s;
  }
  .next-btn:hover { border-color: #00ff41; background: rgba(0,255,65,0.05); box-shadow: 0 0 20px rgba(0,255,65,0.2); }
  .give-up-btn {
    display: block; width: 100%; padding: 14px; background: transparent;
    border: 1px solid #ff004433; color: #ff004488;
    font-family: 'VT323', monospace; font-size: 22px; letter-spacing: 4px;
    cursor: pointer; margin-top: 12px; text-decoration: none; text-align: center; transition: all 0.1s;
  }
  .give-up-btn:hover { border-color: #ff0044; color: #ff0044; }
  .summary-box { border: 1px solid #00ff4144; padding: 28px; margin-top: 40px; background: rgba(0,255,65,0.02); }
  .summary-title { font-family: 'VT323', monospace; font-size: 36px; margin-bottom: 20px; letter-spacing: 2px; }
  .summary-stat {
    font-size: 13px; opacity: 0.7; margin-bottom: 10px; letter-spacing: 1px;
    display: flex; justify-content: space-between;
    border-bottom: 1px solid #00ff4110; padding-bottom: 8px;
  }
  .summary-stat span { color: #00ff41; opacity: 1; font-family: 'VT323', monospace; font-size: 20px; }
  .error-box { border: 1px solid #ff004466; padding: 24px; color: #ff0044; margin-top: 20px; font-size: 13px; line-height: 1.8; }
  .error-title { font-family: 'VT323', monospace; font-size: 32px; margin-bottom: 16px; letter-spacing: 2px; }
  .error-detail { opacity: 0.7; font-size: 11px; margin-top: 16px; border-top: 1px solid #ff004422; padding-top: 12px; }
  .demo-badge { display: inline-block; border: 1px solid #ffaa00; color: #ffaa00; font-size: 10px; padding: 2px 8px; letter-spacing: 2px; margin-left: 12px; vertical-align: middle; }
  .blink { animation: blink 1s step-end infinite; }
  @keyframes blink { 50% { opacity: 0; } }
  .start-over-btn {
    display: block; width: 100%; padding: 14px; background: transparent;
    border: 1px solid #00ff4166; color: #00ff41;
    font-family: 'VT323', monospace; font-size: 22px; letter-spacing: 4px;
    text-decoration: none; text-align: center; margin-top: 16px; transition: all 0.1s;
  }
  .start-over-btn:hover { background: rgba(0,255,65,0.05); border-color: #00ff41; }
</style>
"""

def get_html_page(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }
    try:
        r = requests.get(url, headers=headers, timeout=10)
        r.raise_for_status()
        return BeautifulSoup(r.content, "html.parser"), None
    except requests.exceptions.HTTPError as e:
        return None, f"HTTP {e.response.status_code}: the site blocked the request. no proxy rotation. no ban management. just a wall."
    except requests.exceptions.ConnectionError:
        return None, "connection refused. the site does not want to talk to us."
    except requests.exceptions.Timeout:
        return None, "request timed out. the site is ignoring us."
    except Exception as e:
        return None, str(e)

def extract_books(soup, page_url):
    books = []
    for article in soup.select("article.product_pod"):
        title_el = article.select_one("h3 > a")
        price_el = article.select_one(".price_color")
        if title_el and price_el:
            books.append({
                "title": title_el.get("title", title_el.text).strip(),
                "price": price_el.text.strip().replace("\xa3", "£")
            })
    next_el = soup.select_one("li.next > a")
    next_url = urljoin(page_url, next_el["href"]) if next_el else None
    return books, next_url

def get_demo_books(page_num):
    per_page = 10
    start = ((page_num - 1) % 2) * per_page
    return DEMO_BOOKS[start:start + per_page], page_num < MAX_PAGES

def render_book_rows(books):
    return "\n".join([
        f'<div class="book-row"><div class="book-title">{b["title"]}</div><div class="book-price">{b["price"]}</div></div>'
        for b in books
    ])

@app.route("/", methods=["GET"])
def index():
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>HTML Scraper</title>
  {STYLE}
</head>
<body>
  <div class="terminal">
    <div class="ascii-title">HTML SCRAPER</div>
    <div class="subtitle">NO JAVASCRIPT &nbsp;·&nbsp; NO CLIENT-SIDE CODE &nbsp;·&nbsp; JUST &lt;FORM&gt; TAGS<span class="blink">_</span></div>
    <form action="/scrape" method="GET">
      <div class="prompt">enter target url</div>
      <input type="text" name="url" value="{BASE_URL}" placeholder="https://..." autocomplete="off" spellcheck="false"/>
      <input type="hidden" name="clicks" value="0">
      <input type="hidden" name="total_books" value="0">
      <input type="hidden" name="page" value="1">
      <input type="hidden" name="demo" value="0">
      <button type="submit" class="scrape-btn">[ SCRAPE ]</button>
    </form>
    <div class="click-counter">warning: each page of data costs exactly one button click</div>
  </div>
</body>
</html>"""

@app.route("/scrape", methods=["GET"])
def scrape():
    url = request.args.get("url", BASE_URL)
    clicks = int(request.args.get("clicks", 0)) + 1
    total_books = int(request.args.get("total_books", 0))
    page_num = int(request.args.get("page", 1))
    demo_mode = request.args.get("demo", "0") == "1"

    if not demo_mode:
        soup, error = get_html_page(url)
    else:
        soup, error = None, "demo mode"

    if error and not demo_mode:
        return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"><title>BLOCKED</title>{STYLE}</head>
<body>
  <div class="terminal">
    <div class="ascii-title" style="color:#ff0044">BLOCKED<span class="blink" style="color:#ff0044">_</span></div>
    <div class="error-box">
      <div class="error-title">REQUEST FAILED</div>
      {error}
      <div class="error-detail">
        clicks used: {clicks} &nbsp;|&nbsp; books collected before dying: {total_books}<br><br>
        you made one request. the site said no. this is what scraping looks like without
        proxy rotation, ban management, or browser rendering. game over.
      </div>
    </div>
    <br>
    <form action="/scrape" method="GET">
      <input type="hidden" name="url" value="{url}">
      <input type="hidden" name="clicks" value="{clicks}">
      <input type="hidden" name="total_books" value="{total_books}">
      <input type="hidden" name="page" value="{page_num}">
      <input type="hidden" name="demo" value="1">
      <button type="submit" class="next-btn" style="border-color:#ffaa00; color:#ffaa00">[ CONTINUE IN DEMO MODE ]</button>
    </form>
    <form action="/compare" method="GET" style="margin-top:12px">
      <input type="hidden" name="url" value="{url}">
      <input type="hidden" name="html_clicks" value="{clicks}">
      <input type="hidden" name="html_books" value="{total_books}">
      <button type="submit" class="next-btn" style="border-color:#00ff41">[ TRY THE ZYTE WAY &rarr; ]</button>
    </form>
    <a href="/" class="give-up-btn">[ START OVER ]</a>
  </div>
</body>
</html>"""

    if soup:
        books, next_url = extract_books(soup, url)
        has_next = bool(next_url) and page_num < MAX_PAGES
    else:
        books, has_next = get_demo_books(page_num)
        next_url = f"{BASE_URL}/catalogue/page-{page_num + 1}.html" if has_next else None

    if not demo_mode and soup and page_num == 1 and len(books) == 0:
        html_size = len(str(soup))
        return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"><title>EXTRACTION FAILED</title>{STYLE}</head>
<body>
  <div class="terminal">
    <div class="ascii-title" style="color:#ffaa00">EXTRACTION FAILED<span class="blink" style="color:#ffaa00">_</span></div>
    <div class="error-box" style="border-color:#ffaa0066; color:#ffaa00">
      <div class="error-title" style="color:#ffaa00">REQUEST: 200 OK</div>
      <div class="status-line">html received: <span style="color:#ffaa00">{html_size:,} bytes</span></div>
      <div class="status-line">products extracted: <span style="color:#ff0044">0</span></div>
      <br>
      reason: the selectors (<span style="color:#00ff41">article.product_pod</span>, <span style="color:#00ff41">.price_color</span>)
      only exist on books.toscrape.com. every other site has its own html shape. every site needs its own parser.
      <div class="error-detail" style="border-color:#ffaa0033; color:#ffaa0099">
        the request worked. the extraction didn't. this is the second wall
        scrapers hit — even when you don't get blocked, you still need custom
        logic for every single site. forever.
      </div>
    </div>
    <br>
    <form action="/compare" method="GET">
      <input type="hidden" name="url" value="{url}">
      <input type="hidden" name="html_clicks" value="{clicks}">
      <input type="hidden" name="html_books" value="0">
      <button type="submit" class="next-btn" style="border-color:#00ff41">[ TRY THE ZYTE WAY &rarr; ]</button>
    </form>
    <a href="/" class="give-up-btn">[ START OVER ]</a>
  </div>
</body>
</html>"""

    total_books += len(books)
    book_rows = render_book_rows(books)
    demo_badge = '<span class="demo-badge">DEMO DATA</span>' if demo_mode else ''

    if has_next and next_url:
        action_section = f"""
    <form action="/scrape" method="GET">
      <input type="hidden" name="url" value="{next_url}">
      <input type="hidden" name="clicks" value="{clicks}">
      <input type="hidden" name="total_books" value="{total_books}">
      <input type="hidden" name="page" value="{page_num + 1}">
      <input type="hidden" name="demo" value="{'1' if demo_mode else '0'}">
      <button type="submit" class="next-btn">[ NEXT PAGE &rarr; ]</button>
    </form>
    <a href="/" class="give-up-btn">[ I GIVE UP ]</a>"""
    else:
        dignity = "INTACT" if clicks < 4 else ("QUESTIONABLE" if clicks < 8 else "GONE")
        dignity_color = "#00ff41" if dignity == "INTACT" else "#ff0044"
        action_section = f"""
    <div class="summary-box">
      <div class="summary-title">SCRAPE COMPLETE<span class="blink">_</span></div>
      <div class="summary-stat"><span>total button clicks</span><span>{clicks}</span></div>
      <div class="summary-stat"><span>books extracted</span><span>{total_books}</span></div>
      <div class="summary-stat"><span>pages crawled</span><span>{page_num}</span></div>
      <div class="summary-stat"><span>javascript used</span><span>0</span></div>
      <div class="summary-stat"><span>lines of python (client-side)</span><span>0</span></div>
      <div class="summary-stat"><span>your dignity</span><span style="color:{dignity_color}">{dignity}</span></div>
    </div>
    <form action="/compare" method="GET" style="margin-top:16px">
      <input type="hidden" name="url" value="{BASE_URL}">
      <input type="hidden" name="html_clicks" value="{clicks}">
      <input type="hidden" name="html_books" value="{total_books}">
      <button type="submit" class="next-btn" style="border-color:#ffaa00; color:#ffaa00">[ NOW TRY THE ZYTE WAY &rarr; ]</button>
    </form>
    <a href="/" class="start-over-btn">[ SCRAPE SOMETHING ELSE ]</a>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>HTML Scraper — Page {page_num}</title>
  {STYLE}
</head>
<body>
  <div class="terminal">
    <div class="ascii-title">PAGE {page_num} {demo_badge}<span class="blink">_</span></div>
    <div class="status-line">url: <span>{url[:65]}{"..." if len(url) > 65 else ""}</span></div>
    <div class="status-line">button clicks: <span>{clicks}</span> &nbsp;|&nbsp; books collected: <span>{total_books}</span></div>
    <hr class="divider">
    <div class="prompt">extracted {len(books)} books this page</div>
    <br>
    {book_rows}
    {action_section}
  </div>
</body>
</html>"""

DEMO_ZYTE_PRODUCTS = [
    {"name": b["title"], "price": b["price"].replace("£", "")} for b in DEMO_BOOKS
]

def force_english(url):
    """Append a language hint for sites that localize by URL param."""
    if "amazon.in" in url and "language=" not in url:
        sep = "&" if "?" in url else "?"
        return f"{url}{sep}language=en_IN"
    return url

def scrape_with_zyte(url):
    """Returns (products, status, message).
    status ∈ {"live", "live_empty", "demo_match", "no_key", "error"}.
    Only "live" and "demo_match" carry products; others return [].
    """
    if not ZYTE_API_KEY:
        if "books.toscrape.com" in url:
            return DEMO_ZYTE_PRODUCTS, "demo_match", None
        return [], "no_key", None
    try:
        r = requests.post(
            "https://api.zyte.com/v1/extract",
            auth=(ZYTE_API_KEY, ""),
            json={
                "url": force_english(url),
                "product": True,
                "productList": True,
                "productOptions": {"extractFrom": "browserHtml"},
                "productListOptions": {"extractFrom": "browserHtml"},
            },
            timeout=90,
        )
        r.raise_for_status()
        data = r.json()
        products = data.get("productList", {}).get("products", [])
        prob = None
        if not products and data.get("product"):
            p = data["product"]
            prob = (p.get("metadata") or {}).get("probability")
            if p.get("name") and (prob is None or prob >= 0.5):
                products = [{"name": p["name"], "price": p.get("price", "—")}]
        if not products:
            msg = f"page is not a product or product list (probability: {prob:.2%})" if prob is not None else "page is not a product or product list"
            return [], "live_empty", msg
        return products, "live", None
    except Exception as e:
        return [], "error", str(e)

@app.route("/compare", methods=["GET"])
def compare():
    url = request.args.get("url", BASE_URL)
    html_clicks = int(request.args.get("html_clicks", 0))
    html_books = int(request.args.get("html_books", 0))
    run = request.args.get("run") == "1"

    if not run:
        from urllib.parse import urlencode
        next_url = "/compare?" + urlencode({
            "url": url, "html_clicks": html_clicks,
            "html_books": html_books, "run": "1",
        })
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta http-equiv="refresh" content="0;url={next_url}">
  <title>contacting zyte...</title>
  {STYLE}
</head>
<body>
  <div class="terminal">
    <div class="ascii-title">CONTACTING ZYTE<span class="blink">_</span></div>
    <div class="subtitle">UNBLOCKING &nbsp;·&nbsp; RENDERING &nbsp;·&nbsp; EXTRACTING<span class="blink">_</span></div>
    <br>
    <div class="status-line">target: <span>{url[:70]}{"..." if len(url) > 70 else ""}</span></div>
    <div class="status-line">expected wait: <span>10–40s (depends on site)</span></div>
    <br>
    <div class="error-box" style="border-color:#00ff4166; color:#00ff41">
      <div class="error-title">WHAT'S HAPPENING RIGHT NOW</div>
      zyte is rotating proxies, solving anti-bot, rendering javascript,
      and extracting structured products — server-side, for you.
      <div class="error-detail" style="border-color:#00ff4122; color:#00ff4199">
        this wait is the story. every second here is a thing you didn't have to
        build. page will refresh automatically when results are ready.
      </div>
    </div>
  </div>
</body>
</html>"""

    t0 = time.time()
    products, status, err = scrape_with_zyte(url)
    elapsed_ms = int((time.time() - t0) * 1000)

    has_data = status in ("live", "demo_match")
    shown = products[:10]
    product_rows = "\n".join([
        f'<div class="book-row"><div class="book-title">{p.get("name", "—")}</div>'
        f'<div class="book-price">{p.get("price", "—")}</div></div>'
        for p in shown
    ])

    if status == "live":
        title_badge = ''
        right_stats = f"""
        <div class="summary-stat"><span>button clicks</span><span>0</span></div>
        <div class="summary-stat"><span>products returned</span><span>{len(products)}</span></div>
        <div class="summary-stat"><span>time elapsed</span><span>{elapsed_ms}ms</span></div>
        <div class="summary-stat"><span>lines of python</span><span>20</span></div>
        <div class="summary-stat"><span>your dignity</span><span>INTACT</span></div>"""
        results_section = f"""
    <hr class="divider">
    <div class="prompt">first {len(shown)} products from zyte</div>
    <br>
    {product_rows}"""
        note = 'live from zyte api'
    elif status == "demo_match":
        title_badge = '<span class="demo-badge">DEMO DATA</span>'
        right_stats = f"""
        <div class="summary-stat"><span>button clicks</span><span>0</span></div>
        <div class="summary-stat"><span>products returned</span><span>{len(products)} (demo)</span></div>
        <div class="summary-stat"><span>time elapsed</span><span>{elapsed_ms}ms</span></div>
        <div class="summary-stat"><span>lines of python</span><span>20</span></div>
        <div class="summary-stat"><span>your dignity</span><span>INTACT</span></div>"""
        results_section = f"""
    <hr class="divider">
    <div class="prompt">first {len(shown)} demo products (url matched books.toscrape.com)</div>
    <br>
    {product_rows}"""
        note = 'no ZYTE_API_KEY set — showing matched demo data for books.toscrape.com'
    elif status == "live_empty":
        title_badge = '<span class="demo-badge" style="border-color:#ffaa00; color:#ffaa00">NO MATCH</span>'
        right_stats = f"""
        <div class="summary-stat"><span>button clicks</span><span>0</span></div>
        <div class="summary-stat"><span>http response</span><span>200 OK</span></div>
        <div class="summary-stat"><span>products returned</span><span style="color:#ffaa00">0</span></div>
        <div class="summary-stat"><span>time elapsed</span><span>{elapsed_ms}ms</span></div>
        <div class="summary-stat"><span>reason</span><span style="color:#ffaa00">SCHEMA MISMATCH</span></div>"""
        results_section = f"""
    <hr class="divider">
    <div class="error-box" style="border-color:#ffaa0066; color:#ffaa00">
      <div class="error-title" style="color:#ffaa00">ZYTE RAN — PAGE ISN'T A PRODUCT</div>
      zyte fetched, unblocked, and rendered the url successfully. but this page
      isn't a product page or a product listing — it's a browse/category hub, a
      homepage, or something else.
      <div class="error-detail" style="border-color:#ffaa0033; color:#ffaa0099">
        {err}<br><br>
        try a product detail url (e.g. /dp/…) or a product listing (e.g. /s?k=… or a category
        with product cards). zyte extracts what's actually on the page — it won't invent
        products that aren't there.
      </div>
    </div>"""
        note = 'zyte api ran successfully — page just isn\'t a product/list'
    elif status == "no_key":
        title_badge = '<span class="demo-badge" style="border-color:#ff0044; color:#ff0044">NOT RUN</span>'
        right_stats = f"""
        <div class="summary-stat"><span>button clicks</span><span>—</span></div>
        <div class="summary-stat"><span>products returned</span><span style="color:#ff0044">DID NOT RUN</span></div>
        <div class="summary-stat"><span>reason</span><span style="color:#ff0044">NO API KEY</span></div>
        <div class="summary-stat"><span>lines of python</span><span>20</span></div>
        <div class="summary-stat"><span>your dignity</span><span>—</span></div>"""
        results_section = f"""
    <hr class="divider">
    <div class="error-box" style="border-color:#ffaa0066; color:#ffaa00">
      <div class="error-title" style="color:#ffaa00">CAN'T FETCH THIS URL</div>
      no <span style="color:#00ff41">ZYTE_API_KEY</span> is set, and this url is not books.toscrape.com,
      so we won't pretend to have results for it.
      <div class="error-detail" style="border-color:#ffaa0033; color:#ffaa0099">
        to actually run this against {url[:60]}{"..." if len(url) > 60 else ""}:<br><br>
        1. get a key at app.zyte.com<br>
        2. <span style="color:#00ff41">export ZYTE_API_KEY=...</span><br>
        3. restart the server<br>
        4. click the button again
      </div>
    </div>"""
        note = 'honest mode: no key, no fake data'
    else:  # status == "error"
        title_badge = '<span class="demo-badge" style="border-color:#ff0044; color:#ff0044">ERROR</span>'
        right_stats = f"""
        <div class="summary-stat"><span>button clicks</span><span>0</span></div>
        <div class="summary-stat"><span>products returned</span><span style="color:#ff0044">0</span></div>
        <div class="summary-stat"><span>time elapsed</span><span>{elapsed_ms}ms</span></div>
        <div class="summary-stat"><span>status</span><span style="color:#ff0044">API ERROR</span></div>
        <div class="summary-stat"><span>lines of python</span><span>20</span></div>"""
        results_section = f"""
    <hr class="divider">
    <div class="error-box">
      <div class="error-title">ZYTE API ERROR</div>
      {err}
    </div>"""
        note = 'zyte api call failed — see error above'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>HTML Scraper vs Zyte</title>
  {STYLE}
  <style>
    .split {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 32px; }}
    .split .col {{ border: 1px solid #00ff4144; padding: 20px; }}
    .split .col.left {{ border-color: #ff004466; }}
    .col-title {{ font-family: 'VT323', monospace; font-size: 26px; letter-spacing: 2px; margin-bottom: 16px; }}
    .col.left .col-title {{ color: #ff0044; }}
    .col.right .col-title {{ color: #00ff41; }}
    .note {{ font-size: 11px; opacity: 0.5; margin-top: 12px; letter-spacing: 1px; }}
  </style>
</head>
<body>
  <div class="terminal" style="max-width: 920px">
    <div class="ascii-title">THE COMPARISON {title_badge}<span class="blink">_</span></div>
    <div class="subtitle">SAME TARGET &nbsp;·&nbsp; TWO UNIVERSES<span class="blink">_</span></div>
    <div class="status-line">target url: <span>{url[:75]}{"..." if len(url) > 75 else ""}</span></div>
    <br>

    <div class="split">
      <div class="col left">
        <div class="col-title">HTML FORMS</div>
        <div class="summary-stat"><span>button clicks</span><span>{html_clicks}</span></div>
        <div class="summary-stat"><span>products collected</span><span>{html_books}</span></div>
        <div class="summary-stat"><span>ban management</span><span>NONE</span></div>
        <div class="summary-stat"><span>rendering</span><span>NONE</span></div>
        <div class="summary-stat"><span>your dignity</span><span style="color:#ff0044">QUESTIONABLE</span></div>
      </div>
      <div class="col right">
        <div class="col-title">ZYTE API</div>{right_stats}
      </div>
    </div>
    {results_section}

    <div class="summary-box" style="margin-top:32px">
      <div class="summary-title">THE PUNCHLINE<span class="blink">_</span></div>
      <div class="status-line">the request is easy. the hard part is <span>bans, rendering, scale</span>.</div>
      <div class="status-line">that's what zyte absorbs.</div>
      <div class="note">{note}</div>
    </div>

    <a href="/" class="start-over-btn">[ RUN IT AGAIN ]</a>
  </div>
</body>
</html>"""

if __name__ == "__main__":
    print("\n" + "="*50)
    print("  HTML SCRAPER running at http://localhost:5055")
    print("  Zero JS. Zero client Python. Just forms.")
    print(f"  Zyte API key: {'SET' if ZYTE_API_KEY else 'unset (will use demo data)'}")
    print("="*50 + "\n")
    app.run(debug=False, port=5055)
