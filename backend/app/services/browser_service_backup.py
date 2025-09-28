"""Real browser automation service using Playwright."""
import asyncio
from typing import List, Dict, Any, Optional
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from app.config import settings

class BrowserService:
    """Service for real browser automation tasks."""
    
    def __init__(self):
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
    
    async def start_browser(self):
        """Initialize real browser instance."""
        if not self.playwright:
            self.playwright = await async_playwright().start()
            
        if not self.browser:
            self.browser = await self.playwright.chromium.launch(
                headless=settings.HEADLESS,
                args=[
                    '--no-sandbox', 
                    '--disable-setuid-sandbox',
                    '--disable-dev-shm-usage',
                    '--disable-gpu'
                ]
            )
            
        if not self.context:
            self.context = await self.browser.new_context(
                viewport={'width': 1280, 'height': 720},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            
        if not self.page:
            self.page = await self.context.new_page()
            self.page.set_default_timeout(settings.BROWSER_TIMEOUT)
    
    async def close_browser(self):
        """Close browser and cleanup."""
        try:
            if self.page:
                await self.page.close()
                self.page = None
            if self.context:
                await self.context.close() 
                self.context = None
            if self.browser:
                await self.browser.close()
                self.browser = None
            if self.playwright:
                await self.playwright.stop()
                self.playwright = None
        except Exception as e:
            print(f"Browser cleanup warning: {e}")
    
    async def real_google_search(self, query: str) -> List[Dict[str, Any]]:
        """Real Google search with Playwright."""
        await self.start_browser()
        
        try:
            print(f"Ì¥ç Searching Google for: {query}")
            
            # Navigate to Google
            await self.page.goto("https://www.google.com", wait_until="domcontentloaded")
            
            # Handle cookie consent if present
            try:
                accept_button = await self.page.wait_for_selector(
                    'button:has-text("Accept"), button:has-text("I agree"), button[id="L2AGLb"]', 
                    timeout=3000
                )
                if accept_button:
                    await accept_button.click()
                    print("‚úì Accepted cookies")
            except:
                print("‚Üí No cookie consent found, continuing...")
            
            # Find search box and enter query
            search_box = await self.page.wait_for_selector('input[name="q"], textarea[name="q"]')
            await search_box.fill(query)
            await search_box.press('Enter')
            
            print("‚úì Search query submitted")
            
            # Wait for results to load
            await self.page.wait_for_selector('div[id="search"], div[id="rso"]', timeout=15000)
            print("‚úì Search results loaded")
            
            # Extract search results
            results = []
            
            # Try different selectors for search results
            result_selectors = [
                'div[data-ved] h3',  # Standard results
                'h3',                # Fallback
                '[data-header-feature] h3'  # Alternative
            ]
            
            search_results = []
            for selector in result_selectors:
                search_results = await self.page.query_selector_all(selector)
                if search_results:
                    print(f"‚úì Found {len(search_results)} results with selector: {selector}")
                    break
            
            for i, result_element in enumerate(search_results[:5]):  # Top 5 results
                try:
                    title = await result_element.text_content()
                    if not title or len(title.strip()) < 3:
                        continue
                        
                    # Get the parent link
                    link_element = result_element
                    url = ""
                    
                    # Try to find parent link
                    for _ in range(3):  # Go up max 3 levels
                        parent = await link_element.query_selector('xpath=..')
                        if parent:
                            href = await parent.get_attribute('href')
                            if href and href.startswith('http'):
                                url = href
                                break
                            link_element = parent
                    
                    # Try to get snippet from nearby text
                    snippet = ""
                    try:
                        parent = await result_element.query_selector('xpath=../..')
                        if parent:
                            snippet_text = await parent.text_content()
                            if snippet_text and len(snippet_text) > len(title):
                                snippet = snippet_text[len(title):].strip()[:200]
                    except:
                        pass
                    
                    if not snippet:
                        snippet = f"Search result {i+1} for query: {query}"
                    
                    results.append({
                        "title": title.strip(),
                        "url": url or f"https://www.google.com/search?q={query}",
                        "snippet": snippet,
                        "rank": i+1
                    })
                    
                    print(f"  {i+1}. {title[:60]}...")
                    
                except Exception as e:
                    print(f"‚ö†Ô∏è Error extracting result {i}: {e}")
                    continue
            
            print(f"‚úÖ Successfully extracted {len(results)} search results")
            return results
            
        except Exception as e:
            error_msg = f"Real Google search failed: {str(e)}"
            print(f"‚ùå {error_msg}")
            raise Exception(error_msg)
    
    async def extract_page_content(self, url: str) -> Dict[str, Any]:
        """Extract content from a real webpage."""
        await self.start_browser()
        
        try:
            print(f"Ì≥Ñ Extracting content from: {url}")
            
            await self.page.goto(url, wait_until="domcontentloaded", timeout=30000)
            
            # Extract page info
            title = await self.page.title()
            
            # Get main content (try different strategies)
            content = ""
            
            # Strategy 1: Try main content areas
            main_selectors = ['main', 'article', '.content', '#content', '.post', '.article']
            for selector in main_selectors:
                try:
                    element = await self.page.query_selector(selector)
                    if element:
                        content = await element.text_content()
                        if content and len(content.strip()) > 100:
                            break
                except:
                    continue
            
            # Strategy 2: Fallback to body
            if not content or len(content.strip()) < 50:
                content = await self.page.text_content('body')
            
            # Clean and truncate content
            if content:
                content = content.strip()
                if len(content) > 2000:
                    content = content[:2000] + "..."
            
            result = {
                "url": url,
                "title": title or "No title found",
                "content": content or "No content extracted",
                "status": "success",
                "word_count": len(content.split()) if content else 0
            }
            
            print(f"‚úÖ Extracted {result['word_count']} words from {title[:50]}")
            return result
            
        except Exception as e:
            error_msg = f"Content extraction failed: {str(e)}"
            print(f"‚ùå {error_msg}")
            return {
                "url": url,
                "title": "",
                "content": "",
                "status": "error",
                "error": error_msg
            }
    
    async def execute_action(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a real browser action."""
        try:
            print(f"Ì∫Ä Executing action: {action}")
            
            if action == "search":
                query = parameters.get("query", "")
                if not query:
                    return {
                        "action": "search",
                        "status": "error",
                        "message": "No search query provided"
                    }
                
                results = await self.real_google_search(query)
                return {
                    "action": "search",
                    "query": query,
                    "results": results,
                    "status": "success",
                    "message": f"Found {len(results)} results for '{query}'"
                }
            
            elif action == "extract":
                url = parameters.get("url", "")
                if not url:
                    return {
                        "action": "extract",
                        "status": "error", 
                        "message": "No URL provided"
                    }
                
                content = await self.extract_page_content(url)
                return {
                    "action": "extract",
                    "content": content,
                    "status": "success",
                    "message": f"Content extracted from {url}"
                }
            
            elif action == "navigate":
                url = parameters.get("url", "")
                if not url:
                    return {
                        "action": "navigate",
                        "status": "error",
                        "message": "No URL provided"
                    }
                
                await self.start_browser()
                await self.page.goto(url, wait_until="domcontentloaded")
                title = await self.page.title()
                
                return {
                    "action": "navigate",
                    "url": url,
                    "title": title,
                    "status": "success",
                    "message": f"Navigated to {url}"
                }
            
            else:
                return {
                    "action": action,
                    "status": "error",
                    "message": f"Unknown action: {action}. Supported actions: search, extract, navigate"
                }
                
        except Exception as e:
            error_msg = f"Action '{action}' failed: {str(e)}"
            print(f"‚ùå {error_msg}")
            return {
                "action": action,
                "status": "error",
                "message": error_msg
            }

# Global browser service instance
browser_service = BrowserService()
