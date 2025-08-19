"""
Pydantic models for data validation and API schemas
"""
from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, Field

class CategoryBase(BaseModel):
    name: str = Field(..., max_length=100)
    color: str = Field(default="#2196F3", regex=r"^#[0-9A-Fa-f]{6}$")

class CategoryCreate(CategoryBase):
    pass

class Category(CategoryBase):
    id: int
    
    class Config:
        from_attributes = True

class TagBase(BaseModel):
    name: str = Field(..., max_length=50)
    color: str = Field(default="#9C27B0", regex=r"^#[0-9A-Fa-f]{6}$")

class TagCreate(TagBase):
    pass

class Tag(TagBase):
    id: int
    
    class Config:
        from_attributes = True

class SubTaskBase(BaseModel):
    title: str = Field(..., max_length=200)
    completed: bool = False

class SubTaskCreate(SubTaskBase):
    pass

class SubTaskUpdate(BaseModel):
    title: Optional[str] = None
    completed: Optional[bool] = None

class SubTask(SubTaskBase):
    id: int
    completed_at: Optional[datetime] = None
    task_id: int
    
    class Config:
        from_attributes = True

class TaskBase(BaseModel):
    title: str = Field(..., max_length=200)
    description: Optional[str] = None
    target_date: Optional[date] = None
    priority: str = Field(default="medium", regex=r"^(low|medium|high)$")
    duration: str = Field(default="short", regex=r"^(short|medium|long)$")
    notes: Optional[str] = None

class TaskCreate(TaskBase):
    category_id: Optional[int] = None
    tag_ids: List[int] = Field(default_factory=list)

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    target_date: Optional[date] = None
    completed: Optional[bool] = None
    priority: Optional[str] = Field(None, regex=r"^(low|medium|high)$")
    duration: Optional[str] = Field(None, regex=r"^(short|medium|long)$")
    notes: Optional[str] = None
    category_id: Optional[int] = None

class Task(TaskBase):
    id: int
    created_at: datetime
    completed: bool = False
    completed_at: Optional[datetime] = None
    category: Optional[Category] = None
    subtasks: List[SubTask] = Field(default_factory=list)
    tags: List[Tag] = Field(default_factory=list)
    
    class Config:
        from_attributes = True

class ReminderBase(BaseModel):
    reminder_time: datetime

class ReminderCreate(ReminderBase):
    task_id: int

class Reminder(ReminderBase):
    id: int
    task_id: int
    sent: bool = False
    created_at: datetime
    
    class Config:
        from_attributes = True

class TaskFilter(BaseModel):
    """Filter options for task queries"""
    category_id: Optional[int] = None
    tag_ids: List[int] = Field(default_factory=list)
    completed: Optional[bool] = None
    priority: Optional[str] = None
    duration: Optional[str] = None
    search_text: Optional[str] = None
    date_from: Optional[date] = None
    date_to: Optional[date] = None

class TaskStats(BaseModel):
    """Statistics for tasks"""
    total_tasks: int
    completed_tasks: int
    pending_tasks: int
    overdue_tasks: int
    completion_rate: float
    category_stats: dict
    priority_stats: dict
    duration_stats: dict