import requests, re
from bs4 import BeautifulSoup
url='https://www.flipkart.com/search?q=mobile+under+50000'
headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'}
r=requests.get(url, headers=headers, timeout=20)
print('status', r.status_code)
soup=BeautifulSoup(r.text, 'html.parser')
print('title', soup.title.text if soup.title else '')
print('contains login', 'login' in r.text.lower())
print('contains product', 'product' in r.text.lower())
for tag in soup.find_all(['div','a','span','li'], limit=1000):
    cls=tag.get('class',[])
    if cls:
        cs=' '.join(cls)
        if any(k in cs.lower() for k in ['product','rating','review','price','name','card','title','sku','row','col']):
            print(cs)
            break
print('--- anchors with /p/ or /mobile ---')
for a in soup.find_all('a', href=True, limit=50):
    href=a.get('href','')
    if '/p/' in href or '/mobile' in href.lower() or '/search' in href.lower():
        print(href)
        break
print('--- text snippets with rupee and mobile ---')
for t in soup.find_all(string=lambda s: s and ('₹' in s or 'mobile' in s.lower() or 'rating' in s.lower())):
    text=str(t).strip()
    if text:
        print(text[:200])
        break
print('--- classes with digits 4+ ---')
seen=[]
for tag in soup.find_all(['div','a','span','li'], limit=300):
    cls=tag.get('class',[])
    if cls:
        cs=' '.join(cls)
        if re.search(r'^[A-Za-z0-9_-]+$', cs) and len(cs.split())<=2:
            pass
        if any(ch.isdigit() for ch in cs):
            print(cs)
            break
