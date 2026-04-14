import requests
from bs4 import BeautifulSoup
import json
import time
import re
import sys

BASE_URL = "https://repossessedhousesforsale.com/properties/"
MAX_PAGES = 5

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


def fetch_page(page_num):
    url = BASE_URL if page_num == 1 else f"{BASE_URL}?pg={page_num}"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        return resp.text
    except requests.RequestException as e:
        print(f"  [!] Failed to fetch page {page_num}: {e}")
        return None


def extract_location(title):
    parts = title.split(" in ")
    if len(parts) > 1:
        return parts[-1].strip()
    parts = title.split(", ")
    if len(parts) >= 2:
        return ", ".join(parts[-2:]).strip()
    return ""


def parse_price(text):
    match = re.search(r"£\s?([\d,]+)", text)
    if match:
        return int(match.group(1).replace(",", ""))
    return None


def parse_listings(html):
    soup = BeautifulSoup(html, "lxml")
    listings = []

    title_links = soup.select("a.archive-properties-title-link")

    for link in title_links:
        title = link.get_text(strip=True)
        href = link.get("href", "")

        if not title or "/properties/" not in href:
            continue

        location = extract_location(title)

        card = link.find_parent()
        price_val = None
        if card:
            parent_block = card.find_parent()
            if parent_block:
                raw_text = parent_block.get_text(" ", strip=True)
                price_val = parse_price(raw_text)

        listing = {
            "title": title,
            "price": price_val,
            "location": location,
            "link": href if href.startswith("http") else f"https://repossessedhousesforsale.com{href}",
        }
        listings.append(listing)

    return listings


def scrape(pages=MAX_PAGES):
    all_listings = []
    print(f"Scraping {pages} page(s) from Edifice Group listings...\n")

    for page in range(1, pages + 1):
        print(f"  Fetching page {page}...")
        html = fetch_page(page)

        if not html:
            continue

        page_listings = parse_listings(html)
        print(f"  Found {len(page_listings)} listings on page {page}")
        all_listings.extend(page_listings)

        if page < pages:
            time.sleep(1.5)

    return all_listings


def save_results(listings, output_path):
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(listings, f, indent=2, ensure_ascii=False)
    print(f"\nSaved {len(listings)} listings to {output_path}")


if __name__ == "__main__":
    pages = int(sys.argv[1]) if len(sys.argv) > 1 else MAX_PAGES
    results = scrape(pages)

    if not results:
        print("\nNo listings found. The site structure may have changed.")
        sys.exit(1)

    save_results(results, "../listings.json")
    print("Done.")
