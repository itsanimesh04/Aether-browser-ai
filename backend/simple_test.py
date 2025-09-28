"""Enhanced debug version to catch the actual error"""
import asyncio
import sys
import logging
from app.services.browser_service import browser_service
from app.config import settings

logging.basicConfig(level=logging.DEBUG, format="%(asctime)s [%(levelname)s] %(message)s")

async def debug_test():
    print("=== ENHANCED BROWSER DEBUG ===")
    print(f"Headless mode: {settings.HEADLESS}")
    print(f"Timeout: {settings.BROWSER_TIMEOUT}")
    print()
    
    try:
        print("Step 1: Testing browser startup...")
        
        # Test each step individually
        print("  - Starting Playwright...")
        await browser_service.start_browser()
        print("  - Browser started successfully")
        
        print("Step 2: Testing Google navigation...")
        
        # Navigate to Google manually to see what fails
        if browser_service.page:
            await browser_service.page.goto("https://www.google.com", timeout=30000)
            title = await browser_service.page.title()
            print(f"  - Successfully loaded Google: {title}")
        else:
            print("  - ERROR: No page object available")
            return False
        
        print("Step 3: Testing search function...")
        
        # Call google_search directly
        try:
            results = await browser_service.google_search("test", 1)
            print(f"  - Search successful: {len(results)} results")
            if results:
                print(f"  - First result: {results[0].get('title', 'No title')}")
            return True
        except Exception as search_error:
            print(f"  - Search failed: {search_error}")
            print(f"  - Search error type: {type(search_error).__name__}")
            import traceback
            traceback.print_exc()
            return False
        
    except Exception as e:
        print(f"MAIN ERROR: {e}")
        print(f"ERROR TYPE: {type(e).__name__}")
        
        import traceback
        print("\nFULL TRACEBACK:")
        traceback.print_exc()
        return False
        
    finally:
        try:
            await browser_service.close_browser()
            print("Cleanup completed")
        except Exception as cleanup_error:
            print(f"Cleanup error: {cleanup_error}")

def main():
    if sys.platform.startswith('win'):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    try:
        result = asyncio.run(debug_test())
        if result:
            print("\nSUCCESS: Browser service is working!")
        else:
            print("\nFAILED: Browser service has issues")
    except Exception as e:
        print(f"\nCRASH: Test failed completely: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()