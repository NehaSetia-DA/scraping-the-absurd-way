"""
The HTML forms scraper: 50 manual clicks, gets blocked on real sites.
The Zyte way: this script. Runs unattended. Handles bans automatically.
"""

import os
import requests

API_KEY = os.environ.get("ZYTE_API_KEY", "")  # https://app.zyte.com — export ZYTE_API_KEY=...
if not API_KEY:
    raise SystemExit("set ZYTE_API_KEY env var first (get a key at https://app.zyte.com)")

def scrape_with_zyte(url: str) -> dict:
    response = requests.post(
        "https://api.zyte.com/v1/extract",
        auth=(API_KEY, ""),
        json={
            "url": url,
            "productList": True,
        },
    )
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    url = "https://books.toscrape.com"

    print(f"Fetching: {url}")
    print("No clicks. No proxy setup. No ban management. Just this.\n")

    data = scrape_with_zyte(url)

    products = data.get("productList", {}).get("products", [])
    print(f"Extracted {len(products)} products\n")

    for p in products[:5]:
        name = p.get("name", "—")
        price = p.get("price", "—")
        print(f"  {name[:55]:<55} {price}")

    print(f"\n... and {len(products) - 5} more.")
    print("\nZyte handled: unblocking, rendering, extraction schema.")
    print("You wrote: 20 lines.")
