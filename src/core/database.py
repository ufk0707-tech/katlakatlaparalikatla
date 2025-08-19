"""
Database models using SQLAlchemy for task management
"""
from datetime import datetime, date
from typing import Optional, List
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Date, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from platformdirs import user_data_dir
import os

Base = declarative_base()

class Category(Base):
    __tablename__ = 'categories'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    color = Column(String(7), default="#2196F3")  # hex color
    
    # Relationships
    tasks = relationship("Task", back_populates="category")

class Tag(Base):
    __tablename__ = 'tags'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False, unique=True)
    color = Column(String(7), default="#9C27B0")  # hex color

class TaskTag(Base):
    __tablename__ = 'task_tags'
    
    task_id = Column(Integer, ForeignKey('tasks.id'), primary_key=True)
    tag_id = Column(Integer, ForeignKey('tags.id'), primary_key=True)

class Task(Base):
    __tablename__ = 'tasks'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    target_date = Column(Date)
    completed = Column(Boolean, default=False)
    completed_at = Column(DateTime)
    priority = Column(String(20), default="medium")  # low, medium, high
    duration = Column(String(20), default="short")  # short, medium, long
    notes = Column(Text)
    
    # Foreign keys
    category_id = Column(Integer, ForeignKey('categories.id'))
    
    # Relationships
    category = relationship("Category", back_populates="tasks")
    subtasks = relationship("SubTask", back_populates="task", cascade="all, delete-orphan")
    tags = relationship("Tag", secondary="task_tags")

class SubTask(Base):
    __tablename__ = 'subtasks'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    completed = Column(Boolean, default=False)
    completed_at = Column(DateTime)
    task_id = Column(Integer, ForeignKey('tasks.id'), nullable=False)
    
    # Relationships
    task = relationship("Task", back_populates="subtasks")

class Reminder(Base):
    __tablename__ = 'reminders'
    
    id = Column(Integer, primary_key=True)
    task_id = Column(Integer, ForeignKey('tasks.id'), nullable=False)
    reminder_time = Column(DateTime, nullable=False)
    sent = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class DatabaseManager:
    def __init__(self):
        # Use platformdirs for cross-platform data directory
        data_dir = user_data_dir("TaskManager", "TaskManagerApp")
        os.makedirs(data_dir, exist_ok=True)
        
        db_path = os.path.join(data_dir, "app.db")
        self.engine = create_engine(f"sqlite:///{db_path}")
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        
        # Create tables
        Base.metadata.create_all(bind=self.engine)
        
        # Initialize default data
        self._init_default_data()
    
    def get_session(self):
        return self.SessionLocal()
    
    def _init_default_data(self):
        """Initialize default categories and tags if they don't exist"""
        session = self.get_session()
        try:
            # Check if categories exist
            if session.query(Category).count() == 0:
                default_categories = [
                    Category(name="İş", color="#2196F3"),
                    Category(name="Aile", color="#4CAF50"),
                    Category(name="Sağlık", color="#FF9800"),
                    Category(name="Eğitim", color="#9C27B0")
                ]
                session.add_all(default_categories)
            
            # Check if tags exist
            if session.query(Tag).count() == 0:
                default_tags = [
                    Tag(name="öncelikli", color="#F44336"),
                    Tag(name="acil", color="#FF5722"),
                    Tag(name="kişisel", color="#607D8B")
                ]
                session.add_all(default_tags)
            
            session.commit()
        except Exception as e:
            session.rollback()
            print(f"Error initializing default data: {e}")
        finally:
            session.close()

# Global database manager instance
db_manager = DatabaseManager()