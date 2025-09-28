# """Enhanced task executor for handling complex multi-step commands."""
# import asyncio
# from typing import Dict, Any
# from app.services.browser_service import browser_service
# from app.services.command_parser import command_parser

# class TaskExecutor:
#     """Execute complex tasks from natural language commands."""
    
#     async def execute_intelligent_task(self, user_input: str) -> Dict[str, Any]:
#         """Execute complete task from natural language."""
        
#         try:
#             print(f"Starting task execution for: {user_input}")
            
#             # Parse the command
#             parsed_command = await command_parser.parse_command(user_input)
#             print(f"Parsed command structure: {parsed_command}")
            
#             # Create results structure
#             results = {
#                 "original_command": user_input,
#                 "parsed_intent": parsed_command,
#                 "execution_results": [],
#                 "status": "processing",
#                 "summary": parsed_command.get('user_intent_summary', f"Processing: {user_input}")
#             }
            
#             # Safely get primary action and parameters
#             primary_action = parsed_command.get('primary_action', 'search')
#             parameters = parsed_command.get('parameters', {})
            
#             # Ensure parameters has required fields
#             if not parameters:
#                 parameters = {
#                     "query": user_input,
#                     "max_results": 5
#                 }
            
#             # Make sure query exists for search actions
#             if primary_action == 'search' and 'query' not in parameters:
#                 parameters['query'] = user_input
                
#             if primary_action == 'search' and 'max_results' not in parameters:
#                 parameters['max_results'] = 5
            
#             print(f"Executing action: {primary_action}")
#             print(f"Parameters: {parameters}")
            
#             # Execute the primary action
#             if primary_action == 'search':
#                 print("Starting browser search...")
#                 search_result = await browser_service.execute_action('search', parameters)
#                 results["execution_results"].append(search_result)
#                 print(f"Search completed with status: {search_result.get('status', 'unknown')}")
                
#             elif primary_action == 'extract':
#                 print("Starting content extraction...")
#                 extract_result = await browser_service.execute_action('extract', parameters)
#                 results["execution_results"].append(extract_result)
#                 print(f"Extraction completed with status: {extract_result.get('status', 'unknown')}")
            
#             else:
#                 print(f"Unknown action: {primary_action}, defaulting to search")
#                 search_result = await browser_service.execute_action('search', {
#                     'query': user_input,
#                     'max_results': 5
#                 })
#                 results["execution_results"].append(search_result)
            
#             # Execute follow-up actions if any
#             follow_up_actions = parsed_command.get('follow_up_actions', [])
#             for action in follow_up_actions:
#                 try:
#                     action_type = action.get('action', 'search')
#                     action_params = action.get('parameters', {})
                    
#                     print(f"Executing follow-up action: {action_type}")
#                     follow_result = await browser_service.execute_action(action_type, action_params)
#                     results["execution_results"].append(follow_result)
                    
#                 except Exception as e:
#                     print(f"Follow-up action failed: {e}")
#                     results["execution_results"].append({
#                         "action": action_type,
#                         "status": "error",
#                         "message": str(e)
#                     })
            
#             # Update final status
#             if results["execution_results"]:
#                 # Check if any results were successful
#                 successful_results = [r for r in results["execution_results"] if r.get('status') == 'success']
#                 if successful_results:
#                     results["status"] = "success"
#                     results["total_results"] = len(successful_results)
#                 else:
#                     results["status"] = "partial_success"
#             else:
#                 results["status"] = "no_results"
            
#             print(f"Task completed with status: {results['status']}")
#             return results
            
#         except Exception as e:
#             print(f"Exception in task execution: {e}")
#             import traceback
#             print("Full traceback:")
#             traceback.print_exc()
            
#             return {
#                 "original_command": user_input,
#                 "error": f"Task execution failed: {str(e)}",
#                 "error_type": type(e).__name__,
#                 "status": "error",
#                 "summary": f"Failed to process: {user_input}"
#             }
#         finally:
#             # Always cleanup browser
#             try:
#                 await browser_service.close_browser()
#                 print("Browser cleanup completed")
#             except Exception as cleanup_error:
#                 print(f"Browser cleanup warning: {cleanup_error}")

# # Global task executor instance
# task_executor = TaskExecutor()

# app/services/task_executor.py
"""Enhanced task executor with local LLM integration."""
import asyncio
from typing import Dict, Any
from app.services.browser_service import browser_service
from app.services.command_parser import command_parser
from app.services.llm_adapter import llm_adapter

class TaskExecutor:
    """Execute complex tasks using local LLM and browser automation."""
    
    async def execute_intelligent_task(self, user_input: str) -> Dict[str, Any]:
        """Execute complete task with local LLM assistance."""
        
        try:
            print(f"[EXECUTOR] Starting task execution for: {user_input}")
            
            # Parse command using enhanced parser with LLM
            parsed_command = await command_parser.parse_command(user_input)
            parsed_command = await command_parser.validate_command(parsed_command)
            
            print(f"[EXECUTOR] Parsed command: {parsed_command.get('intent')} with confidence {parsed_command.get('confidence')}")
            
            # Create results structure
            results = {
                "original_command": user_input,
                "parsed_intent": parsed_command,
                "execution_results": [],
                "status": "processing",
                "summary": parsed_command.get('user_intent_summary', f"Processing: {user_input}"),
                "local_processing": True,  # Flag to indicate local processing
                "llm_used": parsed_command.get("confidence", 0) > 0.6
            }
            
            # Execute primary action
            primary_action = parsed_command.get('primary_action', 'search')
            parameters = parsed_command.get('parameters', {})
            
            print(f"[EXECUTOR] Executing primary action: {primary_action}")
            
            if primary_action == 'search':
                search_result = await browser_service.execute_action('search', parameters)
                results["execution_results"].append(search_result)
                print(f"[EXECUTOR] Search completed with {len(search_result.get('results', []))} results")
                
            elif primary_action == 'extract':
                extract_result = await browser_service.execute_action('extract', parameters)
                results["execution_results"].append(extract_result)
                print(f"[EXECUTOR] Extraction completed")
                
            elif primary_action == 'navigate':
                nav_result = await browser_service.execute_action('navigate', parameters)
                results["execution_results"].append(nav_result)
                print(f"[EXECUTOR] Navigation completed")
            
            # Execute follow-up actions
            follow_up_actions = parsed_command.get('follow_up_actions', [])
            for action in follow_up_actions:
                try:
                    action_type = action.get('action', 'search')
                    action_params = action.get('parameters', {})
                    
                    print(f"[EXECUTOR] Executing follow-up: {action_type}")
                    follow_result = await browser_service.execute_action(action_type, action_params)
                    results["execution_results"].append(follow_result)
                    
                except Exception as e:
                    print(f"[EXECUTOR] Follow-up action failed: {e}")
                    results["execution_results"].append({
                        "action": action_type,
                        "status": "error",
                        "message": str(e)
                    })
            
            # Determine final status
            successful_results = [r for r in results["execution_results"] if r.get('status') == 'success']
            if successful_results:
                results["status"] = "success"
                results["total_results"] = len(successful_results)
            else:
                results["status"] = "partial_success" if results["execution_results"] else "no_results"
            
            print(f"[EXECUTOR] Task completed with status: {results['status']}")
            return results
            
        except Exception as e:
            print(f"[EXECUTOR] Task execution failed: {e}")
            import traceback
            traceback.print_exc()
            
            return {
                "original_command": user_input,
                "error": f"Task execution failed: {str(e)}",
                "error_type": type(e).__name__,
                "status": "error",
                "summary": f"Failed to process: {user_input}",
                "local_processing": True
            }
        finally:
            # Cleanup
            try:
                await browser_service.close_browser()
                await llm_adapter.close_session()
            except Exception as cleanup_error:
                print(f"[EXECUTOR] Cleanup warning: {cleanup_error}")