# # import asyncio
# # from app.services.task_service import task_service
# # from app.services.browser_service import browser_service

# # async def run_task():
# #     # Create a task
# #     task_id = task_service.create_task("Search for AI tutorials")
    
# #     # Simulate real processing
# #     results = await browser_service.execute_action("search", {"query": "AI tutorials"})
    
# #     # Update task result
# #     task_service.update_task_result(task_id, {
# #         "problem_summary": "Searched AI tutorials",
# #         "step_by_step_backend_plan": ["Step 1", "Step 2"],
# #         "commands_to_run": ["Search in Google"],
# #         "notes": str(results)
# #     })
    
# #     print(f"🎯 Task {task_id} completed: {results}")

# # if __name__ == "__main__":
# #     asyncio.run(run_task())

# """Improved test script with proper async cleanup."""

# import asyncio
# import sys
# import logging
# from app.services.task_service import task_service
# from app.services.browser_service import browser_service

# # Set up logging
# logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
# logger = logging.getLogger(__name__)

# async def test_browser_service_directly():
#     """Test browser service with proper cleanup."""
#     try:
#         logger.info("🚀 Testing browser service directly...")
        
#         # Use context manager for automatic cleanup
#         async with browser_service:
#             results = await browser_service.execute_action("search", {
#                 "query": "AI tutorials", 
#                 "max_results": 3
#             })
            
#             logger.info(f"✅ Search completed: {results['status']}")
            
#             if results['status'] == 'success':
#                 logger.info(f"📊 Found {len(results.get('results', []))} results")
#                 for i, result in enumerate(results.get('results', [])[:2]):
#                     logger.info(f"  {i+1}. {result.get('title', 'No title')[:50]}...")
#             else:
#                 logger.error(f"❌ Search failed: {results.get('message', 'Unknown error')}")
            
#             return results
            
#     except Exception as e:
#         logger.error(f"❌ Direct browser test failed: {e}")
#         return {"status": "error", "message": str(e)}

# async def test_with_task_service():
#     """Test with task service integration."""
#     try:
#         logger.info("🚀 Testing with task service...")
        
#         # Create task
#         task_id = task_service.create_task("Search for AI tutorials")
#         logger.info(f"📝 Created task: {task_id}")
        
#         # Execute search using context manager
#         async with browser_service:
#             results = await browser_service.execute_action("search", {
#                 "query": "AI tutorials",
#                 "max_results": 3
#             })
        
#         # Update task results
#         task_service.update_task_result(task_id, {
#             "problem_summary": "Searched for AI tutorials",
#             "step_by_step_backend_plan": [
#                 "Initialize browser service",
#                 "Execute multi-engine search",
#                 "Parse and format results"
#             ],
#             "commands_to_run": ["Multi-engine search (DuckDuckGo -> Bing -> Google)"],
#             "notes": f"Search status: {results.get('status', 'unknown')}, Results: {len(results.get('results', []))}"
#         })
        
#         logger.info(f"🎯 Task {task_id} completed with status: {results.get('status')}")
#         return task_id, results
        
#     except Exception as e:
#         logger.error(f"❌ Task service test failed: {e}")
#         return None, {"status": "error", "message": str(e)}

# async def run_all_tests():
#     """Run all tests with proper error handling."""
#     logger.info("🧪 Starting comprehensive browser service tests...")
    
#     # Test 1: Direct browser service
#     logger.info("\n" + "="*50)
#     logger.info("TEST 1: Direct Browser Service")
#     logger.info("="*50)
#     direct_results = await test_browser_service_directly()
    
#     # Test 2: With task service
#     logger.info("\n" + "="*50)
#     logger.info("TEST 2: Browser Service + Task Service")
#     logger.info("="*50)
#     task_id, task_results = await test_with_task_service()
    
#     # Summary
#     logger.info("\n" + "="*50)
#     logger.info("TEST SUMMARY")
#     logger.info("="*50)
#     logger.info(f"Direct test status: {direct_results.get('status')}")
#     logger.info(f"Task service test status: {task_results.get('status')}")
    
#     if direct_results.get('status') == 'success':
#         logger.info("✅ Browser service is working correctly")
#     else:
#         logger.error("❌ Browser service has issues")
        
#     if task_id and task_results.get('status') == 'success':
#         logger.info("✅ Task service integration is working")
#     else:
#         logger.error("❌ Task service integration has issues")

# def main():
#     """Main function with proper event loop handling."""
#     try:
#         # For Windows compatibility
#         if sys.platform.startswith('win'):
#             asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        
#         # Run tests
#         asyncio.run(run_all_tests())
        
#     except KeyboardInterrupt:
#         logger.info("🛑 Tests interrupted by user")
#     except Exception as e:
#         logger.error(f"❌ Tests failed with error: {e}")
#     finally:
#         logger.info("🏁 Test execution completed")

# if __name__ == "__main__":
#     main()

"""Simple test script that works with your existing browser service."""

import asyncio
import sys
import logging
from app.services.task_service import task_service
from app.services.browser_service import browser_service

# Set up logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

async def simple_test():
    """Simple test without context managers."""
    logger.info("🎬 Starting visible browser test...")
    logger.info("👀 You should see Chrome/Brave browser open!")
    
    try:
        # Test search functionality
        results = await browser_service.execute_action("search", {
            "query": "Python programming tutorials",
            "max_results": 3
        })
        
        logger.info("📊 SEARCH RESULTS:")
        logger.info("="*50)
        
        if results.get('status') == 'success':
            logger.info(f"✅ SUCCESS! Found {len(results.get('results', []))} results")
            
            for i, result in enumerate(results.get('results', [])[:3]):
                logger.info(f"\n🔗 Result {i+1}:")
                logger.info(f"   📝 Title: {result.get('title', 'No title')[:60]}...")
                logger.info(f"   🌐 URL: {result.get('url', 'No URL')[:60]}...")
                logger.info(f"   📄 Snippet: {result.get('snippet', 'No snippet')[:80]}...")
        else:
            logger.error(f"❌ SEARCH FAILED: {results.get('message', 'Unknown error')}")
            
        return results
        
    except Exception as e:
        logger.error(f"❌ Test failed: {e}")
        return {"status": "error", "message": str(e)}
    finally:
        # Always close browser
        try:
            await browser_service.close_browser()
            logger.info("🧹 Browser closed successfully")
        except Exception as e:
            logger.warning(f"⚠️ Browser cleanup warning: {e}")

async def test_with_task_service():
    """Test with task service - no context manager."""
    logger.info("\n" + "="*50)
    logger.info("🚀 Testing with Task Service")
    logger.info("="*50)
    
    try:
        # Create task
        task_id = task_service.create_task("Search for JavaScript tutorials")
        logger.info(f"📝 Created task: {task_id}")
        
        # Execute search
        results = await browser_service.execute_action("search", {
            "query": "JavaScript tutorials for beginners",
            "max_results": 3
        })
        
        # Update task results
        task_service.update_task_result(task_id, {
            "problem_summary": "Searched for JavaScript tutorials",
            "step_by_step_backend_plan": [
                "1. Initialize browser",
                "2. Navigate to Google", 
                "3. Perform search",
                "4. Extract results"
            ],
            "commands_to_run": ["google_search('JavaScript tutorials')"],
            "notes": f"Status: {results.get('status')}, Results: {len(results.get('results', []))}"
        })
        
        logger.info(f"🎯 Task {task_id} completed!")
        logger.info(f"📊 Status: {results.get('status')}")
        
        if results.get('status') == 'success':
            logger.info(f"✅ Found {len(results.get('results', []))} results")
        
        return task_id, results
        
    except Exception as e:
        logger.error(f"❌ Task test failed: {e}")
        return None, {"status": "error", "message": str(e)}
    finally:
        try:
            await browser_service.close_browser()
        except:
            pass

def main():
    """Main function with simple menu."""
    print("\n🎬 VISIBLE BROWSER TEST")
    print("="*40)
    print("This will open Chrome/Brave browser and you can watch it work!")
    print("\nChoose a test:")
    print("1. 🔍 Simple Search Test")
    print("2. 📝 Task Service Test") 
    print("3. 🚀 Both Tests")
    
    try:
        choice = input("\n👉 Enter choice (1-3): ").strip()
        
        # Fix Windows event loop issues
        if sys.platform.startswith('win'):
            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        
        if choice == "1":
            print("🎯 Running Simple Search Test...")
            asyncio.run(simple_test())
        elif choice == "2":
            print("🎯 Running Task Service Test...")
            asyncio.run(test_with_task_service())
        elif choice == "3":
            print("🎯 Running Both Tests...")
            async def run_both():
                await simple_test()
                await asyncio.sleep(2)
                await test_with_task_service()
            asyncio.run(run_both())
        else:
            print("❌ Invalid choice. Please enter 1, 2, or 3.")
    
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted by user")
    except Exception as e:
        print(f"❌ Test failed: {e}")
    finally:
        print("👋 Test completed!")

if __name__ == "__main__":
    main()