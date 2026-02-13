import cloudscraper
from bs4 import BeautifulSoup

url = "https://www.justice.gov/epstein"

try:
    scraper = cloudscraper.create_scraper()
    response = scraper.get(url)
    print(f"Status Code: {response.status_code}")
    
    soup = BeautifulSoup(response.text, 'html.parser')
    print(f"Title: {soup.title.string.strip() if soup.title else 'No Title'}")
    
    print(f"Text length: {len(response.text)}")
    print(f"First 500 chars: {response.text[:500]}")
    
    inputs = soup.find_all('input')
    print(f"Found {len(inputs)} inputs.")
    for inp in inputs:
        print(f"Input: name={inp.get('name')}, id={inp.get('id')}, type={inp.get('type')}")

except Exception as e:
    print(f"Error: {e}")
