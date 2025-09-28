"""Task management service with SQLite storage."""
import sqlite3
import json
import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from app.config import settings
from app.models.schemas import TaskResult

class TaskService:
    """Service for managing tasks and results."""
    
    def __init__(self):
        self.db_path = settings.DATABASE_PATH
        self._init_database()
    
    def _init_database(self):
        """Initialize SQLite database with tasks table."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                task_id TEXT PRIMARY KEY,
                status TEXT NOT NULL,
                problem_summary TEXT,
                architecture_sketch TEXT,
                file_tree_proposed TEXT,
                step_by_step_backend_plan TEXT,
                commands_to_run TEXT,
                notes TEXT,
                execution_result TEXT,
                created_at TIMESTAMP,
                completed_at TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def create_task(self, instruction: str) -> str:
        """Create a new task and return task ID."""
        task_id = str(uuid.uuid4())
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO tasks (task_id, status, problem_summary, created_at)
            VALUES (?, ?, ?, ?)
        ''', (task_id, "processing", f"Processing instruction: {instruction}", datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
        
        return task_id
    
    def update_task_result(self, task_id: str, result: Dict[str, Any]):
        """Update task with LLM processing results."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE tasks SET
                status = ?,
                problem_summary = ?,
                architecture_sketch = ?,
                file_tree_proposed = ?,
                step_by_step_backend_plan = ?,
                commands_to_run = ?,
                notes = ?,
                completed_at = ?
            WHERE task_id = ?
        ''', (
            "completed",
            result.get("problem_summary", ""),
            result.get("architecture_sketch", ""),
            result.get("file_tree_proposed", ""),
            json.dumps(result.get("step_by_step_backend_plan", [])),
            json.dumps(result.get("commands_to_run", [])),
            result.get("notes", ""),
            datetime.now().isoformat(),
            task_id
        ))
        
        conn.commit()
        conn.close()
    
    def update_execution_result(self, task_id: str, execution_result: Dict[str, Any]):
        """Update task with browser execution results."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE tasks SET execution_result = ? WHERE task_id = ?
        ''', (json.dumps(execution_result), task_id))
        
        conn.commit()
        conn.close()
    
    def get_task_result(self, task_id: str) -> Optional[TaskResult]:
        """Get task result by ID."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM tasks WHERE task_id = ?', (task_id,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        # Parse JSON fields safely
        try:
            step_by_step_plan = json.loads(row[5]) if row[5] else []
        except:
            step_by_step_plan = []
        
        try:
            commands_to_run = json.loads(row[6]) if row[6] else []
        except:
            commands_to_run = []
        
        try:
            execution_result = json.loads(row[8]) if row[8] else None
        except:
            execution_result = None
        
        return TaskResult(
            task_id=row[0],
            status=row[1],
            problem_summary=row[2] or "",
            architecture_sketch=row[3] or "",
            file_tree_proposed=row[4] or "",
            step_by_step_backend_plan=step_by_step_plan,
            commands_to_run=commands_to_run,
            notes=row[7] or "",
            execution_result=execution_result,
            created_at=datetime.fromisoformat(row[9]) if row[9] else datetime.now(),
            completed_at=datetime.fromisoformat(row[10]) if row[10] else None
        )

# Global task service instance
task_service = TaskService()