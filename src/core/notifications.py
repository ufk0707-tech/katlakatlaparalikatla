"""
Notification system using plyer
"""
from datetime import datetime, timedelta
from typing import List, Optional
import threading
import time

try:
    from plyer import notification
    PLYER_AVAILABLE = True
except ImportError:
    PLYER_AVAILABLE = False
    print("Plyer not available - notifications will be stubbed")

from .database import db_manager, Reminder, Task
from .models import ReminderCreate

class NotificationService:
    """Service for managing notifications"""
    
    def __init__(self):
        self.running = False
        self.check_interval = 60  # Check every minute
        self._thread = None
    
    def show_notification(self, title: str, message: str, timeout: int = 10):
        """Show a notification"""
        if PLYER_AVAILABLE:
            try:
                notification.notify(
                    title=title,
                    message=message,
                    timeout=timeout,
                    app_name="Task Manager"
                )
            except Exception as e:
                print(f"Notification error: {e}")
        else:
            print(f"NOTIFICATION: {title} - {message}")
    
    def create_reminder(self, task_id: int, reminder_time: datetime) -> bool:
        """Create a reminder for a task"""
        session = db_manager.get_session()
        try:
            reminder = Reminder(
                task_id=task_id,
                reminder_time=reminder_time
            )
            session.add(reminder)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            print(f"Error creating reminder: {e}")
            return False
        finally:
            session.close()
    
    def get_pending_reminders(self) -> List[Reminder]:
        """Get reminders that should be sent now"""
        session = db_manager.get_session()
        try:
            now = datetime.utcnow()
            return session.query(Reminder).filter(
                Reminder.reminder_time <= now,
                Reminder.sent == False
            ).all()
        finally:
            session.close()
    
    def mark_reminder_sent(self, reminder_id: int):
        """Mark a reminder as sent"""
        session = db_manager.get_session()
        try:
            reminder = session.query(Reminder).filter(Reminder.id == reminder_id).first()
            if reminder:
                reminder.sent = True
                session.commit()
        except Exception as e:
            session.rollback()
            print(f"Error marking reminder sent: {e}")
        finally:
            session.close()
    
    def check_and_send_reminders(self):
        """Check for pending reminders and send them"""
        try:
            pending_reminders = self.get_pending_reminders()
            
            for reminder in pending_reminders:
                session = db_manager.get_session()
                try:
                    # Get task details
                    task = session.query(Task).filter(Task.id == reminder.task_id).first()
                    if task and not task.completed:
                        self.show_notification(
                            title="Görev Hatırlatması",
                            message=f"{task.title}"
                        )
                    
                    # Mark as sent
                    self.mark_reminder_sent(reminder.id)
                finally:
                    session.close()
        except Exception as e:
            print(f"Error checking reminders: {e}")
    
    def start_reminder_service(self):
        """Start the background reminder service"""
        if self.running:
            return
        
        self.running = True
        self._thread = threading.Thread(target=self._reminder_loop, daemon=True)
        self._thread.start()
    
    def stop_reminder_service(self):
        """Stop the background reminder service"""
        self.running = False
        if self._thread:
            self._thread.join()
    
    def _reminder_loop(self):
        """Background loop to check for reminders"""
        while self.running:
            try:
                self.check_and_send_reminders()
                time.sleep(self.check_interval)
            except Exception as e:
                print(f"Reminder loop error: {e}")
                time.sleep(self.check_interval)
    
    def schedule_task_reminder(self, task_id: int, hours_before: int = 24):
        """Schedule a reminder for a task based on its target date"""
        session = db_manager.get_session()
        try:
            task = session.query(Task).filter(Task.id == task_id).first()
            if task and task.target_date:
                # Calculate reminder time (hours before target date)
                target_datetime = datetime.combine(task.target_date, datetime.min.time())
                reminder_time = target_datetime - timedelta(hours=hours_before)
                
                # Only create reminder if it's in the future
                if reminder_time > datetime.utcnow():
                    self.create_reminder(task_id, reminder_time)
                    return True
            return False
        finally:
            session.close()

# Global notification service instance
notification_service = NotificationService()