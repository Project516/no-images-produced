import asyncio
import os
import argparse
import sys
from playwright.async_api import async_playwright
import aiohttp
from urllib.parse import urlparse, unquote
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(message)s',
    handlers=[
        logging.FileHandler("scrape_log.txt", mode='w'),
        logging.StreamHandler(sys.stdout)
    ]
)

print = logging.info # Override print to log to file and stdout

print("Script starting...")



# Configuration
EXTENSIONS = {
    'video': ['.mp4', '.mov', '.m4v', '.avi', '.wmv', '.flv', '.mkv', '.webm', '.mpg', '.mpeg', '.3gp'],
    'archive': ['.zip', '.rar', '.7z', '.tar', '.gz'],
    'image': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp'],
    'audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma'],
    # 'document': ['.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx'] # Typically we want these too, but let's focus on "hidden" media first as per intent
}

ALL_EXTENSIONS = [ext for sublist in EXTENSIONS.values() for ext in sublist]

async def check_url(session, url):
    """Checks if a URL exists (status 200) and returns its info."""
    try:
        async with session.head(url, allow_redirects=True, timeout=10) as response:
            if response.status == 200:
                length = response.headers.get('Content-Length')
                content_type = response.headers.get('Content-Type')
                return {
                    'url': url,
                    'status': response.status,
                    'length': int(length) if length else 0,
                    'type': content_type
                }
            return None
    except Exception:
        return None

async def download_file(session, url, dest_folder):
    """Downloads a file to the destination folder."""
    try:
        filename = os.path.basename(urlparse(url).path)
        if not filename:
             filename = "downloaded_file" # Fallback
        
        filepath = os.path.join(dest_folder, unquote(filename))
        
        if os.path.exists(filepath):
            print(f"  [Exists] {filename}")
            return True

        print(f"  [Downloading] {filename}...")
        async with session.get(url) as response:
            if response.status == 200:
                content_type = response.headers.get('Content-Type', '').lower()
                if 'html' in content_type:
                    print(f"  [Skip] {filename} is HTML (likely error page)")
                    return False

                with open(filepath, 'wb') as f:
                    while True:
                        chunk = await response.content.read(1024*1024) # 1MB chunks
                        if not chunk:
                            break
                        f.write(chunk)
                print(f"  [Done] {filename}")
                return True
            else:
                print(f"  [Failed] {filename} (Status {response.status})")
                return False
    except Exception as e:
        print(f"  [Error] {filename}: {e}")
        return False

async def main():
    parser = argparse.ArgumentParser(description='Scrape Epstein Documents')
    parser.add_argument('--output', default='found_urls.txt', help='Output file for URLs')
    parser.add_argument('--dir', default='downloads', help='Download directory')
    args = parser.parse_args()
    
    query = "no images produced"
    
    # Ensure download directory exists
    os.makedirs(args.dir, exist_ok=True)
    
    found_urls = set()
    
    # Setup Playwright
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        print("Navigating to https://www.justice.gov/epstein...")
        await page.goto("https://www.justice.gov/epstein", timeout=60000)

        # Search
        print(f"Searching for '{query}'...")
        try:
             # Target the strict Epstein Library search
             search_input = await page.query_selector('#searchInput')
             search_button = await page.query_selector('#searchButton')
             
             # Listen for console messages
             page.on("console", lambda msg: print(f"Browser Console: {msg.text}"))
             
             # Listen for network errors and 403s
             page.on("response", lambda response: print(f"Response: {response.status} {response.url}") if response.status == 403 else None)
             page.on("requestfailed", lambda request: print(f"Request Failed: {request.url} {request.failure}"))

             if search_input and search_button:
                 print("Waiting for search script to initialize...")
                 await asyncio.sleep(3)
                 
                 print("Filling search input...")
                 await search_input.click()
                 await search_input.fill(query)

                 await asyncio.sleep(0.5)
                 await search_input.press("Enter")
                 print("Pressed Enter. Waiting...")
                 await asyncio.sleep(1)
                 
                 # Also click button just in case
                 await search_button.click()
                 print("Clicked search button.")
                 
                 print("Waiting 10s for potential results...")
                 await asyncio.sleep(10)

                 # Debug: Screenshot and Results Text
                 await page.screenshot(path="search_attempt.png")
                 results = await page.query_selector('#results')
                 results_text = await results.inner_text() if results else "No results container found"
                 print(f"Results Content Text: {results_text[:200]}...")

                 # Debug: Check where we are
                 await page.screenshot(path="debug_results.png")
                 print("Results screenshot saved.")
                 content = await page.content()
                 with open("debug_results.html", "w", encoding="utf-8") as f:
                    f.write(content)
                 print("Results HTML saved.")

             else:
                 print("Could not find #searchInput or #searchButton.")

        except Exception as e:
             print(f"Search interaction failed: {e}")

        # Pagination Loop
        while True:
            print("Extracting PDF links from #results...")
            # Get all links specifically from the results container
            # We look for ANY link that ends in .pdf locally
            links = await page.evaluate("""() => {
                const container = document.getElementById('results');
                if (!container) return [];
                return Array.from(container.querySelectorAll('a[href]'))
                    .map(a => a.href)
                    .filter(href => href.toLowerCase().includes('.pdf'));
            }""")
            
            print(f"Found {len(links)} PDF links on this page.")
            
            # Process Links
            async with aiohttp.ClientSession() as session:
                for link in links:
                    if link in found_urls:
                        continue
                    
                    found_urls.add(link)
                    # Save to file list immediately
                    with open(args.output, 'a') as f:
                        f.write(link + '\n')

                    # Download
                    await download_file(session, link, args.dir)
            
            # Check for Next button
            # The HTML shows: <div class="pagination" id="pagination"> ... </div>
            # Usually strict parsing is better. Let's look for a "Next" link.
            # inspect debug_results.html, pagination usually has a 'Next' or '>' text.
            # but since I can't interactively check easily, I'll try to find a link with aria-label="Next page" or rel="next"
            
            next_button = await page.query_selector('a[rel="next"]')
            if not next_button:
                 # Fallback: check text content "Next"
                 next_button = await page.query_selector('text="Next"')
            
            if next_button:
                print("Clicking Next page...")
                await next_button.click()
                
                # Wait for loading check
                try:
                    await page.wait_for_selector('#loadingMessage', state='visible', timeout=2000)
                    await page.wait_for_selector('#loadingMessage', state='hidden', timeout=30000)
                except:
                    await asyncio.sleep(5)
            else:
                print("No more pages.")
                break
        
        await browser.close()
        print("Done.")

if __name__ == "__main__":
    asyncio.run(main())
