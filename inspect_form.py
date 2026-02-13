import requests
from bs4 import BeautifulSoup

url = "https://www.justice.gov/epstein"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

try:
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, 'html.parser')
    
    forms = soup.find_all('form')
    print(f"Found {len(forms)} forms.")
    
    for i, form in enumerate(forms):
        print(f"--- Form {i+1} ---")
        print(f"Action: {form.get('action')}")
        print(f"Method: {form.get('method')}")
        inputs = form.find_all('input')
        for inp in inputs:
            print(f"Input: name={inp.get('name')}, type={inp.get('type')}, value={inp.get('value')}")

except Exception as e:
    print(f"Error: {e}")
