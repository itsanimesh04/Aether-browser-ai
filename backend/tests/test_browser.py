"""Debug script to identify the exact browser service issue."""

import asyncio
import sys
import logging
import traceback
from app.services.browser_service import browser_service

# Set up detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)

async def debug_browser_step_by_step():
    """Debug browser service step by step."""
    
    logger.info("=== BROWSER SERVICE DEBUG SESSION ===")
    
    try:
        # Step 1: Test browser initialization
        logger.info("STEP 1: Testing browser initialization...")
        await browser_service.start_browser()
        logger.info("✅ Browser initialization successful")
        
        # Step 2: Test simple page navigation
        logger.info("STEP 2: Testing page navigation...")
        if browser_service.page:
            await browser_service.page.goto("https://www.google.com", timeout=30000)
            title = await browser_service.page.title()
            logger.info(f"✅ Navigation successful. Page title: {title}")
        else:
            logger.error("❌ No page object available")
            return False
        
        # Step 3: Test search input finding
        logger.info("STEP 3: Testing search input detection...")
        search_selectors = [
            'input[name="q"]',
            'textarea[name="q"]',
            'input[aria-label*="Search"]'
        ]
        
        search_input = None
        for selector in search_selectors:
            try:
                search_input = await browser_service.page.wait_for_selector(selector, timeout=5000)
                if search_input:
                    logger.info(f"✅ Found search input with selector: {selector}")
                    break
            except Exception as e:
                logger.warning(f"⚠️ Selector {selector} failed: {e}")
        
        if not search_input:
            logger.error("❌ Could not find search input")
            # Take screenshot for debugging
            await browser_service.page.screenshot(path="debug_no_search_input.png")
            logger.info("📸 Screenshot saved as debug_no_search_input.png")
            return False
        
        # Step 4: Test search execution
        logger.info("STEP 4: Testing search execution...")
        test_query = "test search"
        
        await search_input.fill(test_query)
        await search_input.press("Enter")
        logger.info("✅ Search query submitted")
        
        # Step 5: Wait for results
        logger.info("STEP 5: Waiting for search results...")
        try:
            await browser_service.page.wait_for_selector('div[id="search"], div[id="rso"], .g', timeout=20000)
            logger.info("✅ Search results loaded successfully")
            
            # Take screenshot of results
            await browser_service.page.screenshot(path="debug_search_results.png")
            logger.info("📸 Results screenshot saved as debug_search_results.png")
            
        except Exception as e:
            logger.error(f"❌ Search results failed to load: {e}")
            await browser_service.page.screenshot(path="debug_search_failed.png")
            logger.info("📸 Failure screenshot saved as debug_search_failed.png")
            return False
        
        logger.info("🎉 All browser steps completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Browser debug failed: {e}")
        logger.error("Full traceback:")
        traceback.print_exc()
        
        # Take error screenshot if page exists
        try:
            if browser_service.page:
                await browser_service.page.screenshot(path="debug_error.png")
                logger.info("📸 Error screenshot saved as debug_error.png")
        except:
            pass
        
        return False
    
    finally:
        try:
            await browser_service.close_browser()
            logger.info("🧹 Browser cleanup completed")
        except Exception as cleanup_error:
            logger.warning(f"⚠️ Cleanup warning: {cleanup_error}")

async def test_execute_action_directly():
    """Test the execute_action method directly."""
    
    logger.info("\n=== DIRECT EXECUTE_ACTION TEST ===")
    
    try:
        result = await browser_service.execute_action("search", {
            "query": "gaming laptops under 50000",
            "max_results": 3
        })
        
        logger.info("EXECUTE_ACTION RESULT:")
        logger.info(f"Status: {result.get('status')}")
        logger.info(f"Message: {result.get('message')}")
        
        if result.get('status') == 'error':
            logger.error(f"Error details: {result}")
            
            # Check if it's an empty message error
            if not result.get('message'):
                logger.error("❌ FOUND THE ISSUE: Empty error message!")
                logger.error("This suggests an exception is being caught but not properly reported")
        
        elif result.get('status') == 'success':
            logger.info("✅ Execute action successful!")
            results = result.get('results', [])
            logger.info(f"Found {len(results)} search results")
            
        return result
        
    except Exception as e:
        logger.error(f"❌ Direct execute_action test failed: {e}")
        traceback.print_exc()
        return {"status": "test_error", "error": str(e)}

async def test_google_search_directly():
    """Test the google_search method directly."""
    
    logger.info("\n=== DIRECT GOOGLE_SEARCH TEST ===")
    
    try:
        results = await browser_service.google_search("gaming laptops", 3)
        logger.info(f"✅ Direct google_search returned {len(results)} results")
        
        for i, result in enumerate(results):
            logger.info(f"Result {i+1}: {result.get('title', 'No title')[:50]}...")
        
        return results
        
    except Exception as e:
        logger.error(f"❌ Direct google_search failed: {e}")
        traceback.print_exc()
        return []

def main():
    """Main debug function."""
    print("\n🔍 BROWSER SERVICE DEBUG TOOL")
    print("="*50)
    print("1. Step-by-step browser debug")
    print("2. Test execute_action directly") 
    print("3. Test google_search directly")
    print("4. Run all tests")
    
    try:
        choice = input("\nEnter choice (1-4): ").strip()
        
        if sys.platform.startswith('win'):
            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        
        if choice == "1":
            print("Running step-by-step debug...")
            asyncio.run(debug_browser_step_by_step())
        elif choice == "2":
            print("Testing execute_action directly...")
            asyncio.run(test_execute_action_directly())
        elif choice == "3":
            print("Testing google_search directly...")
            asyncio.run(test_google_search_directly())
        elif choice == "4":
            print("Running all debug tests...")
            async def run_all():
                success = await debug_browser_step_by_step()
                if success:
                    await test_execute_action_directly()
                    await test_google_search_directly()
                else:
                    logger.error("Browser debug failed, skipping other tests")
            asyncio.run(run_all())
        else:
            print("Invalid choice")
            
    except KeyboardInterrupt:
        print("\nDebug interrupted by user")
    except Exception as e:
        print(f"Debug failed: {e}")
        traceback.print_exc()
    finally:
        print("Debug session completed!")

if __name__ == "__main__":
    main()