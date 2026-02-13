import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto("https://www.justice.gov/epstein", timeout=60000)
        
        # Screenshot
        await page.screenshot(path="debug_screenshot.png")
        print("Screenshot saved.")
        
        # HTML Dump
        content = await page.content()
        with open("debug_page.html", "w", encoding="utf-8") as f:
            f.write(content)
        print("HTML saved.")
        
        # Print inputs
        inputs = await page.evaluate("""() => {
            return Array.from(document.querySelectorAll('input')).map(i => ({
                id: i.id,
                name: i.name,
                type: i.type,
                placeholder: i.placeholder,
                class: i.className
            }));
        }""")
        for i in inputs:
            print(f"Input: {i}")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
