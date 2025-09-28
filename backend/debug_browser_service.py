"""Debug the browser service specifically."""
import asyncio
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from app.services.browser_service import browser_service
from app.config import settings

async def debug_browser_service():
    print("=== BROWSER SERVICE DEBUG ===")
    print(f"Config - Headless: {settings.HEADLESS}")
    print(f"Config - Timeout: {settings.BROWSER_TIMEOUT}")
    print()
    
    try:
        print("Step 1: Testing browser service initialization...")
        
        # Try to start browser with detailed error catching
        try:
            await browser_service.start_browser()
            print("✓ Browser service started successfully")
        except Exception as e:
            print(f"✗ Browser service start failed: {e}")
            print(f"Error type: {type(e).__name__}")
            
            # Print more details
            import traceback
            traceback.print_exc()
            return False
        
        print("\nStep 2: Testing execute_action method...")
        
        # Test the execute_action method directly
        result = await browser_service.execute_action("search", {
            "query": "test search",
            "max_results": 2
        })
        
        print(f"Execute action result:")
        print(f"  Status: {result.get('status')}")
        print(f"  Message: {result.get('message')}")
        print(f"  Error details: {result.get('error_details', 'None')}")
        
        if result.get('status') == 'success':
            print(f"  Results count: {len(result.get('results', []))}")
            return True
        else:
            return False
        
    except Exception as e:
        print(f"✗ Overall test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        try:
            await browser_service.close_browser()
            print("\n✓ Cleanup completed")
        except Exception as e:
            print(f"✗ Cleanup failed: {e}")

if __name__ == "__main__":
    if sys.platform.startswith('win'):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    asyncio.run(debug_browser_service())
