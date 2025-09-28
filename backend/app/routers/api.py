"""API routes for the Web Navigator AI Agent."""
import json
import logging
from typing import List, Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from datetime import datetime
import aiohttp
import asyncio

from app.models.schemas import (
    TaskRequest,
    TaskResponse,
    TaskResult,
    ExecuteRequest,
    HealthResponse,
    ExecuteResponse,
    IntelligentTaskResponse
)
from app.services.llm_adapter import llm_adapter
from app.services.browser_service import browser_service
from app.services.task_service import task_service
from app.utils.image_processor import image_processor
from app.config import settings

router = APIRouter(prefix="/api/v1")

# Setup logger
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="ok",
        version=settings.VERSION,
        timestamp=datetime.now()
    )


@router.get("/health/local", response_model=dict)
async def health_check_local():
    """Check health of all local components."""
    health_status = {
        "timestamp": datetime.now().isoformat(),
        "overall_status": "healthy",
        "components": {}
    }

    # Check browser service
    try:
        browser_health = await browser_service.health_check()
        health_status["components"]["browser"] = browser_health
    except Exception as e:
        logger.exception("Browser health check failed")
        health_status["components"]["browser"] = {"status": "error", "message": str(e)}
        health_status["overall_status"] = "degraded"

    # Check Ollama LLM
    try:
        session = await llm_adapter.get_session()
        async with session.get(
            f"{llm_adapter.ollama_url}/api/tags", 
            timeout=aiohttp.ClientTimeout(total=10)
        ) as response:
            if response.status == 200:
                models = await response.json()
                health_status["components"]["ollama"] = {
                    "status": "healthy",
                    "available_models": [m["name"] for m in models.get("models", [])],
                    "current_model": llm_adapter.model
                }
            else:
                health_status["components"]["ollama"] = {"status": "error", "message": f"HTTP {response.status}"}
    except Exception as e:
        logger.exception("Ollama health check failed")
        health_status["components"]["ollama"] = {"status": "error", "message": str(e)}
        health_status["overall_status"] = "degraded"

    return health_status


async def async_process_images(image_data: List[bytes]) -> List[dict]:
    """Run image processing in background executor to avoid blocking event loop."""
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, image_processor.process_multiple_images, image_data)


@router.post("/task", response_model=TaskResponse)
async def create_task(
    instruction: str = Form(...),
    images: List[UploadFile] = File(default=[])
):
    """Create a new task with instruction and optional images."""
    try:
        # Create task record
        task_id = task_service.create_task(instruction)

        # Process images if provided
        image_data = []
        if images:
            for image in images:
                content = await image.read()
                image_data.append(content)

        # Async image analysis
        image_analysis = await async_process_images(image_data) if image_data else []

        # Create comprehensive prompt for LLM
        prompt = create_analysis_prompt(instruction, image_analysis)

        # Get LLM analysis
        llm_response = await llm_adapter.run_llm(prompt)

        # Parse LLM response (expect JSON)
        try:
            result = json.loads(llm_response)
        except json.JSONDecodeError:
            result = {
                "problem_summary": f"Analysis of instruction: {instruction}",
                "architecture_sketch": "FastAPI + Playwright + LLM integration",
                "file_tree_proposed": "Standard web automation project structure",
                "step_by_step_backend_plan": ["Parse instruction", "Plan automation", "Execute tasks"],
                "commands_to_run": ["uvicorn app.main:app --reload"],
                "notes": llm_response
            }

        # Update task with results
        task_service.update_task_result(task_id, result)

        return TaskResponse(
            task_id=task_id,
            status="completed",
            message="Task created and processed successfully"
        )

    except Exception as e:
        logger.exception("Task creation failed")
        raise HTTPException(status_code=500, detail=f"Task creation failed: {str(e)}")


@router.post("/execute", response_model=ExecuteResponse)
async def execute_task(request: ExecuteRequest):
    """Execute browser automation for a task."""
    try:
        # Execute browser action
        result = await browser_service.execute_action(request.action, request.parameters)

        # Update task with execution result
        task_service.update_execution_result(request.task_id, result)

        return ExecuteResponse(
            task_id=request.task_id,
            status="executed",
            result=result
        )

    except Exception as e:
        logger.exception("Execution failed")
        raise HTTPException(status_code=500, detail=f"Execution failed: {str(e)}")


@router.get("/result/{task_id}", response_model=TaskResult)
async def get_task_result(task_id: str):
    """Get task result by ID."""
    result = task_service.get_task_result(task_id)
    if not result:
        raise HTTPException(status_code=404, detail="Task not found")
    return result


def create_analysis_prompt(instruction: str, image_analysis: List[dict]) -> str:
    """Create a comprehensive prompt for LLM analysis."""
    prompt = f"""
    Analyze the following web automation task and provide a structured response in JSON format:

    USER INSTRUCTION: {instruction}

    IMAGE ANALYSIS:
    {json.dumps(image_analysis, indent=2) if image_analysis else "No images provided"}

    Please provide a JSON response with these fields:
    - problem_summary: Brief summary of what needs to be done
    - architecture_sketch: High-level technical approach
    - file_tree_proposed: Suggested project structure
    - step_by_step_backend_plan: Array of implementation steps
    - commands_to_run: Array of shell commands needed
    - notes: Any assumptions or limitations

    Focus on web browser automation tasks like searching, clicking, extracting data, etc.
    """
    return prompt


@router.post("/intelligent-task", response_model=IntelligentTaskResponse)
async def execute_intelligent_task(
    command: str = Form(...),
    images: List[UploadFile] = File(default=[])
):
    """Execute intelligent task from natural language command."""
    try:
        from app.services.task_executor import task_executor

        # Process images if provided
        image_context = ""
        if images:
            image_data = []
            for image in images:
                content = await image.read()
                image_data.append(content)

            image_analysis = await async_process_images(image_data)
            image_context = f"\nImage context: {image_analysis}"

        # Execute the intelligent task
        full_command = command + image_context
        result = await task_executor.execute_intelligent_task(full_command)

        return IntelligentTaskResponse(
            status="success",
            command=command,
            result=result
        )

    except Exception as e:
        logger.exception("Intelligent task failed")
        raise HTTPException(status_code=500, detail=f"Intelligent task failed: {str(e)}")
