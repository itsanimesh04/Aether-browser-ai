# """Enhanced command parser with better intent detection."""
# import re
# from typing import Dict, Any

# class CommandParser:
#     """Advanced command parser that extracts intent and parameters from natural language."""
    
#     async def parse_command(self, user_input: str) -> Dict[str, Any]:
#         """Convert natural language to structured browser actions."""
#         user_input_clean = user_input.lower().strip()
        
#         # Fixed regex patterns for better number extraction
#         product_patterns = [
#             r'(?:best|find).*?(?:gaming|laptop).*?under\s+(\d+)\s*(?:k|thousand|rupees|rs)?',
#             r'(?:gaming|laptop).*?(?:under|budget|price).*?(\d+)\s*(?:k|thousand|rupees|rs)?',
#             r'(?:laptop|gaming).*?(\d+)\s*(?:k|thousand|rupees|rs).*?(?:under|budget)',
#             r'under\s+(\d+)\s*(?:k|thousand|rupees|rs)'
#         ]
        
#         print(f"[PARSER] Processing input: '{user_input}'")
        
#         # Check for product search
#         budget_found = None
#         for pattern in product_patterns:
#             match = re.search(pattern, user_input_clean)
#             if match:
#                 budget_str = match.group(1)
#                 print(f"[PARSER] Found budget match: '{budget_str}' using pattern: {pattern}")
                
#                 # Handle 'k' suffix (50k = 50000)
#                 if 'k' in user_input_clean and budget_str:
#                     budget_found = str(int(budget_str) * 1000)
#                 else:
#                     budget_found = budget_str
#                 break
        
#         if budget_found:
#             optimized_query = f"best gaming laptop under {budget_found} rupees India 2024 specifications review"
#             print(f"[PARSER] Created optimized query: '{optimized_query}'")
            
#             return {
#                 "intent": "product_search",
#                 "primary_action": "search",
#                 "parameters": {
#                     "query": optimized_query,
#                     "max_results": 8
#                 },
#                 "follow_up_actions": [],
#                 "user_intent_summary": f"Search for gaming laptops under {budget_found} rupees",
#                 "confidence": 0.9,
#                 "original_query": user_input,
#                 "optimized_query": optimized_query
#             }
        
#         # Default general search
#         print(f"[PARSER] No product pattern matched, using general search")
#         return {
#             "intent": "general_search",
#             "primary_action": "search",
#             "parameters": {
#                 "query": user_input,
#                 "max_results": 5
#             },
#             "follow_up_actions": [],
#             "user_intent_summary": f"General search: {user_input}",
#             "confidence": 0.7,
#             "original_query": user_input
#         }

# command_parser = CommandParser()


# app/services/command_parser.py
"""Enhanced command parser with LLM integration and intelligent fallbacks."""
import re
import asyncio
from typing import Dict, Any
from app.services.llm_adapter import llm_adapter

class CommandParser:
    """Advanced command parser using local LLM with intelligent fallbacks."""
    
    def __init__(self):
        self.product_patterns = [
            r'(?:best|find|search).*?(?:gaming|laptop|computer).*?under\s+(\d+)\s*(?:k|thousand|rupees|rs)?',
            r'(?:gaming|laptop|computer).*?(?:under|budget|price).*?(\d+)\s*(?:k|thousand|rupees|rs)?',
            r'(?:laptop|gaming|computer).*?(\d+)\s*(?:k|thousand|rupees|rs).*?(?:under|budget)',
            r'under\s+(\d+)\s*(?:k|thousand|rupees|rs)'
        ]
        
        self.extraction_patterns = [
            r'(?:extract|scrape|get).*?(?:content|text|data).*?from.*?(https?://\S+)',
            r'(?:read|fetch|grab).*?(https?://\S+)',
            r'(?:content|text).*?(?:from|of).*?(https?://\S+)'
        ]
        
        self.navigation_patterns = [
            r'(?:go to|visit|navigate to|open).*?(https?://\S+)',
            r'(?:browse|check).*?(https?://\S+)'
        ]
    
    async def parse_command(self, user_input: str) -> Dict[str, Any]:
        """Parse command using LLM first, then fallback to rules."""
        print(f"[PARSER] Processing input: '{user_input}'")
        
        try:
            # First try LLM-based parsing
            llm_result = await llm_adapter.parse_command_with_llm(user_input)
            if llm_result and llm_result.get("confidence", 0) > 0.6:
                print(f"[PARSER] LLM parsing successful with confidence: {llm_result.get('confidence')}")
                return llm_result
        except Exception as e:
            print(f"[PARSER] LLM parsing failed: {e}, using rule-based fallback")
        
        # Fallback to rule-based parsing
        return await self._rule_based_parsing(user_input)
    
    async def _rule_based_parsing(self, user_input: str) -> Dict[str, Any]:
        """Rule-based command parsing as fallback."""
        user_input_clean = user_input.lower().strip()
        
        # Check for product search
        product_result = self._check_product_search(user_input, user_input_clean)
        if product_result:
            return product_result
        
        # Check for content extraction
        extraction_result = self._check_content_extraction(user_input, user_input_clean)
        if extraction_result:
            return extraction_result
        
        # Check for navigation
        navigation_result = self._check_navigation(user_input, user_input_clean)
        if navigation_result:
            return navigation_result
        
        # Default to general search
        return self._create_general_search(user_input)
    
    def _check_product_search(self, user_input: str, user_input_clean: str) -> Dict[str, Any]:
        """Check for product search patterns."""
        # Look for budget-related keywords
        if not any(word in user_input_clean for word in ['laptop', 'gaming', 'computer', 'budget', 'under', 'price']):
            return None
        
        budget_found = None
        for pattern in self.product_patterns:
            match = re.search(pattern, user_input_clean)
            if match:
                budget_str = match.group(1)
                print(f"[PARSER] Found budget match: '{budget_str}' using pattern: {pattern}")
                
                # Handle 'k' suffix (50k = 50000)
                if 'k' in user_input_clean and budget_str:
                    budget_found = str(int(budget_str) * 1000)
                else:
                    budget_found = budget_str
                break
        
        # Even without explicit budget, if it's clearly a product search
        product_type = "laptop"
        if "gaming" in user_input_clean:
            product_type = "gaming laptop"
        elif "computer" in user_input_clean:
            product_type = "computer"
        
        if budget_found:
            optimized_query = f"best {product_type} under {budget_found} rupees India 2024 specifications review"
        else:
            optimized_query = f"best {product_type} India 2024 specifications review price"
        
        print(f"[PARSER] Created product search query: '{optimized_query}'")
        
        return {
            "intent": "product_search",
            "primary_action": "search",
            "parameters": {
                "query": optimized_query,
                "max_results": 8
            },
            "follow_up_actions": [],
            "user_intent_summary": f"Search for {product_type}" + (f" under {budget_found} rupees" if budget_found else ""),
            "confidence": 0.85,
            "original_query": user_input,
            "optimized_query": optimized_query,
            "detected_budget": budget_found,
            "detected_product": product_type
        }
    
    def _check_content_extraction(self, user_input: str, user_input_clean: str) -> Dict[str, Any]:
        """Check for content extraction patterns."""
        url_found = None
        for pattern in self.extraction_patterns:
            match = re.search(pattern, user_input_clean)
            if match:
                url_found = match.group(1)
                break
        
        # Also check for standalone URLs
        if not url_found:
            url_match = re.search(r'(https?://\S+)', user_input)
            if url_match:
                url_found = url_match.group(1)
        
        if url_found or any(word in user_input_clean for word in ['extract', 'scrape', 'content', 'text']):
            return {
                "intent": "extract",
                "primary_action": "extract",
                "parameters": {
                    "url": url_found if url_found else "",
                    "max_length": 2000
                },
                "follow_up_actions": [],
                "user_intent_summary": f"Extract content" + (f" from {url_found}" if url_found else ""),
                "confidence": 0.8,
                "original_query": user_input,
                "detected_url": url_found
            }
        
        return None
    
    def _check_navigation(self, user_input: str, user_input_clean: str) -> Dict[str, Any]:
        """Check for navigation patterns."""
        url_found = None
        for pattern in self.navigation_patterns:
            match = re.search(pattern, user_input_clean)
            if match:
                url_found = match.group(1)
                break
        
        if url_found or any(word in user_input_clean for word in ['navigate', 'go to', 'visit', 'open', 'browse']):
            return {
                "intent": "navigate",
                "primary_action": "navigate", 
                "parameters": {
                    "url": url_found if url_found else ""
                },
                "follow_up_actions": [],
                "user_intent_summary": f"Navigate to" + (f" {url_found}" if url_found else " specified URL"),
                "confidence": 0.9,
                "original_query": user_input,
                "detected_url": url_found
            }
        
        return None
    
    def _create_general_search(self, user_input: str) -> Dict[str, Any]:
        """Create general search command."""
        print(f"[PARSER] Using general search for: {user_input}")
        
        return {
            "intent": "general_search",
            "primary_action": "search",
            "parameters": {
                "query": user_input,
                "max_results": 5
            },
            "follow_up_actions": [],
            "user_intent_summary": f"General search: {user_input}",
            "confidence": 0.7,
            "original_query": user_input
        }
    
    async def validate_command(self, parsed_command: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and enhance parsed command."""
        # Ensure required fields
        if "intent" not in parsed_command:
            parsed_command["intent"] = "general_search"
        
        if "primary_action" not in parsed_command:
            parsed_command["primary_action"] = "search"
        
        if "parameters" not in parsed_command:
            parsed_command["parameters"] = {"query": ""}
        
        # Validate parameters based on action
        action = parsed_command["primary_action"]
        params = parsed_command["parameters"]
        
        if action == "search":
            if "query" not in params or not params["query"]:
                params["query"] = parsed_command.get("original_query", "default search")
            if "max_results" not in params:
                params["max_results"] = 5
                
        elif action == "extract":
            if "url" not in params:
                params["url"] = ""
            if "max_length" not in params:
                params["max_length"] = 2000
                
        elif action == "navigate":
            if "url" not in params:
                params["url"] = ""
        
        # Ensure confidence is set
        if "confidence" not in parsed_command:
            parsed_command["confidence"] = 0.5
        
        return parsed_command

# Global command parser instance  
command_parser = CommandParser()