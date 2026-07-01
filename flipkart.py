# Tanu360 - Flipkart Mobiles Scraping Under 50000

import re
import pandas as pd
import requests
from bs4 import BeautifulSoup

print("Hello! Welcome to FFlipkart Mobile Scraping Under 50000")
pages_to_scrape = int(input(" Total Pages to Scrape : ").strip())

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}

records = []

for page_number in range(1, pages_to_scrape + 1):
    url = (
        "https://www.flipkart.com/search?q=mobile+under+50000&otracker=search"
        "&otracker1=search&marketplace=FLIPKART&as-show=off&as=off&page=" + str(page_number)
    )
    response = requests.get(url, headers=headers, timeout=20)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    cards = soup.select("a[href*='/p/']")

    if not cards:
        print(f"Page {page_number}: no product cards found")
        continue

    for card in cards:
        text = " ".join(card.stripped_strings)
        title = card.select_one("div.RG5Slk")
        name = title.get_text(" ", strip=True) if title else ""

        price_block = card.select_one("div.hZ3P6w")
        price = price_block.get_text(" ", strip=True) if price_block else ""

        rating_block = card.select_one("span.PvbNMB")
        rating_text = rating_block.get_text(" ", strip=True) if rating_block else ""
        rating_match = re.search(r"([0-9.]+)", rating_text)
        review_score = rating_match.group(1) if rating_match else ""

        review_count_match = re.search(r"([0-9,]+)\s+Reviews?", rating_text, re.IGNORECASE)
        review_count = review_count_match.group(1).replace(",", "") if review_count_match else ""

        description = " | ".join(
            li.get_text(" ", strip=True) for li in card.select("ul.HwRTzP li")
        )

        records.append({
            "Product Name": name,
            "Price": price,
            "Description": description,
            "Reviews Score": review_score,
            "Reviews Count": review_count,
        })

    df = pd.DataFrame(records)
    df.to_csv("flipkart_data.csv", sep=",", encoding="utf-8-sig", index=False)
    print(f"\n==> Page {page_number} Data :\n")
    print("--------------------")
    print(df.head())