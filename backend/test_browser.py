"""Simple test to check if Playwright works"""
import asyncio
from playwright.async_api import async_playwright

async def test_browser():
    print("🔄 Testing if Playwright browser works...")
    
    try:
        # Start playwright
        playwright = await async_playwright().start()
        
        # Debug print before launching
        print("Debug: About to launch Chromium...")  # <-- Add here
        
        # Launch browser
        browser = await playwright.chromium.launch(headless=True)
        
        # Debug after launching browser
        print("Debug: Chromium launched successfully!")
        
        # Create page
        page = await browser.new_page()
        
        # Go to a simple website
        await page.goto("https://httpbin.org/json")
        
        # Get page title
        title = await page.title()
        print(f"✓ Successfully opened page: {title}")
        
        # Get page content
        content = await page.text_content("body")
        print(f"✓ Got content: {content[:100]}...")
        
        # Clean up
        await browser.close()
        await playwright.stop()
        
        print("🎉 Playwright test successful!")
        return True
        
    except Exception as e:
        print(f"❌ Playwright test failed: {e}")
        return False

if __name__ == "__main__":
    asyncio.run(test_browser())
