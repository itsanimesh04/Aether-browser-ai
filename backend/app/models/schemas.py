"""Pydantic models for API request/response schemas."""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime

class TaskRequest(BaseModel):
    """Request model for creating a new task."""
    instruction: str
    
class TaskResponse(BaseModel):
    """Response model for task creation."""
    task_id: str
    status: str
    message: str

class TaskResult(BaseModel):
    """Model for structured task results."""
    task_id: str
    status: str
    problem_summary: str
    architecture_sketch: str
    file_tree_proposed: str
    step_by_step_backend_plan: List[str]
    commands_to_run: List[str]
    notes: str
    execution_result: Optional[Dict[str, Any]] = None
    created_at: datetime
    completed_at: Optional[datetime] = None

class ExecuteRequest(BaseModel):
    """Request model for browser automation."""
    task_id: str
    action: str  # e.g., "search", "click", "extract"
    parameters: Dict[str, Any]

class ExecuteResponse(BaseModel):
    """Response model for browser automation execution."""
    task_id: str
    status: str
    result: Dict[str, Any]

class IntelligentTaskRequest(BaseModel):
    """Request model for intelligent tasks."""
    command: str
    images: Optional[List[str]] = None  # base64 or file paths

class IntelligentTaskResponse(BaseModel):
    """Response model for intelligent task execution."""
    status: str
    command: str
    result: Dict[str, Any]

class HealthResponse(BaseModel):
    """Health check response model."""
    status: str
    version: str
    timestamp: datetime
