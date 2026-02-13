import requests
import time

url = "https://www.justice.gov/epstein"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

try:
    print(f"Testing access to {url}...")
    response = requests.get(url, headers=headers, timeout=10)
    print(f"Status Code: {response.status_code}")
    print(f"Title in response: {'<title>' in response.text}")
    if "<title>" in response.text:
         print(response.text.split('<title>')[1].split('</title>')[0])
except Exception as e:
    print(f"Error: {e}")
