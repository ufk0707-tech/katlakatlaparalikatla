"""
Repository layer for CRUD operations
"""
from datetime import datetime, date
from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, desc, asc, func

from .database import db_manager, Task, SubTask, Category, Tag, TaskTag, Reminder
from .models import TaskCreate, TaskUpdate, TaskFilter, TaskStats, SubTaskCreate, SubTaskUpdate

class TaskRepository:
    def __init__(self):
        self.db_manager = db_manager
    
    def create_task(self, task_data: TaskCreate) -> Task:
        """Create a new task"""
        session = self.db_manager.get_session()
        try:
            # Create task
            task = Task(
                title=task_data.title,
                description=task_data.description,
                target_date=task_data.target_date,
                priority=task_data.priority,
                duration=task_data.duration,
                notes=task_data.notes,
                category_id=task_data.category_id
            )
            session.add(task)
            session.flush()  # Get the task ID
            
            # Add tags
            if task_data.tag_ids:
                for tag_id in task_data.tag_ids:
                    task_tag = TaskTag(task_id=task.id, tag_id=tag_id)
                    session.add(task_tag)
            
            session.commit()
            session.refresh(task)
            return task
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_task(self, task_id: int) -> Optional[Task]:
        """Get a task by ID with all relationships"""
        session = self.db_manager.get_session()
        try:
            task = session.query(Task).options(
                joinedload(Task.category),
                joinedload(Task.subtasks),
                joinedload(Task.tags)
            ).filter(Task.id == task_id).first()
            return task
        finally:
            session.close()
    
    def get_tasks(self, filters: Optional[TaskFilter] = None, limit: int = 100, offset: int = 0) -> List[Task]:
        """Get tasks with optional filtering"""
        session = self.db_manager.get_session()
        try:
            query = session.query(Task).options(
                joinedload(Task.category),
                joinedload(Task.subtasks),
                joinedload(Task.tags)
            )
            
            if filters:
                if filters.category_id is not None:
                    query = query.filter(Task.category_id == filters.category_id)
                
                if filters.completed is not None:
                    query = query.filter(Task.completed == filters.completed)
                
                if filters.priority:
                    query = query.filter(Task.priority == filters.priority)
                
                if filters.duration:
                    query = query.filter(Task.duration == filters.duration)
                
                if filters.search_text:
                    search_term = f"%{filters.search_text}%"
                    query = query.filter(
                        or_(
                            Task.title.ilike(search_term),
                            Task.description.ilike(search_term),
                            Task.notes.ilike(search_term)
                        )
                    )
                
                if filters.date_from:
                    query = query.filter(Task.target_date >= filters.date_from)
                
                if filters.date_to:
                    query = query.filter(Task.target_date <= filters.date_to)
                
                if filters.tag_ids:
                    query = query.join(TaskTag).filter(TaskTag.tag_id.in_(filters.tag_ids))
            
            return query.order_by(desc(Task.created_at)).offset(offset).limit(limit).all()
        finally:
            session.close()
    
    def update_task(self, task_id: int, task_data: TaskUpdate) -> Optional[Task]:
        """Update a task"""
        session = self.db_manager.get_session()
        try:
            task = session.query(Task).filter(Task.id == task_id).first()
            if not task:
                return None
            
            update_data = task_data.dict(exclude_unset=True)
            
            # Handle completion status
            if 'completed' in update_data:
                if update_data['completed'] and not task.completed:
                    task.completed_at = datetime.utcnow()
                elif not update_data['completed'] and task.completed:
                    task.completed_at = None
            
            for field, value in update_data.items():
                setattr(task, field, value)
            
            session.commit()
            session.refresh(task)
            return task
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def delete_task(self, task_id: int) -> bool:
        """Delete a task"""
        session = self.db_manager.get_session()
        try:
            task = session.query(Task).filter(Task.id == task_id).first()
            if not task:
                return False
            
            session.delete(task)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_overdue_tasks(self) -> List[Task]:
        """Get tasks that are overdue"""
        session = self.db_manager.get_session()
        try:
            today = date.today()
            return session.query(Task).filter(
                and_(
                    Task.target_date < today,
                    Task.completed == False
                )
            ).all()
        finally:
            session.close()
    
    def get_task_stats(self, date_from: Optional[date] = None, date_to: Optional[date] = None) -> TaskStats:
        """Get task statistics"""
        session = self.db_manager.get_session()
        try:
            query = session.query(Task)
            
            if date_from:
                query = query.filter(Task.created_at >= datetime.combine(date_from, datetime.min.time()))
            if date_to:
                query = query.filter(Task.created_at <= datetime.combine(date_to, datetime.max.time()))
            
            tasks = query.all()
            total_tasks = len(tasks)
            completed_tasks = len([t for t in tasks if t.completed])
            pending_tasks = total_tasks - completed_tasks
            
            today = date.today()
            overdue_tasks = len([t for t in tasks if t.target_date and t.target_date < today and not t.completed])
            
            completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
            
            # Category stats
            category_stats = {}
            for task in tasks:
                cat_name = task.category.name if task.category else "Kategorisiz"
                if cat_name not in category_stats:
                    category_stats[cat_name] = {"total": 0, "completed": 0}
                category_stats[cat_name]["total"] += 1
                if task.completed:
                    category_stats[cat_name]["completed"] += 1
            
            # Priority stats
            priority_stats = {"low": 0, "medium": 0, "high": 0}
            for task in tasks:
                priority_stats[task.priority] += 1
            
            # Duration stats
            duration_stats = {"short": 0, "medium": 0, "long": 0}
            for task in tasks:
                duration_stats[task.duration] += 1
            
            return TaskStats(
                total_tasks=total_tasks,
                completed_tasks=completed_tasks,
                pending_tasks=pending_tasks,
                overdue_tasks=overdue_tasks,
                completion_rate=completion_rate,
                category_stats=category_stats,
                priority_stats=priority_stats,
                duration_stats=duration_stats
            )
        finally:
            session.close()

class SubTaskRepository:
    def __init__(self):
        self.db_manager = db_manager
    
    def create_subtask(self, task_id: int, subtask_data: SubTaskCreate) -> SubTask:
        """Create a new subtask"""
        session = self.db_manager.get_session()
        try:
            subtask = SubTask(
                title=subtask_data.title,
                task_id=task_id
            )
            session.add(subtask)
            session.commit()
            session.refresh(subtask)
            return subtask
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def update_subtask(self, subtask_id: int, subtask_data: SubTaskUpdate) -> Optional[SubTask]:
        """Update a subtask"""
        session = self.db_manager.get_session()
        try:
            subtask = session.query(SubTask).filter(SubTask.id == subtask_id).first()
            if not subtask:
                return None
            
            update_data = subtask_data.dict(exclude_unset=True)
            
            # Handle completion status
            if 'completed' in update_data:
                if update_data['completed'] and not subtask.completed:
                    subtask.completed_at = datetime.utcnow()
                elif not update_data['completed'] and subtask.completed:
                    subtask.completed_at = None
            
            for field, value in update_data.items():
                setattr(subtask, field, value)
            
            session.commit()
            session.refresh(subtask)
            return subtask
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def delete_subtask(self, subtask_id: int) -> bool:
        """Delete a subtask"""
        session = self.db_manager.get_session()
        try:
            subtask = session.query(SubTask).filter(SubTask.id == subtask_id).first()
            if not subtask:
                return False
            
            session.delete(subtask)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

class CategoryRepository:
    def __init__(self):
        self.db_manager = db_manager
    
    def get_all_categories(self) -> List[Category]:
        """Get all categories"""
        session = self.db_manager.get_session()
        try:
            return session.query(Category).order_by(Category.name).all()
        finally:
            session.close()

class TagRepository:
    def __init__(self):
        self.db_manager = db_manager
    
    def get_all_tags(self) -> List[Tag]:
        """Get all tags"""
        session = self.db_manager.get_session()
        try:
            return session.query(Tag).order_by(Tag.name).all()
        finally:
            session.close()

# Repository instances
task_repo = TaskRepository()
subtask_repo = SubTaskRepository()
category_repo = CategoryRepository()
tag_repo = TagRepository()