# """Debug test script to identify the exact browser issue."""
# import asyncio
# import sys
# import logging
# from pathlib import Path

# # Add the app directory to Python path
# sys.path.append(str(Path(__file__).parent))

# from app.services.browser_service import browser_service
# from app.config import settings

# # Enhanced logging
# logging.basicConfig(
#     level=logging.DEBUG, 
#     format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
# )

# async def debug_browser():
#     """Debug browser startup and search."""
#     print("=" * 60)
#     print("BROWSER DEBUG TEST")
#     print("=" * 60)
    
#     try:
#         print(f"Headless mode: {settings.HEADLESS}")
#         print(f"Browser timeout: {settings.BROWSER_TIMEOUT}")
#         print()
        
#         print("Step 1: Starting browser...")
#         await browser_service.start_browser()
#         print("✓ Browser started successfully")
        
#         print("\nStep 2: Testing search...")
#         results = await browser_service.google_search("test search", 3)
#         print(f"✓ Search completed: {len(results)} results")
        
#         for i, result in enumerate(results):
#             print(f"  {i+1}. {result.get('title', 'No title')[:50]}...")
        
#         return True
        
#     except Exception as e:
#         print(f"✗ Error: {e}")
#         print(f"Error type: {type(e).__name__}")
        
#         import traceback
#         print("\nFull traceback:")
#         traceback.print_exc()
        
#         return False
        
#     finally:
#         print("\nStep 3: Cleaning up...")
#         try:
#             await browser_service.close_browser()
#             print("✓ Browser closed")
#         except Exception as e:
#             print(f"✗ Cleanup error: {e}")

# async def debug_execute_action():
#     """Debug the execute_action method specifically."""
#     print("\n" + "=" * 60)
#     print("EXECUTE ACTION DEBUG TEST")
#     print("=" * 60)
    
#     try:
#         result = await browser_service.execute_action("search", {
#             "query": "Python programming", 
#             "max_results": 3
#         })
        
#         print("Result:")
#         print(f"  Status: {result.get('status')}")
#         print(f"  Message: {result.get('message')}")
#         print(f"  Action: {result.get('action')}")
        
#         if result.get('status') == 'error':
#             print(f"  Error details: {result.get('error_details')}")
#             print(f"  Error type: {result.get('error_type')}")
        
#         if result.get('results'):
#             print(f"  Results count: {len(result['results'])}")
        
#         return result
        
#     except Exception as e:
#         print(f"Execute action failed: {e}")
#         import traceback
#         traceback.print_exc()
#         return {"status": "exception", "error": str(e)}

# def main():
#     """Run debug tests."""
#     if sys.platform.startswith('win'):
#         asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
#     async def run_tests():
#         print("Starting browser debug tests...\n")
        
#         # Test 1: Direct browser methods
#         browser_ok = await debug_browser()
        
#         # Test 2: Execute action method
#         if browser_ok:
#             action_result = await debug_execute_action()
        
#         print("\n" + "=" * 60)
#         print("DEBUG SUMMARY")
#         print("=" * 60)
#         print(f"Browser startup: {'✓ OK' if browser_ok else '✗ FAILED'}")
        
#         if browser_ok:
#             if action_result.get('status') == 'success':
#                 print("Execute action: ✓ OK")
#             else:
#                 print("Execute action: ✗ FAILED")
#                 print(f"  Reason: {action_result.get('message', 'Unknown')}")
    
#     try:
#         asyncio.run(run_tests())
#     except KeyboardInterrupt:
#         print("\nTest interrupted by user")
#     except Exception as e:
#         print(f"Test suite failed: {e}")

# if __name__ == "__main__":
#     main()

"""Debug test script to identify browser issues."""
import asyncio
import sys
import logging
from pathlib import Path

# Add the app directory to Python path
sys.path.append(str(Path(__file__).parent))

from app.services.browser_service import browser_service
from app.config import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

async def debug_browser():
    """Debug browser startup step by step."""
    print("="*60)
    print("BROWSER DEBUG TEST")
    print("="*60)
    print(f"Headless mode: {settings.HEADLESS}")
    print(f"Browser timeout: {settings.BROWSER_TIMEOUT}")
    print()
    
    try:
        print("Step 1: Starting browser...")
        await browser_service.start_browser()
        print("✓ Browser started successfully")
        
        print("\nStep 2: Testing simple search...")
        results = await browser_service.google_search("test", 2)
        print(f"✓ Search completed: {len(results)} results found")
        
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        print(f"Error type: {type(e).__name__}")
        
        import traceback
        print("\nFull traceback:")
        traceback.print_exc()
        return False
        
    finally:
        try:
            await browser_service.close_browser()
            print("\n✓ Browser cleanup completed")
        except Exception as e:
            print(f"✗ Cleanup error: {e}")

def main():
    if sys.platform.startswith('win'):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    try:
        asyncio.run(debug_browser())
    except KeyboardInterrupt:
        print("\nTest interrupted")
    except Exception as e:
        print(f"Test failed: {e}")

if __name__ == "__main__":
    main()