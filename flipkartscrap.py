import re
import pandas as pd
import requests
from bs4 import BeautifulSoup


def extract_review_count(text: str) -> str:
    text = text.strip()
    match = re.search(r'([\d,]+)\s+Reviews?', text, re.IGNORECASE)
    if match:
        return match.group(1).replace(',', '')
    match = re.search(r'([\d,]+)', text)
    return match.group(1).replace(',', '') if match else ''


def scrape_flipkart(pages_to_scrape: int) -> pd.DataFrame:
    headers = {
        'User-Agent': (
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
            'AppleWebKit/537.36 (KHTML, like Gecko) '
            'Chrome/115.0.0.0 Safari/537.36'
        )
    }

    records = []

    for page_number in range(1, pages_to_scrape + 1):
        url = (
            'https://flipkart.com/search?q=mobile+under+50000&otracker=search&otracker1=search'
            '&marketplace=FLIPKART&as-show=off&as=off&page=' + str(page_number)
        )

        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            print(f'Page {page_number}: request failed with status {response.status_code}')
            continue

        soup = BeautifulSoup(response.text, 'lxml')
        box = soup.find('div', class_='_1YokD2 _3Mn1Gg')
        if box is None:
            print(f'Page {page_number}: product container not found')
            continue

        names = [name.get_text(strip=True) for name in box.find_all('div', class_='_4rR01T')]
        prices = [price.get_text(strip=True) for price in box.find_all('div', class_='_30jeq3 _1_WHN1')]
        descriptions = [
            ' | '.join(item.stripped_strings) for item in box.find_all('ul', class_='_1xgFaf')
        ]
        review_scores = [review.get_text(strip=True) for review in box.find_all('div', class_='_3LWZlK')]
        review_counts = [
            extract_review_count(span.get_text(' ', strip=True))
            for span in box.find_all('span', class_='_2_R_DZ')
        ]

        page_length = min(
            len(names),
            len(prices),
            len(descriptions),
            len(review_scores),
            len(review_counts),
        )

        if page_length == 0:
            print(f'Page {page_number}: no complete product entries found')
            continue

        for index in range(page_length):
            records.append(
                {
                    'Product Name': names[index],
                    'Price': prices[index],
                    'Description': descriptions[index],
                    'Reviews Score': review_scores[index],
                    'Reviews Count': review_counts[index],
                }
            )

        print(f'Page {page_number}: extracted {page_length} product rows')

    return pd.DataFrame(records)


if __name__ == '__main__':
    try:
        pages_to_scrape = int(input('Total Pages to Scrape: ').strip())
    except ValueError:
        print('Please enter a valid integer for the number of pages.')
    else:
        data_frame = scrape_flipkart(pages_to_scrape)
        if data_frame.empty:
            print('No data was scraped.')
        else:
            csv_path = 'flipkart_data.csv'
            data_frame.to_csv(csv_path, sep=',', encoding='utf-8-sig', index=False)
            print(f'Scraped {len(data_frame)} rows and saved to {csv_path}')
