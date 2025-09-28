"""Enhanced browser service with comprehensive automation capabilities."""
import asyncio
import logging
import random
import time
from typing import List, Dict, Any, Optional
from urllib.parse import quote_plus, urlparse
from playwright.async_api import async_playwright, Browser, BrowserContext, Page, Playwright
from app.config import settings


# Configure detailed logging
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO, 
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)

class BrowserServiceError(Exception):
    """Base exception for browser service errors."""
    pass

class SearchError(BrowserServiceError):
    """Exception for search-related errors."""
    pass

class ExtractionError(BrowserServiceError):
    """Exception for content extraction errors."""
    pass

class NavigationError(BrowserServiceError):
    """Exception for navigation errors."""
    pass

class BrowserService:
    """Comprehensive browser automation service with enhanced capabilities."""

    def __init__(self):
        self.playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self._is_initialized = False
        
        # Browser configuration
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ]

    async def start_browser(self):
        """Initialize Playwright and launch browser with comprehensive setup."""
        if self._is_initialized:
            logger.info("[BROWSER] Already initialized, skipping startup")
            return

        try:
            logger.info("[BROWSER] Starting Playwright...")
            self.playwright = await async_playwright().start()

            if not self.browser:
                logger.info("[BROWSER] Launching browser...")
                
                # Define browser paths to try
                browser_paths = [
                    # Chrome paths
                    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                    # Brave paths  
                    r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
                    r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe",
                    # Edge paths (fallback)
                    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                    # Use default Chromium
                    None
                ]
                
                browser_args = [
                    "--start-maximized",
                    "--disable-blink-features=AutomationControlled",
                    "--disable-web-security",
                    "--disable-features=VizDisplayCompositor",
                    "--no-first-run",
                    "--disable-default-apps",
                    "--disable-extensions",
                    "--disable-plugins",
                    "--disable-popup-blocking",
                    "--disable-translate",
                    "--disable-background-timer-throttling",
                    "--disable-renderer-backgrounding",
                    "--disable-backgrounding-occluded-windows",
                    "--disable-client-side-phishing-detection",
                    "--disable-component-extensions-with-background-pages",
                    "--disable-dev-shm-usage",
                    "--no-sandbox"
                ]
                
                browser_launched = False
                last_error = None
                
                for browser_path in browser_paths:
                    try:
                        if browser_path:
                            logger.info(f"[BROWSER] Attempting to use browser at: {browser_path}")
                            self.browser = await self.playwright.chromium.launch(
                                executable_path=browser_path,
                                headless=settings.HEADLESS,
                                args=browser_args,
                                slow_mo=50 if not settings.HEADLESS else 0,
                                timeout=60000  # 60 second timeout
                            )
                        else:
                            logger.info("[BROWSER] Using default Chromium...")
                            self.browser = await self.playwright.chromium.launch(
                                headless=settings.HEADLESS,
                                args=browser_args,
                                slow_mo=50 if not settings.HEADLESS else 0,
                                timeout=60000
                            )
                        
                        browser_launched = True
                        logger.info(f"[BROWSER] Successfully launched browser (headless: {settings.HEADLESS})")
                        break
                        
                    except Exception as e:
                        last_error = e
                        logger.warning(f"[BROWSER] Failed to launch browser with path {browser_path}: {e}")
                        continue
                
                if not browser_launched:
                    raise BrowserServiceError(f"Could not launch any browser. Last error: {last_error}")

            # Create browser context
            if not self.context:
                logger.info("[BROWSER] Creating new browser context...")
                
                # Random user agent for better stealth
                user_agent = random.choice(self.user_agents)
                
                self.context = await self.browser.new_context(
                    viewport={"width": 1920, "height": 1080},
                    user_agent=user_agent,
                    locale="en-US",
                    timezone_id="America/New_York",
                    permissions=["geolocation"],
                    extra_http_headers={
                        "Accept-Language": "en-US,en;q=0.9",
                        "Accept-Encoding": "gzip, deflate, br",
                        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8",
                        "Upgrade-Insecure-Requests": "1",
                        "Sec-Fetch-Site": "none",
                        "Sec-Fetch-Mode": "navigate",
                        "Sec-Fetch-User": "?1",
                        "Cache-Control": "max-age=0"
                    }
                )
                
                logger.info(f"[BROWSER] Context created with user agent: {user_agent[:50]}...")

            # Create new page
            if not self.page:
                logger.info("[BROWSER] Opening new page...")
                self.page = await self.context.new_page()
                
                # Enhanced anti-detection measures
                await self.page.add_init_script("""
                    // Remove webdriver property
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined,
                    });
                    
                    // Override plugins
                    Object.defineProperty(navigator, 'plugins', {
                        get: () => [1, 2, 3, 4, 5],
                    });
                    
                    // Override languages
                    Object.defineProperty(navigator, 'languages', {
                        get: () => ['en-US', 'en'],
                    });
                    
                    // Override permissions
                    const originalQuery = window.navigator.permissions.query;
                    window.navigator.permissions.query = (parameters) => (
                        parameters.name === 'notifications' ?
                            Promise.resolve({ state: Notification.permission }) :
                            originalQuery(parameters)
                    );
                    
                    // Randomize screen properties
                    Object.defineProperty(window.screen, 'availHeight', {
                        get: () => 1040
                    });
                    Object.defineProperty(window.screen, 'availWidth', {
                        get: () => 1920
                    });
                """)
                
                # Set timeouts
                self.page.set_default_timeout(settings.BROWSER_TIMEOUT)
                self.page.set_default_navigation_timeout(settings.BROWSER_TIMEOUT)
                
                logger.info("[BROWSER] Page setup completed")

            self._is_initialized = True
            logger.info("[BROWSER] Browser service fully initialized")
            
        except Exception as e:
            logger.error(f"[BROWSER] Failed to start browser: {e}")
            await self.close_browser()  # Cleanup on failure
            raise BrowserServiceError(f"Browser startup failed: {str(e)}")

    async def close_browser(self):
        """Close the browser and stop Playwright with comprehensive cleanup."""
        cleanup_errors = []
        
        try:
            if self.page:
                logger.info("[BROWSER] Closing page...")
                try:
                    await self.page.close()
                except Exception as e:
                    cleanup_errors.append(f"Page close error: {e}")
                self.page = None
                
            if self.context:
                logger.info("[BROWSER] Closing browser context...")
                try:
                    await self.context.close()
                except Exception as e:
                    cleanup_errors.append(f"Context close error: {e}")
                self.context = None
                
            if self.browser:
                logger.info("[BROWSER] Closing browser...")
                try:
                    await self.browser.close()
                except Exception as e:
                    cleanup_errors.append(f"Browser close error: {e}")
                self.browser = None
                
            if self.playwright:
                logger.info("[BROWSER] Stopping Playwright...")
                try:
                    await self.playwright.stop()
                except Exception as e:
                    cleanup_errors.append(f"Playwright stop error: {e}")
                self.playwright = None
            
            self._is_initialized = False
            
            if cleanup_errors:
                logger.warning(f"[BROWSER] Cleanup completed with warnings: {'; '.join(cleanup_errors)}")
            else:
                logger.info("[BROWSER] Browser cleanup completed successfully")
                
        except Exception as e:
            logger.error(f"[BROWSER] Critical cleanup error: {e}")

    async def human_like_delay(self, min_ms: int = 500, max_ms: int = 2000):
        """Add human-like delay with randomization."""
        delay = random.randint(min_ms, max_ms) / 1000
        logger.debug(f"[BROWSER] Human-like delay: {delay:.2f}s")
        await asyncio.sleep(delay)

    async def safe_click(self, selector: str, timeout: int = 5000) -> bool:
        """Safely click an element with multiple attempts."""
        if not self.page:
            return False
            
        try:
            # Wait for element to be visible and enabled
            element = await self.page.wait_for_selector(
                selector, 
                state="visible", 
                timeout=timeout
            )
            
            if element:
                # Scroll into view if needed
                await element.scroll_into_view_if_needed()
                await self.human_like_delay(200, 500)
                
                # Click with human-like behavior
                await element.click()
                await self.human_like_delay(300, 800)
                return True
                
        except Exception as e:
            logger.debug(f"[BROWSER] Safe click failed for {selector}: {e}")
            
        return False

    async def safe_type(self, selector: str, text: str, clear: bool = True) -> bool:
        """Safely type text into an element."""
        if not self.page:
            return False
            
        try:
            element = await self.page.wait_for_selector(
                selector,
                state="visible",
                timeout=5000
            )
            
            if element:
                await element.scroll_into_view_if_needed()
                await self.human_like_delay(200, 500)
                
                if clear:
                    await element.fill("")
                    await self.human_like_delay(100, 300)
                
                # Type with human-like delays
                for char in text:
                    await element.type(char, delay=random.randint(50, 150))
                
                await self.human_like_delay(300, 600)
                return True
                
        except Exception as e:
            logger.debug(f"[BROWSER] Safe type failed for {selector}: {e}")
            
        return False

    async def google_search(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Perform comprehensive Google search with enhanced result extraction."""
        await self.start_browser()
        
        if not self.page:
            raise SearchError("Browser page not available")
            
        try:
            logger.info(f"[SEARCH] Starting Google search for: '{query}'")
            
            # Navigate to Google with retries
            max_nav_attempts = 3
            for attempt in range(max_nav_attempts):
                try:
                    logger.info(f"[SEARCH] Navigation attempt {attempt + 1}/{max_nav_attempts}")
                    await self.page.goto(
                        "https://www.google.com", 
                        wait_until="domcontentloaded",
                        timeout=30000
                    )
                    break
                except Exception as e:
                    if attempt == max_nav_attempts - 1:
                        raise NavigationError(f"Failed to navigate to Google after {max_nav_attempts} attempts: {e}")
                    await asyncio.sleep(2)
            
            await self.human_like_delay(1000, 2000)

            # Handle cookie consent with multiple selectors
            logger.info("[SEARCH] Handling cookie consent...")
            cookie_selectors = [
                'button:has-text("Accept all")',
                'button:has-text("I agree")',
                'button:has-text("Accept")',
                'button[id="L2AGLb"]',
                '#L2AGLb',
                'button[aria-label="Accept all"]',
                'div[role="button"]:has-text("Accept")'
            ]

            cookie_handled = False
            for selector in cookie_selectors:
                if await self.safe_click(selector, 3000):
                    logger.info(f"[SEARCH] Cookie consent handled with: {selector}")
                    cookie_handled = True
                    break
            
            if not cookie_handled:
                logger.info("[SEARCH] No cookie consent found or needed")

            # Find and interact with search input
            logger.info("[SEARCH] Locating search input...")
            search_selectors = [
                'input[name="q"]',
                'textarea[name="q"]',
                'input[aria-label*="Search"]',
                'input[role="combobox"]',
                '#APjFqb'  # New Google search box ID
            ]

            search_success = False
            for selector in search_selectors:
                if await self.safe_type(selector, query):
                    logger.info(f"[SEARCH] Query typed using selector: {selector}")
                    
                    # Press Enter to search
                    try:
                        await self.page.keyboard.press("Enter")
                        search_success = True
                        break
                    except Exception as e:
                        logger.debug(f"[SEARCH] Failed to press Enter: {e}")
                        continue

            if not search_success:
                raise SearchError("Could not find or interact with Google search input")

            # Wait for search results with multiple strategies
            logger.info("[SEARCH] Waiting for search results...")
            result_indicators = [
                'div[id="search"]',
                'div[id="rso"]', 
                '.g',
                '#search',
                '#rso'
            ]
            
            results_loaded = False
            for indicator in result_indicators:
                try:
                    await self.page.wait_for_selector(
                        indicator, 
                        state="visible",
                        timeout=15000
                    )
                    results_loaded = True
                    logger.info(f"[SEARCH] Results loaded (detected by: {indicator})")
                    break
                except Exception:
                    continue

            if not results_loaded:
                # Take screenshot for debugging
                if not settings.HEADLESS:
                    try:
                        await self.page.screenshot(path="debug_search_results.png")
                        logger.info("[SEARCH] Debug screenshot saved: debug_search_results.png")
                    except:
                        pass
                raise SearchError("Search results failed to load")

            await self.human_like_delay(1000, 2000)

            # Extract search results with comprehensive selectors
            logger.info("[SEARCH] Extracting search results...")
            results = []
            
            # Multiple strategies for finding result containers
            result_container_selectors = [
                'div.g',
                'div[data-ved]',
                '.srg > div',
                'div[data-header-feature]',
                '.g div[data-ved]',
                '#search div[data-ved]'
            ]

            search_results = []
            for container_selector in result_container_selectors:
                search_results = await self.page.query_selector_all(container_selector)
                if len(search_results) >= 3:  # Need at least 3 results for success
                    logger.info(f"[SEARCH] Found {len(search_results)} result containers using: {container_selector}")
                    break

            if not search_results:
                logger.warning("[SEARCH] No result containers found, trying fallback extraction")
                # Fallback: try to extract any links from the page
                all_links = await self.page.query_selector_all('a[href*="http"]')
                search_results = all_links[:max_results * 2]  # Take more for filtering

            # Extract data from each result
            extracted_count = 0
            for i, result_element in enumerate(search_results[:max_results * 3]):  # Process more than needed
                if extracted_count >= max_results:
                    break
                    
                try:
                    # Extract title with multiple strategies
                    title = ""
                    title_selectors = [
                        'h3 a', 'h3', 'a h3', 
                        '[role="heading"] a', 
                        'div[role="heading"]',
                        '.LC20lb'  # Google's title class
                    ]
                    
                    title_element = None
                    for title_selector in title_selectors:
                        title_element = await result_element.query_selector(title_selector)
                        if title_element:
                            title = await title_element.text_content()
                            if title and len(title.strip()) > 3:
                                break
                    
                    # Skip if no meaningful title
                    if not title or len(title.strip()) < 3:
                        continue

                    # Extract URL
                    url = ""
                    if title_element:
                        # Try to get href from title element or its parent
                        if title_element.tag_name.lower() == 'a':
                            url = await title_element.get_attribute('href')
                        else:
                            # Look for parent or child anchor
                            anchor = await title_element.query_selector('xpath=ancestor-or-self::a[1]')
                            if not anchor:
                                anchor = await title_element.query_selector('a')
                            if anchor:
                                url = await anchor.get_attribute('href')

                    # Clean and validate URL
                    if url:
                        # Handle Google redirect URLs
                        if '/url?q=' in url:
                            try:
                                url = url.split('/url?q=')[1].split('&')[0]
                                from urllib.parse import unquote
                                url = unquote(url)
                            except:
                                pass
                        
                        # Validate URL
                        if not url.startswith('http'):
                            if url.startswith('/'):
                                url = f"https://google.com{url}"
                            else:
                                url = f"https://{url}"

                    # Extract snippet/description
                    snippet = ""
                    snippet_selectors = [
                        '.VwiC3b',  # Current Google snippet class
                        '.s3v9rd',  # Alternative snippet class
                        '.st',      # Classic snippet class
                        '[data-content-feature="1"]',
                        '.IsZvec',
                        '.BNeawe.s3v9rd.AP7Wnd'  # Mobile snippet class
                    ]
                    
                    for snippet_selector in snippet_selectors:
                        try:
                            snippet_element = await result_element.query_selector(snippet_selector)
                            if snippet_element:
                                snippet_text = await snippet_element.text_content()
                                if snippet_text and len(snippet_text.strip()) > 10:
                                    snippet = snippet_text.strip()
                                    break
                        except:
                            continue

                    # Generate fallback snippet if none found
                    if not snippet:
                        snippet = f"Search result {extracted_count + 1} for query: {query}"

                    # Clean and limit snippet
                    if len(snippet) > 200:
                        snippet = snippet[:200] + "..."

                    # Create result object
                    result_data = {
                        "title": title.strip(),
                        "url": url if url and url.startswith('http') else f"https://google.com/search?q={quote_plus(query)}",
                        "snippet": snippet,
                        "rank": extracted_count + 1,
                        "source": "google"
                    }
                    
                    results.append(result_data)
                    extracted_count += 1
                    
                    logger.info(f"[SEARCH] Result {extracted_count}: {title.strip()[:50]}...")

                except Exception as e:
                    logger.debug(f"[SEARCH] Failed to extract result {i}: {e}")
                    continue

            logger.info(f"[SEARCH] Successfully extracted {len(results)} search results")
            
            # Brief pause to see results if not headless
            if not settings.HEADLESS and results:
                await asyncio.sleep(1)
            
            return results

        except Exception as e:
            error_msg = f"Google search failed: {str(e)}"
            logger.error(f"[SEARCH] {error_msg}")
            
            # Take debug screenshot if possible
            if self.page and not settings.HEADLESS:
                try:
                    await self.page.screenshot(path="error_google_search.png")
                    logger.info("[SEARCH] Error screenshot saved: error_google_search.png")
                except:
                    pass
            
            raise SearchError(error_msg)

    async def extract_page_content(self, url: str, max_length: int = 2000) -> Dict[str, Any]:
        """Extract comprehensive content from a web page."""
        await self.start_browser()
        
        if not self.page:
            raise ExtractionError("Browser page not available")
            
        try:
            logger.info(f"[EXTRACT] Extracting content from: {url}")
            
            # Validate URL
            if not url.startswith('http'):
                url = f"https://{url}"
            
            # Navigate to the URL
            await self.page.goto(
                url, 
                wait_until="domcontentloaded", 
                timeout=30000
            )
            
            await self.human_like_delay(2000, 3000)
            
            # Get basic page info
            title = await self.page.title()
            current_url = self.page.url
            
            logger.info(f"[EXTRACT] Page loaded - Title: {title}")

            # Extract content using multiple strategies
            content = ""
            
            # Strategy 1: Try semantic HTML elements
            semantic_selectors = [
                'main',
                'article', 
                '[role="main"]',
                '.content',
                '#content',
                '.post-content',
                '.article-content',
                '.entry-content'
            ]
            
            for selector in semantic_selectors:
                try:
                    element = await self.page.query_selector(selector)
                    if element:
                        text = await element.text_content()
                        if text and len(text.strip()) > 200:
                            content = text.strip()
                            logger.info(f"[EXTRACT] Content extracted using: {selector}")
                            break
                except:
                    continue
            
            # Strategy 2: Try common content containers
            if not content or len(content.strip()) < 100:
                container_selectors = [
                    '.post',
                    '.article',
                    '.story',
                    '.content-wrapper',
                    '#main-content',
                    '.main-content'
                ]
                
                for selector in container_selectors:
                    try:
                        element = await self.page.query_selector(selector)
                        if element:
                            text = await element.text_content()
                            if text and len(text.strip()) > 100:
                                content = text.strip()
                                logger.info(f"[EXTRACT] Content extracted using container: {selector}")
                                break
                    except:
                        continue
            
            # Strategy 3: Fallback to body content
            if not content or len(content.strip()) < 50:
                logger.info("[EXTRACT] Using fallback body content extraction")
                body_content = await self.page.text_content('body')
                if body_content:
                    content = body_content.strip()

            # Clean and process content
            if content:
                # Remove excessive whitespace and normalize
                content = ' '.join(content.split())
                
                # Remove common unwanted patterns
                unwanted_patterns = [
                    'Cookie Policy',
                    'Accept Cookies',
                    'Privacy Policy',
                    'Terms of Service',
                    'Subscribe to our newsletter'
                ]
                
                for pattern in unwanted_patterns:
                    content = content.replace(pattern, '')
                
                # Truncate if too long
                if len(content) > max_length:
                    content = content[:max_length] + "..."
                    
                logger.info(f"[EXTRACT] Content processed - Length: {len(content)} chars")

            # Extract metadata
            try:
                # Get description meta tag
                description_element = await self.page.query_selector('meta[name="description"]')
                description = ""
                if description_element:
                    description = await description_element.get_attribute('content') or ""
                
                # Get keywords meta tag  
                keywords_element = await self.page.query_selector('meta[name="keywords"]')
                keywords = ""
                if keywords_element:
                    keywords = await keywords_element.get_attribute('content') or ""
                    
            except Exception as e:
                logger.debug(f"[EXTRACT] Metadata extraction failed: {e}")
                description = ""
                keywords = ""

            result = {
                "url": current_url,
                "original_url": url,
                "title": title or "No title found",
                "content": content or "No content extracted",
                "description": description,
                "keywords": keywords,
                "status": "success",
                "word_count": len(content.split()) if content else 0,
                "char_count": len(content) if content else 0,
                "extraction_time": time.time()
            }
            
            logger.info(f"[EXTRACT] Extraction completed - Words: {result['word_count']}, Chars: {result['char_count']}")
            return result

        except Exception as e:
            error_msg = f"Content extraction failed: {str(e)}"
            logger.error(f"[EXTRACT] {error_msg}")
            
            return {
                "url": url,
                "original_url": url,
                "title": "",
                "content": "",
                "description": "",
                "keywords": "",
                "status": "error",
                "error": error_msg,
                "word_count": 0,
                "char_count": 0
            }

    async def execute_action(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute browser actions with comprehensive error handling and logging."""
        start_time = time.time()
        
        try:
            logger.info(f"[ACTION] Starting action: {action}")
            logger.info(f"[ACTION] Parameters: {parameters}")
            
            if action == "search":
                query = parameters.get("query", "").strip()
                if not query:
                    return {
                        "action": action,
                        "status": "error",
                        "message": "Query parameter cannot be empty",
                        "error_details": "No search query provided in parameters",
                        "execution_time": time.time() - start_time
                    }
                    
                max_results = parameters.get("max_results", 5)
                max_results = max(1, min(max_results, 20))  # Limit between 1-20
                
                logger.info(f"[ACTION] Executing search for: '{query}' (max_results: {max_results})")
                
                results = await self.google_search(query, max_results)
                
                return {
                    "action": action,
                    "query": query,
                    "results": results,
                    "status": "success",
                    "message": f"Successfully found {len(results)} results for '{query}'",
                    "total_found": len(results),
                    "execution_time": time.time() - start_time,
                    "parameters_used": {
                        "query": query,
                        "max_results": max_results
                    }
                }

            elif action == "extract":
                url = parameters.get("url", "").strip()
                if not url:
                    return {
                        "action": action,
                        "status": "error", 
                        "message": "URL parameter cannot be empty",
                        "error_details": "No URL provided in parameters",
                        "execution_time": time.time() - start_time
                    }
                    
                max_length = parameters.get("max_length", 2000)
                max_length = max(100, min(max_length, 10000))  # Limit between 100-10000
                
                logger.info(f"[ACTION] Executing content extraction from: {url}")
                
                content = await self.extract_page_content(url, max_length)
                
                return {
                    "action": action,
                    "content": content,
                    "status": "success" if content.get("status") == "success" else "error",
                    "message": f"Content extraction completed for {url}",
                    "execution_time": time.time() - start_time,
                    "parameters_used": {
                        "url": url,
                        "max_length": max_length
                    }
                }

            elif action == "navigate":
                url = parameters.get("url", "").strip()
                if not url:
                    return {
                        "action": action,
                        "status": "error",
                        "message": "URL parameter cannot be empty"
                    }
                
                await self.start_browser()
                
                if not url.startswith('http'):
                    url = f"https://{url}"
                
                logger.info(f"[ACTION] Navigating to: {url}")
                
                await self.page.goto(url, wait_until="domcontentloaded", timeout=30000)
                title = await self.page.title()
                current_url = self.page.url
                
                return {
                    "action": action,
                    "url": current_url,
                    "original_url": url,
                    "title": title,
                    "status": "success",
                    "message": f"Successfully navigated to {url}",
                    "execution_time": time.time() - start_time
                }

            else:
                error_msg = f"Unknown action: {action}. Available actions: search, extract, navigate"
                logger.warning(f"[ACTION] {error_msg}")
                return {
                    "action": action,
                    "status": "error",
                    "message": error_msg,
                    "available_actions": ["search", "extract", "navigate"],
                    "execution_time": time.time() - start_time
                }

        except Exception as e:
            error_msg = f"Action '{action}' failed: {str(e)}"
            error_type = type(e).__name__
            
            logger.error(f"[ACTION] {error_msg}")
            logger.error(f"[ACTION] Error type: {error_type}")
            
            # Print full traceback for debugging
            import traceback
            logger.error("[ACTION] Full traceback:")
            for line in traceback.format_exc().splitlines():
                logger.error(f"[ACTION] {line}")
            
            # Take screenshot for debugging if browser is available and not headless
            if self.page and not settings.HEADLESS:
                try:
                    screenshot_path = f"error_{action}_{int(time.time())}.png"
                    await self.page.screenshot(path=screenshot_path)
                    logger.info(f"[ACTION] Debug screenshot saved: {screenshot_path}")
                except Exception as screenshot_error:
                    logger.debug(f"[ACTION] Screenshot failed: {screenshot_error}")
            
            return {
                "action": action,
                "status": "error",
                "message": error_msg,
                "error_type": error_type,
                "error_details": str(e),
                "execution_time": time.time() - start_time,
                "parameters": parameters
            }
        
        finally:
            # Always attempt cleanup but don't let cleanup errors affect the main result
            try:
                if hasattr(self, '_auto_cleanup') and self._auto_cleanup:
                    await self.close_browser()
            except Exception as cleanup_error:
                logger.debug(f"[ACTION] Cleanup warning: {cleanup_error}")

    async def health_check(self) -> Dict[str, Any]:
        """Perform a health check of the browser service."""
        health_status = {
            "service": "BrowserService",
            "status": "unknown",
            "timestamp": time.time(),
            "components": {}
        }
        
        try:
            # Check Playwright availability
            health_status["components"]["playwright"] = {
                "status": "available" if self.playwright else "not_initialized",
                "initialized": self._is_initialized
            }
            
            # Check browser status
            if self.browser:
                health_status["components"]["browser"] = {
                    "status": "active",
                    "connected": self.browser.is_connected()
                }
            else:
                health_status["components"]["browser"] = {
                    "status": "not_initialized"
                }
            
            # Check page status
            if self.page:
                try:
                    page_url = self.page.url
                    health_status["components"]["page"] = {
                        "status": "active",
                        "current_url": page_url
                    }
                except:
                    health_status["components"]["page"] = {
                        "status": "error"
                    }
            else:
                health_status["components"]["page"] = {
                    "status": "not_initialized"
                }
            
            # Overall status
            if all(comp.get("status") in ["active", "available"] 
                   for comp in health_status["components"].values()):
                health_status["status"] = "healthy"
            else:
                health_status["status"] = "degraded"
            
        except Exception as e:
            health_status["status"] = "error"
            health_status["error"] = str(e)
        
        return health_status

    async def __aenter__(self):
        """Async context manager entry."""
        await self.start_browser()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit with cleanup."""
        await self.close_browser()
        
        # Log any exceptions that occurred
        if exc_type:
            logger.error(f"[BROWSER] Context manager exited with exception: {exc_type.__name__}: {exc_val}")
        
        return False  # Don't suppress exceptions

# Singleton instance for use across the application
browser_service = BrowserService()