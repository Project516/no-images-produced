import asyncio
import os
import argparse
import sys
from playwright.async_api import async_playwright
import aiohttp
from urllib.parse import urlparse, unquote
import logging

# Configure logging - suppress most noise, only show valid discoveries
logging.basicConfig(
    level=logging.INFO,
    format='%(message)s',
    handlers=[
        logging.FileHandler("scrape_log.txt", mode='w'),
        logging.StreamHandler(sys.stdout)
    ]
)

def log_valid(msg):
    logging.info(f"[VALID] {msg}")

def log_debug(msg):
    # Minimal debug logging to file only if needed, or just suppress
    pass

print = logging.info # Override print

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

async def download_file(context, url, dest_folder):
    """Downloads a file using the browser context to preserve session/cookies"""
    try:
        response = await context.request.get(url, fail_on_status_code=False)
        
        if response.status != 200:
            if '.pdf' in url.lower() or '.mp4' in url.lower():
                print(f"  [-] Failed Status {response.status}: {url}")
            return False
            
        content_type = response.headers.get('content-type', '').lower()
        if 'html' in content_type:
            # Likely a redirect or block page
            return False

        filename_orig = os.path.basename(urlparse(url).path)
        if not filename_orig: filename_orig = "file"
        
        name, ext = os.path.splitext(unquote(filename_orig))
        if 'video/mp4' in content_type: ext = '.mp4'
        elif 'application/pdf' in content_type: ext = '.pdf'
            
        filepath = os.path.join(dest_folder, f"{name}{ext}")
        
        if os.path.exists(filepath):
            return True

        log_valid(f"Downloading: {os.path.basename(filepath)}")
        content = await response.body()
        with open(filepath, 'wb') as f:
            f.write(content)
        return True
    except Exception as e:
        print(f"  [!] Error: {e}")
        return False


async def main():
    parser = argparse.ArgumentParser(description='Scrape Epstein Documents')
    parser.add_argument('--output', default='found_urls.txt', help='Output file for URLs')
    parser.add_argument('--dir', default='downloads', help='Download directory')
    parser.add_argument('--headful', action='store_true', help='Run browser in headful mode for manual CAPTCHA solving')
    args = parser.parse_args()
    
    query = "no images produced"
    
    # Ensure download directory exists
    os.makedirs(args.dir, exist_ok=True)
    
    found_urls = set()
    
    # Setup Playwright
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=not args.headful)
        user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        # Use stealthier context
        context = await browser.new_context(
            user_agent=user_agent
        )
        page = await context.new_page()

        print("Navigating to https://www.justice.gov/epstein...")
        await page.goto("https://www.justice.gov/epstein", timeout=60000)
        
        # Check for CAPTCHA/I am not a robot
        if await page.query_selector('text="I am not a robot"') or await page.query_selector('.usa-button'):
            print("\n[ATTENTION] CAPTCHA or 'I am not a robot' detected.")
            if not args.headful:
                print(">>> Please run the script with --headful to solve the CAPTCHA.")
                await browser.close()
                return
            else:
                input(">>> Please solve the CAPTCHA in the browser window and then press Enter here to continue...")

        # Search Interaction
        print(f"Attempting to search for: '{query}'")
        search_inputs = [
            '#edit-search-api-fulltext',
            'input[aria-label*="Search"]',
            '#searchInput',
            'input[placeholder*="Search"]'
        ]
        
        search_input = None
        for sel in search_inputs:
            search_input = await page.query_selector(sel)
            if search_input and await search_input.is_visible():
                print(f"  Found search box: {sel}")
                break
        
        if search_input:
            await search_input.fill(query)
            await search_input.press("Enter")
            print("  Query submitted. Waiting for results...")
            await asyncio.sleep(5)
        else:
            print("  Could not find search box automatically.")
            if args.headful:
                input(">>> Please perform the search manually in the browser and then press Enter here to begin scraping results...")
            else:
                print(">>> Automation failed. Run with --headful to handle the search manually.")
                await browser.close()
                return

        # Pagination Loop
        while True:
            try:
                # Wait for any evidence of results
                await page.wait_for_load_state('networkidle', timeout=10000)
                await asyncio.sleep(2)
                
                # Greedy Link Extraction
                links = await page.evaluate("""() => {
                    return Array.from(document.querySelectorAll('a'))
                        .map(a => a.href)
                        .filter(href => href && (
                            href.toLowerCase().includes('.pdf') || 
                            href.toLowerCase().includes('.mp4') ||
                            href.includes('/epstein/files/')
                        ));
                }""")
                
                # Use Python set for deduplication, not JS syntax
                unique_links = list(set(links))
                print(f"Current Page: {page.url}")
                print(f"Found {len(unique_links)} potential document links.")
                
                for link in unique_links:
                    if link in found_urls: continue
                    if await download_file(context, link, args.dir):
                        found_urls.add(link)
                        with open(args.output, 'a') as f:
                            f.write(link + '\n')
                
                # Improved Next Page Detection with Query Persistence
                next_info = await page.evaluate("""() => {
                    const selectors = ['.pager__item--next a', 'a[rel="next"]', '#next-link a', '.usa-pagination__next-page'];
                    for (let sel of selectors) {
                        const el = document.querySelector(sel);
                        if (el && el.href) return { href: el.href, text: el.innerText };
                    }
                    return null;
                }""")

                if next_info:
                    next_url = next_info['href']
                    # Ensure query parameter persists if it's missing from the link
                    if 'search_api_fulltext' not in next_url:
                        param = f"search_api_fulltext={query.replace(' ', '+')}"
                        next_url += ('&' if '?' in next_url else '?') + param
                    
                    print(f"Moving to next page: {next_url}")
                    await page.goto(next_url, timeout=60000)
                else:
                    print("No more pages found.")
                    break

            except Exception as e:
                print(f"Iteration failed: {e}")
                break

        await browser.close()
        print(f"Done. Found {len(found_urls)} unique valid files.")

if __name__ == "__main__":
    asyncio.run(main())
