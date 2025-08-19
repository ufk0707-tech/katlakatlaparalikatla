"""
Supabase synchronization service
"""
from typing import List, Dict, Any, Optional
import json
from datetime import datetime

from ..core.settings import settings
from ..core.models import Task, TaskCreate, TaskUpdate

# Try to import Supabase, handle gracefully if not available
try:
    from supabase import create_client, Client
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False

class SupabaseService:
    """Service for syncing data with Supabase"""
    
    def __init__(self):
        self.client: Optional[Client] = None
        self.enabled = settings.has_supabase_config and SUPABASE_AVAILABLE
        
        if self.enabled:
            try:
                self.client = create_client(settings.supabase_url, settings.supabase_key)
                print("Supabase client initialized successfully")
            except Exception as e:
                print(f"Supabase initialization error: {e}")
                self.enabled = False
    
    def is_enabled(self) -> bool:
        """Check if Supabase sync is enabled"""
        return self.enabled and self.client is not None
    
    def sync_tasks_to_cloud(self, tasks: List[Task]) -> bool:
        """Sync local tasks to Supabase"""
        if not self.is_enabled():
            print("Supabase sync disabled - working offline")
            return False
        
        try:
            # Convert tasks to dict format for Supabase
            tasks_data = []
            for task in tasks:
                task_dict = {
                    "id": task.id,
                    "title": task.title,
                    "description": task.description,
                    "created_at": task.created_at.isoformat() if task.created_at else None,
                    "target_date": task.target_date.isoformat() if task.target_date else None,
                    "completed": task.completed,
                    "completed_at": task.completed_at.isoformat() if task.completed_at else None,
                    "priority": task.priority,
                    "duration": task.duration,
                    "notes": task.notes,
                    "category_id": task.category_id,
                    "updated_at": datetime.utcnow().isoformat()
                }
                tasks_data.append(task_dict)
            
            # Upsert tasks to Supabase
            result = self.client.table('tasks').upsert(tasks_data).execute()
            print(f"Synced {len(tasks_data)} tasks to Supabase")
            return True
            
        except Exception as e:
            print(f"Supabase sync error: {e}")
            return False
    
    def sync_tasks_from_cloud(self) -> List[Dict[str, Any]]:
        """Sync tasks from Supabase to local"""
        if not self.is_enabled():
            return []
        
        try:
            result = self.client.table('tasks').select('*').execute()
            print(f"Downloaded {len(result.data)} tasks from Supabase")
            return result.data
        except Exception as e:
            print(f"Supabase download error: {e}")
            return []
    
    def create_tables_if_not_exist(self):
        """Create Supabase tables if they don't exist (requires admin access)"""
        if not self.is_enabled():
            return False
        
        # This would typically be done through Supabase dashboard
        # or with admin credentials. For now, we assume tables exist.
        print("Supabase tables should be created manually through dashboard")
        return True
    
    def backup_to_cloud(self, data: Dict[str, Any]) -> bool:
        """Create a backup of all data"""
        if not self.is_enabled():
            return False
        
        try:
            backup_data = {
                "backup_date": datetime.utcnow().isoformat(),
                "data": data
            }
            
            result = self.client.table('backups').insert(backup_data).execute()
            print("Backup created successfully")
            return True
        except Exception as e:
            print(f"Backup error: {e}")
            return False

class FirebaseService:
    """Service for syncing data with Firebase (alternative to Supabase)"""
    
    def __init__(self):
        self.enabled = settings.has_firebase_config
        self.db = None
        
        if self.enabled:
            try:
                import firebase_admin
                from firebase_admin import credentials, firestore
                
                if not firebase_admin._apps:
                    cred = credentials.Certificate(settings.firebase_credentials_path)
                    firebase_admin.initialize_app(cred)
                
                self.db = firestore.client()
                print("Firebase client initialized successfully")
            except Exception as e:
                print(f"Firebase initialization error: {e}")
                self.enabled = False
    
    def is_enabled(self) -> bool:
        """Check if Firebase sync is enabled"""
        return self.enabled and self.db is not None
    
    def sync_tasks_to_cloud(self, tasks: List[Task]) -> bool:
        """Sync local tasks to Firebase"""
        if not self.is_enabled():
            return False
        
        try:
            batch = self.db.batch()
            
            for task in tasks:
                task_ref = self.db.collection('tasks').document(str(task.id))
                task_dict = {
                    "title": task.title,
                    "description": task.description,
                    "created_at": task.created_at,
                    "target_date": task.target_date,
                    "completed": task.completed,
                    "completed_at": task.completed_at,
                    "priority": task.priority,
                    "duration": task.duration,
                    "notes": task.notes,
                    "category_id": task.category_id,
                    "updated_at": datetime.utcnow()
                }
                batch.set(task_ref, task_dict)
            
            batch.commit()
            print(f"Synced {len(tasks)} tasks to Firebase")
            return True
        except Exception as e:
            print(f"Firebase sync error: {e}")
            return False

# Global service instances
supabase_service = SupabaseService()
firebase_service = FirebaseService()