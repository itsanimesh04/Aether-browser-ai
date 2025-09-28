"""Browser automation service using Playwright."""
import asyncio
from typing import List, Dict, Any, Optional
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from app.config import settings

class BrowserService:
    """Service for browser automation tasks."""
    
    def __init__(self):
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
    
    async def start_browser(self):
        """Initialize browser instance."""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=settings.HEADLESS,
            args=['--no-sandbox', '--disable-setuid-sandbox']
        )
        self.context = await self.browser.new_context()
        self.page = await self.context.new_page()
        
        # Set timeout
        self.page.set_default_timeout(settings.BROWSER_TIMEOUT)
    
    async def close_browser(self):
        """Close browser and cleanup."""
        if self.browser:
            await self.browser.close()
        if hasattr(self, 'playwright'):
            await self.playwright.stop()
    
    async def search_google(self, query: str) -> List[Dict[str, Any]]:
        """
        Search Google and return top results.
        Returns list of dictionaries with title, url, snippet.
        """
        if not self.page:
            await self.start_browser()
        
        try:
            # Navigate to Google
            await self.page.goto("https://www.google.com")
            
            # Accept cookies if present
            try:
                await self.page.click('button[id="L2AGLb"]', timeout=2000)
            except:
                pass  # Cookie button not found, continue
            
            # Search
            await self.page.fill('input[name="q"]', query)
            await self.page.press('input[name="q"]', 'Enter')
            
            # Wait for results
            await self.page.wait_for_selector('div[id="search"]', timeout=10000)
            
            # Extract results
            results = []
            search_results = await self.page.query_selector_all('div[data-ved] h3')
            
            for i, result in enumerate(search_results[:5]):  # Top 5 results
                try:
                    title = await result.text_content()
                    link_element = await result.query_selector('xpath=..')
                    url = await link_element.get_attribute('href') if link_element else ""
                    
                    results.append({
                        "title": title,
                        "url": url,
                        "snippet": f"Search result {i+1} for: {query}",
                        "rank": i+1
                    })
                except Exception as e:
                    print(f"Error extracting result {i}: {e}")
            
            return results
            
        except Exception as e:
            raise Exception(f"Search failed: {str(e)}")
    
    async def extract_page_content(self, url: str) -> Dict[str, Any]:
        """
        Extract basic content from a web page.
        Returns dictionary with title, text content, and metadata.
        """
        if not self.page:
            await self.start_browser()
        
        try:
            await self.page.goto(url)
            await self.page.wait_for_load_state('networkidle')
            
            title = await self.page.title()
            content = await self.page.text_content('body')
            
            return {
                "url": url,
                "title": title,
                "content": content[:1000] + "..." if len(content) > 1000 else content,
                "status": "success"
            }
            
        except Exception as e:
            return {
                "url": url,
                "title": "",
                "content": "",
                "status": "error",
                "error": str(e)
            }
    
    async def execute_action(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a browser action based on action type and parameters.
        """
        if action == "search":
            query = parameters.get("query", "")
            results = await self.search_google(query)
            return {"action": "search", "query": query, "results": results}
        
        elif action == "extract":
            url = parameters.get("url", "")
            content = await self.extract_page_content(url)
            return {"action": "extract", "content": content}
        
        else:
            return {"action": action, "status": "error", "message": f"Unknown action: {action}"}

# Global browser service instance
browser_service = BrowserService()