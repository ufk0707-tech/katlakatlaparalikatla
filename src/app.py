"""
Main application class
"""
import os
from kivy.lang import Builder
from kivy.clock import Clock
from kivymd.app import MDApp
from kivymd.uix.screenmanager import MDScreenManager

# Import all screens
from ui.screens.home import HomeScreen
from ui.screens.add_task import AddTaskScreen
from ui.screens.task_detail import TaskDetailScreen
from ui.screens.report import ReportScreen
from ui.screens.settings import SettingsScreen

# Import services
from core.notifications import notification_service
from core.settings import settings

class TaskManagerApp(MDApp):
    """Main application class"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = "Görev Yöneticisi"
        self.theme_cls.primary_palette = "Blue"
        self.theme_cls.theme_style = "Light"
        
        # Store settings reference for KV access
        self.settings = settings
    
    def build(self):
        """Build the application"""
        # Load KV files
        self._load_kv_files()
        
        # Create screen manager
        sm = MDScreenManager()
        
        # Add screens
        sm.add_widget(HomeScreen())
        sm.add_widget(AddTaskScreen())
        sm.add_widget(TaskDetailScreen())
        sm.add_widget(ReportScreen())
        sm.add_widget(SettingsScreen())
        
        # Set initial screen
        sm.current = "home"
        
        # Start notification service
        notification_service.start_reminder_service()
        
        # Initialize seed data on first run
        Clock.schedule_once(self._init_seed_data, 1.0)
        
        return sm
    
    def _load_kv_files(self):
        """Load all KV files"""
        kv_dir = os.path.join(os.path.dirname(__file__), "ui", "kv")
        
        kv_files = [
            "base.kv",
            "home.kv", 
            "add_task.kv",
            "task_detail.kv",
            "report.kv",
            "settings.kv"
        ]
        
        for kv_file in kv_files:
            kv_path = os.path.join(kv_dir, kv_file)
            if os.path.exists(kv_path):
                try:
                    Builder.load_file(kv_path)
                except Exception as e:
                    print(f"Error loading {kv_file}: {e}")
            else:
                print(f"KV file not found: {kv_path}")
    
    def _init_seed_data(self, dt):
        """Initialize seed data if database is empty"""
        try:
            from core.repo import task_repo
            from core.models import TaskFilter
            
            # Check if we have any tasks
            existing_tasks = task_repo.get_tasks(TaskFilter(), limit=1)
            
            if not existing_tasks:
                self._create_seed_tasks()
                
        except Exception as e:
            print(f"Error initializing seed data: {e}")
    
    def _create_seed_tasks(self):
        """Create sample tasks for demonstration"""
        try:
            from datetime import date, timedelta
            from core.repo import task_repo, category_repo, tag_repo
            from core.models import TaskCreate
            
            # Get categories and tags
            categories = category_repo.get_all_categories()
            tags = tag_repo.get_all_tags()
            
            if not categories:
                print("No categories found for seed data")
                return
            
            # Create sample tasks
            sample_tasks = [
                {
                    "title": "Haftalık raporu hazırla",
                    "description": "Bu haftanın iş raporunu hazırla ve yöneticiye gönder",
                    "priority": "high",
                    "duration": "short",
                    "target_date": date.today() + timedelta(days=2),
                    "category_id": categories[0].id if categories else None,  # İş
                    "tag_ids": [tags[0].id] if tags else []  # öncelikli
                },
                {
                    "title": "Doktor randevusu al",
                    "description": "Yıllık kontrol için doktor randevusu al",
                    "priority": "medium",
                    "duration": "short",
                    "target_date": date.today() + timedelta(days=7),
                    "category_id": categories[2].id if len(categories) > 2 else None,  # Sağlık
                    "tag_ids": [tags[2].id] if len(tags) > 2 else []  # kişisel
                },
                {
                    "title": "Yeni programlama dili öğren",
                    "description": "Python'a ek olarak Rust programlama dilini öğrenmeye başla",
                    "priority": "low",
                    "duration": "long",
                    "target_date": date.today() + timedelta(days=90),
                    "category_id": categories[3].id if len(categories) > 3 else None,  # Eğitim
                    "tag_ids": []
                },
                {
                    "title": "Aile yemeği organize et",
                    "description": "Bu hafta sonu için aile yemeği planla",
                    "priority": "medium",
                    "duration": "medium",
                    "target_date": date.today() + timedelta(days=5),
                    "category_id": categories[1].id if len(categories) > 1 else None,  # Aile
                    "tag_ids": [tags[2].id] if len(tags) > 2 else []  # kişisel
                },
                {
                    "title": "Proje sunumunu hazırla",
                    "description": "Yeni proje için müşteri sunumu hazırla",
                    "priority": "high",
                    "duration": "medium",
                    "target_date": date.today() + timedelta(days=1),
                    "category_id": categories[0].id if categories else None,  # İş
                    "tag_ids": [tags[0].id, tags[1].id] if len(tags) > 1 else []  # öncelikli, acil
                }
            ]
            
            for task_data in sample_tasks:
                task_create = TaskCreate(**task_data)
                task_repo.create_task(task_create)
            
            print(f"Created {len(sample_tasks)} sample tasks")
            
        except Exception as e:
            print(f"Error creating seed tasks: {e}")
    
    def on_stop(self):
        """Called when app is closing"""
        # Stop notification service
        notification_service.stop_reminder_service()
        
    def change_theme(self, dark_mode: bool):
        """Change app theme"""
        self.theme_cls.theme_style = "Dark" if dark_mode else "Light"