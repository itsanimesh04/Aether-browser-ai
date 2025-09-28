# app/services/llm_adapter.py
"""Enhanced LLM adapter with local Ollama support and intelligent fallbacks."""
import json
import requests
import asyncio
import aiohttp
import re
from typing import Optional, Dict, Any
from app.config import settings

class LLMAdapter:
    """Enhanced adapter supporting local Ollama LLM with intelligent fallbacks."""
    
    def __init__(self):
        self.ollama_url = settings.LOCAL_LLM_URL
        self.model = settings.LOCAL_LLM_MODEL
        self.session = None
    
    async def get_session(self):
        """Get or create aiohttp session."""
        if not self.session:
            self.session = aiohttp.ClientSession()
        return self.session
    
    async def close_session(self):
        """Close aiohttp session."""
        if self.session:
            await self.session.close()
            self.session = None
    
    async def run_llm(self, prompt: str, max_tokens: int = 1000) -> str:
        """Run LLM inference with local Ollama."""
        print(f"[LLM] Processing prompt with {settings.LLM_MODE} mode")
        
        if settings.LLM_MODE == "ollama":
            # Pass max_tokens 500 for small model
            return await self._run_ollama(prompt, max_tokens=500)
        else:
            return await self._run_intelligent_fallback(prompt)
    
    async def _run_ollama(self, prompt: str, max_tokens: int = 500) -> str:
        """Run TinyLlama with optimized prompt (simplified JSON structure)."""
        try:
            print(f"[LLM] Connecting to Ollama at {self.ollama_url}")
            
            session = await self.get_session()
            
            # Simplified prompt and JSON for better results with small models (TinyLlama)
            enhanced_prompt = f"""
You are a web automation assistant. Analyze the user request below. Focus on identifying the main action and the best search term.

User Request: {prompt}

Provide your response in a very concise JSON format. Do NOT include any text, notes, or markdown outside of the JSON block:
{{
    "intent": "search|extract|navigate|click|form|complex",
    "confidence": 0.8,
    "search_query": "The most effective search query or target URL for this request"
}}

Strictly adhere to the JSON format.
"""

            data = {
                "model": self.model,
                "prompt": enhanced_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.1,  # Lower temperature for more focused responses
                    "top_p": 0.8,
                    "num_predict": max_tokens
                }
            }
            
            async with session.post(
                f"{self.ollama_url}/api/generate",
                json=data,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    llm_response = result.get("response", "")
                    
                    print(f"[LLM] Ollama response length: {len(llm_response)} chars")
                    return llm_response
                else:
                    print(f"[LLM] Ollama API error: {response.status}")
                    return await self._run_intelligent_fallback(prompt)
                    
        except Exception as e:
            print(f"[LLM] Ollama failed: {e}, using intelligent fallback")
            return await self._run_intelligent_fallback(prompt)
    
    async def _run_intelligent_fallback(self, prompt: str) -> str:
        """Intelligent rule-based processing when LLM is unavailable."""
        print("[LLM] Using intelligent fallback processing")
        
        prompt_lower = prompt.lower()
        
        # Pattern matching for common queries
        if any(word in prompt_lower for word in ['laptop', 'computer', 'gaming', 'budget', 'under', 'price']):
            return await self._handle_product_search(prompt)
        
        elif any(word in prompt_lower for word in ['extract', 'content', 'text', 'scrape']):
            return await self._handle_content_extraction(prompt)
        
        elif any(word in prompt_lower for word in ['navigate', 'go to', 'visit', 'open']):
            return await self._handle_navigation(prompt)
        
        else:
            return await self._handle_general_search(prompt)
    
    async def _handle_product_search(self, prompt: str) -> str:
        """Handle product search queries intelligently."""
        # Extract budget if mentioned
        budget_match = re.search(r'(\d+)\s*(?:k|thousand|rupees|rs)', prompt.lower())
        budget = None
        if budget_match:
            budget = budget_match.group(1)
            if 'k' in prompt.lower():
                budget = str(int(budget) * 1000)
        
        # Extract product type
        product_type = "laptop"  # Default
        if "gaming" in prompt.lower():
            product_type = "gaming laptop"
        elif "computer" in prompt.lower():
            product_type = "computer"
        
        optimized_query = f"best {product_type}"
        if budget:
            optimized_query += f" under {budget} rupees"
        optimized_query += " India 2024 specifications review"
        
        # Simplified output matching the new minimal LLM output structure for consistency
        return json.dumps({
            "intent": "product_search",
            "confidence": 0.85,
            "search_query": optimized_query,
            "expected_results": f"Product listings for {product_type} with prices and specs",
            "notes": f"Focused on {product_type}" + (f" under {budget} budget" if budget else "")
        }, indent=2)
    
    async def _handle_content_extraction(self, prompt: str) -> str:
        """Handle content extraction requests."""
        # Look for URLs in the prompt
        url_pattern = r'https?://[^\s]+'
        urls = re.findall(url_pattern, prompt)
        
        return json.dumps({
            "intent": "extract",
            "confidence": 0.9,
            "search_query": urls[0] if urls else "",
            "expected_results": "Extracted text content from webpage",
            "notes": f"Target URLs: {urls if urls else 'No URLs detected in prompt'}"
        }, indent=2)
    
    async def _handle_navigation(self, prompt: str) -> str:
        """Handle navigation requests."""
        # Extract URL or website name
        url_pattern = r'https?://[^\s]+'
        urls = re.findall(url_pattern, prompt)
        
        return json.dumps({
            "intent": "navigate", 
            "confidence": 0.9,
            "search_query": urls[0] if urls else prompt,
            "expected_results": "Successfully navigated to target website",
            "notes": f"Target: {urls[0] if urls else 'URL to be determined'}"
        }, indent=2)
    
    async def _handle_general_search(self, prompt: str) -> str:
        """Handle general search queries."""
        return json.dumps({
            "intent": "search",
            "confidence": 0.7,
            "search_query": prompt,
            "expected_results": "Web search results matching the query",
            "notes": "General web search query"
        }, indent=2)
    
    async def parse_command_with_llm(self, user_input: str) -> Dict[str, Any]:
        """Use LLM with adjusted thresholds for TinyLlama."""
        try:
            llm_response = await self.run_llm(user_input)
            
            # Check if response is meaningful before attempting to parse
            if llm_response and len(llm_response.strip()) > 10:
                try:
                    # Check for JSON start
                    if llm_response.strip().startswith('{'):
                        parsed = json.loads(llm_response)
                        result = self._convert_llm_to_command_structure(parsed, user_input)
                        
                        # Boost confidence slightly for successful parsing (TinyLlama adjustment)
                        result["confidence"] = min(result.get("confidence", 0.5) + 0.1, 0.9)
                        return result
                except json.JSONDecodeError:
                    # TinyLlama might not return valid JSON, extract intent from text (TinyLlama fallback)
                    print("[LLM] JSONDecodeError, falling back to text extraction.")
                    return self._extract_intent_from_text(llm_response, user_input)
            
            # If the response was too short or empty, fall through to the final fallback
            print("[LLM] Empty or too short response, using lightweight fallback.")

        except Exception as e:
            # Catch all LLM errors (network, unhandled exceptions)
            print(f"[LLM] TinyLlama processing failed: {e}, using lightweight fallback")
        
        # Use lightweight processing (rule-based parsing) more aggressively
        return await self._fallback_command_parsing(user_input)
    
    def _convert_llm_to_command_structure(self, llm_parsed: Dict, user_input: str) -> Dict[str, Any]:
        """Convert LLM response to command structure. Adapted for simplified LLM output."""
        intent = llm_parsed.get("intent", "search")
        
        # Map LLM intent to action
        action_mapping = {
            "search": "search",
            "product_search": "search", 
            "extract": "extract",
            "navigate": "navigate",
            "click": "interact", # New mapping
            "form": "interact",  # New mapping
            "complex": "search"
        }
        
        primary_action = action_mapping.get(intent, "search")
        search_query = llm_parsed.get("search_query", user_input)
        
        # Use an empty action plan since TinyLlama doesn't generate one
        action_plan = []
        if intent == "navigate":
            action_plan = ["Navigate to target URL"]
        elif intent == "extract":
            action_plan = ["Extract content from URL"]
        
        # Note: If the action is 'click' or 'form', the follow_up_actions would typically be generated 
        # by a more advanced planning agent or a dedicated parsing layer, but for this simplified flow, 
        # we'll keep the plan simple.
        
        return {
            "intent": intent,
            "primary_action": primary_action,
            "parameters": {
                "query": search_query,
                "max_results": 8 if "product_search" in intent else 5
            },
            # We don't have a detailed action_plan from the simplified LLM output, 
            # so we use a fallback or simply pass an empty list.
            "follow_up_actions": llm_parsed.get("action_plan", action_plan), 
            "user_intent_summary": llm_parsed.get("notes", f"Processing: {user_input}"),
            "confidence": llm_parsed.get("confidence", 0.8),
            "original_query": user_input,
            "llm_analysis": llm_parsed
        }
    
    def _extract_intent_from_text(self, llm_text: str, user_input: str) -> Dict[str, Any]:
        """Extract intent from LLM text response."""
        llm_lower = llm_text.lower()
        
        if "search" in llm_lower or "find" in llm_lower:
            intent = "search"
            action = "search"
        elif "extract" in llm_lower or "content" in llm_lower:
            intent = "extract"
            action = "extract"
        elif "navigate" in llm_lower or "visit" in llm_lower:
            intent = "navigate" 
            action = "navigate"
        elif "click" in llm_lower or "form" in llm_lower or "input" in llm_lower:
            intent = "interact"
            action = "interact"
        else:
            intent = "search"
            action = "search"
        
        return {
            "intent": intent,
            "primary_action": action,
            "parameters": {
                "query": user_input,
                "max_results": 5
            },
            "follow_up_actions": [],
            "user_intent_summary": f"LLM analysis: {user_input}",
            "confidence": 0.6,
            "original_query": user_input,
            "llm_response": llm_text[:200] + "..." if len(llm_text) > 200 else llm_text
        }
    
    async def _fallback_command_parsing(self, user_input: str) -> Dict[str, Any]:
        """Final fallback command parsing."""
        return {
            "intent": "general_search",
            "primary_action": "search", 
            "parameters": {
                "query": user_input,
                "max_results": 5
            },
            "follow_up_actions": [],
            "user_intent_summary": f"Fallback processing: {user_input}",
            "confidence": 0.5,
            "original_query": user_input
        }

# Global LLM adapter instance
llm_adapter = LLMAdapter()