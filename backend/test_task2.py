"""Enhanced browser service that can handle complex tasks like laptop searches."""

import asyncio
import re
import logging
from typing import List, Dict, Any, Optional
from urllib.parse import quote_plus
from app.services.browser_service import browser_service

logger = logging.getLogger(__name__)

class EnhancedBrowserService:
    """Enhanced service for complex search tasks."""
    
    def __init__(self):
        self.browser_service = browser_service
    
    async def extract_price_from_text(self, text: str) -> Optional[float]:
        """Extract price from text (handles ₹, Rs, rupees, etc.)."""
        if not text:
            return None
            
        # Common price patterns in Indian context
        price_patterns = [
            r'₹\s*([0-9,]+)',
            r'Rs\.?\s*([0-9,]+)',
            r'INR\s*([0-9,]+)',
            r'([0-9,]+)\s*rupees?',
            r'\$\s*([0-9,]+)',  # Sometimes shows in USD
            r'([0-9,]+)\s*₹',
        ]
        
        for pattern in price_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                try:
                    # Clean the price (remove commas) and convert
                    price_str = matches[0].replace(',', '')
                    return float(price_str)
                except ValueError:
                    continue
        return None

    async def search_laptops_under_budget(self, budget: int = 50000, max_results: int = 10) -> List[Dict[str, Any]]:
        """Search for laptops under specified budget."""
        
        # Multiple search queries for better coverage
        search_queries = [
            f"best laptops under {budget} rupees 2024",
            f"laptops under ₹{budget} in India",
            f"budget laptops {budget} Rs specifications",
            f"top laptops under {budget} INR reviews"
        ]
        
        all_results = []
        
        for i, query in enumerate(search_queries):
            try:
                logger.info(f"🔍 Search {i+1}/4: '{query}'")
                
                # Perform search
                search_results = await self.browser_service.execute_action("search", {
                    "query": query,
                    "max_results": max_results
                })
                
                if search_results.get('status') == 'success':
                    results = search_results.get('results', [])
                    logger.info(f"✅ Found {len(results)} results for query {i+1}")
                    
                    # Process each result
                    for result in results:
                        processed_result = await self.process_laptop_result(result, budget)
                        if processed_result:
                            all_results.append(processed_result)
                    
                    # Add delay between searches to be respectful
                    if i < len(search_queries) - 1:
                        await asyncio.sleep(3)
                        
                else:
                    logger.warning(f"⚠️ Search {i+1} failed: {search_results.get('message')}")
                    
            except Exception as e:
                logger.error(f"❌ Search {i+1} failed: {e}")
                continue
        
        # Remove duplicates and sort by relevance
        unique_results = self.deduplicate_results(all_results)
        
        # Filter by budget if price information is available
        budget_filtered = []
        no_price_results = []
        
        for result in unique_results:
            if result.get('price'):
                if result['price'] <= budget:
                    budget_filtered.append(result)
            else:
                no_price_results.append(result)
        
        # Combine results: budget-filtered first, then others
        final_results = budget_filtered + no_price_results[:max(0, max_results - len(budget_filtered))]
        
        return final_results[:max_results]

    async def process_laptop_result(self, result: Dict[str, Any], budget: int) -> Optional[Dict[str, Any]]:
        """Process individual search result to extract laptop information."""
        
        title = result.get('title', '')
        snippet = result.get('snippet', '')
        url = result.get('url', '')
        
        # Skip if it doesn't seem laptop-related
        laptop_keywords = ['laptop', 'notebook', 'ultrabook', 'gaming laptop', 'business laptop']
        if not any(keyword in title.lower() or keyword in snippet.lower() for keyword in laptop_keywords):
            return None
        
        # Extract price information
        price_text = f"{title} {snippet}"
        estimated_price = await self.extract_price_from_text(price_text)
        
        # Extract laptop specifications if available
        specs = self.extract_laptop_specs(f"{title} {snippet}")
        
        # Calculate relevance score
        relevance_score = self.calculate_relevance_score(title, snippet, budget, estimated_price)
        
        return {
            'title': title,
            'url': url,
            'snippet': snippet[:150] + "..." if len(snippet) > 150 else snippet,
            'price': estimated_price,
            'price_range': self.get_price_range(estimated_price, budget),
            'specifications': specs,
            'relevance_score': relevance_score,
            'source': result.get('source', 'Google'),
            'budget_friendly': estimated_price <= budget if estimated_price else True
        }

    def extract_laptop_specs(self, text: str) -> Dict[str, str]:
        """Extract laptop specifications from text."""
        specs = {}
        
        # RAM patterns
        ram_pattern = r'(\d+)\s*GB\s*RAM|(\d+)GB\s*DDR'
        ram_match = re.search(ram_pattern, text, re.IGNORECASE)
        if ram_match:
            specs['ram'] = f"{ram_match.group(1) or ram_match.group(2)}GB RAM"
        
        # Storage patterns
        storage_patterns = [
            r'(\d+)\s*GB\s*SSD',
            r'(\d+)\s*TB\s*HDD',
            r'(\d+)\s*GB\s*HDD'
        ]
        for pattern in storage_patterns:
            storage_match = re.search(pattern, text, re.IGNORECASE)
            if storage_match:
                unit = 'SSD' if 'SSD' in pattern else 'HDD'
                size = storage_match.group(1)
                specs['storage'] = f"{size}GB {unit}" if 'GB' in pattern else f"{size}TB {unit}"
                break
        
        # Processor patterns
        processor_patterns = [
            r'(Intel\s+Core\s+i[3579])',
            r'(AMD\s+Ryzen\s+[3579])',
            r'(Intel\s+Celeron)',
            r'(Intel\s+Pentium)'
        ]
        for pattern in processor_patterns:
            proc_match = re.search(pattern, text, re.IGNORECASE)
            if proc_match:
                specs['processor'] = proc_match.group(1)
                break
        
        return specs

    def calculate_relevance_score(self, title: str, snippet: str, budget: int, price: Optional[float]) -> float:
        """Calculate relevance score for ranking results."""
        score = 0.0
        text = f"{title} {snippet}".lower()
        
        # Price relevance (higher score for prices closer to budget)
        if price:
            if price <= budget:
                # Closer to budget gets higher score
                price_ratio = price / budget
                score += (1 - abs(price_ratio - 0.8)) * 30  # Sweet spot around 80% of budget
            else:
                score -= 20  # Penalty for over-budget
        
        # Keyword relevance
        high_value_keywords = ['best', 'top', 'recommended', 'review', '2024', '2025']
        for keyword in high_value_keywords:
            if keyword in text:
                score += 5
        
        # Specification mentions
        spec_keywords = ['ram', 'ssd', 'processor', 'intel', 'amd', 'nvidia', 'graphics']
        for keyword in spec_keywords:
            if keyword in text:
                score += 3
        
        # Brand mentions (trusted brands get higher scores)
        trusted_brands = ['dell', 'hp', 'lenovo', 'asus', 'acer', 'apple', 'msi']
        for brand in trusted_brands:
            if brand in text:
                score += 8
        
        return max(0, score)

    def deduplicate_results(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate results based on URL and title similarity."""
        unique_results = []
        seen_urls = set()
        seen_titles = set()
        
        for result in results:
            url = result.get('url', '')
            title = result.get('title', '').lower()
            
            # Skip if we've seen this URL
            if url in seen_urls:
                continue
            
            # Skip if we've seen very similar title
            title_words = set(title.split())
            is_duplicate = False
            for seen_title in seen_titles:
                seen_words = set(seen_title.split())
                # If 70% of words are same, consider duplicate
                if len(title_words & seen_words) / len(title_words | seen_words) > 0.7:
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                unique_results.append(result)
                seen_urls.add(url)
                seen_titles.add(title)
        
        return unique_results

    def get_price_range(self, price: Optional[float], budget: int) -> str:
        """Categorize price into ranges."""
        if not price:
            return "Price not available"
        
        if price <= budget * 0.5:
            return "Budget-friendly"
        elif price <= budget * 0.8:
            return "Mid-range"
        elif price <= budget:
            return "Premium (within budget)"
        else:
            return f"Over budget (₹{int(price - budget):,} more)"

    def get_price_range(self, price: Optional[float], budget: int) -> str:
        """Categorize price into ranges."""
        if not price:
            return "Price not available"
        
        if price <= budget * 0.5:
            return "Budget-friendly"
        elif price <= budget * 0.8:
            return "Mid-range" 
        elif price <= budget:
            return "Premium (within budget)"
        else:
            return f"Over budget (₹{int(price - budget):,} more)"

    async def format_laptop_results(self, results: List[Dict[str, Any]], top_n: int = 5) -> Dict[str, Any]:
        """Format results into a nice summary."""
        
        # Sort by relevance score
        sorted_results = sorted(results, key=lambda x: x.get('relevance_score', 0), reverse=True)
        top_results = sorted_results[:top_n]
        
        # Create formatted summary
        summary = {
            "search_summary": {
                "total_results_found": len(results),
                "top_results_selected": len(top_results),
                "budget_analyzed": "₹50,000",
                "search_completed": True
            },
            "top_laptops": [],
            "price_analysis": {
                "within_budget": 0,
                "over_budget": 0,
                "price_available": 0
            }
        }
        
        for i, result in enumerate(top_results):
            laptop_info = {
                "rank": i + 1,
                "title": result['title'],
                "price": f"₹{int(result['price']):,}" if result['price'] else "Price not available",
                "price_category": result['price_range'],
                "specifications": result['specifications'],
                "summary": result['snippet'],
                "source_url": result['url'],
                "relevance_score": round(result['relevance_score'], 1)
            }
            summary["top_laptops"].append(laptop_info)
            
            # Update price analysis
            if result['price']:
                summary["price_analysis"]["price_available"] += 1
                if result['price'] <= 50000:
                    summary["price_analysis"]["within_budget"] += 1
                else:
                    summary["price_analysis"]["over_budget"] += 1
        
        return summary

# Enhanced service instance
enhanced_browser = EnhancedBrowserService()