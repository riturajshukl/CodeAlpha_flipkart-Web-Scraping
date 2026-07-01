import pandas as pd
from playwright.sync_api import sync_playwright

url = 'https://www.flipkart.com/search?q=mobile+under+50000'

records = []
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36')
    page.goto(url, wait_until='networkidle', timeout=60000)
    cards = page.locator('a[href*="/p/"]').all()
    print('cards', len(cards))
    for card in cards:
        text = card.inner_text()
        href = card.get_attribute('href') or ''
        name = ''
        price = ''
        description = ''
        reviews = ''
        review_count = ''
        title_el = card.locator('div.RG5Slk').first
        if title_el.count():
            name = title_el.inner_text().strip()
        price_el = card.locator('div.hZ3P6w').first
        if price_el.count():
            price = price_el.inner_text().strip()
        rating_el = card.locator('span.PvbNMB').first
        if rating_el.count():
            rating_text = rating_el.inner_text().strip()
            import re
            m = re.search(r'([0-9.]+)', rating_text)
            if m:
                reviews = m.group(1)
            c = re.search(r'([0-9,]+)\s+Reviews?', rating_text, re.I)
            if c:
                review_count = c.group(1).replace(',', '')
        desc_items = card.locator('ul.HwRTzP li').all()
        if desc_items:
            description = ' | '.join(item.inner_text().strip() for item in desc_items if item.inner_text().strip())
        records.append({
            'Product Name': name,
            'Price': price,
            'Description': description,
            'Reviews Score': reviews,
            'Reviews Count': review_count,
            'Link': href,
        })
    browser.close()

pd.DataFrame(records).to_csv('flipkart_data.csv', index=False, encoding='utf-8-sig')
print(pd.DataFrame(records).head())
