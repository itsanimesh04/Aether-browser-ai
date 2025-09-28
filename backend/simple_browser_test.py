"""Test with a simplified browser service."""
import asyncio
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from playwright.async_api import async_playwright
from app.config import settings

async def simple_browser_test():
    print("=== SIMPLE BROWSER TEST ===")
    
    try:
        # Test with the same settings your browser service uses
        print(f"Using headless: {settings.HEADLESS}")
        
        playwright = await async_playwright().start()
        
        # Try the same browser launch as browser service
        browser = await playwright.chromium.launch(
            headless=settings.HEADLESS,
            args=[
                "--start-maximized",
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox"
            ]
        )
        
        print("✓ Browser launched with your settings")
        
        context = await browser.new_context()
        page = await context.new_page()
        
        print("✓ Page created")
        
        # Try to navigate to Google like your service does
        await page.goto("https://www.google.com", timeout=30000)
        title = await page.title()
        
        print(f"✓ Successfully navigated to Google: {title}")
        
        # Clean up
        await browser.close()
        await playwright.stop()
        
        print("✓ Simple test successful - problem is in browser service logic")
        return True
        
    except Exception as e:
        print(f"✗ Simple test failed: {e}")
        print(f"Error type: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    if sys.platform.startswith('win'):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    asyncio.run(simple_browser_test())