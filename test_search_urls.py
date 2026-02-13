import cloudscraper

scraper = cloudscraper.create_scraper()

urls = [
    "https://www.justice.gov/search/node?keys=No+Images+Produced",
    "https://www.justice.gov/search/site?keys=No+Images+Produced",
    "https://www.justice.gov/epstein?search_api_fulltext=No+Images+Produced",
    "https://www.justice.gov/epstein/search?query=No+Images+Produced",
    "https://www.justice.gov/c/search?q=No+Images+Produced"
]

print("Testing URLs...")
for url in urls:
    try:
        response = scraper.get(url)
        print(f"URL: {url}")
        print(f"Status: {response.status_code}, Length: {len(response.text)}")
        if "No Images Produced" in response.text and len(response.text) > 5000:
             print("  -> Term found in response body!")
    except Exception as e:
        print(f"Error accessing {url}: {e}")
