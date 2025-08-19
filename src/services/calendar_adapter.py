"""
Calendar data adapter for UI integration
"""
from datetime import date, datetime, timedelta
from typing import List, Dict, Any, Optional
from calendar import monthrange

from ..core.repo import task_repo
from ..core.models import TaskFilter
from ..core.utils import get_week_dates, get_month_dates

class CalendarData:
    """Data structure for calendar display"""
    
    def __init__(self, date_obj: date, tasks: List[Any] = None):
        self.date = date_obj
        self.tasks = tasks or []
        self.task_count = len(self.tasks)
        self.has_overdue = any(task.target_date and task.target_date < date.today() and not task.completed for task in self.tasks)
        self.has_high_priority = any(task.priority == 'high' for task in self.tasks)

class CalendarAdapter:
    """Adapter for providing calendar data to UI"""
    
    def __init__(self):
        self.task_repository = task_repo
    
    def get_daily_view(self, target_date: date = None) -> CalendarData:
        """Get tasks for a specific day"""
        if not target_date:
            target_date = date.today()
        
        # Get tasks for the specific date
        filters = TaskFilter(
            date_from=target_date,
            date_to=target_date
        )
        
        tasks = self.task_repository.get_tasks(filters)
        return CalendarData(target_date, tasks)
    
    def get_weekly_view(self, target_date: date = None) -> List[CalendarData]:
        """Get tasks for a week"""
        if not target_date:
            target_date = date.today()
        
        week_start, week_end = get_week_dates(target_date)
        
        # Get all tasks for the week
        filters = TaskFilter(
            date_from=week_start,
            date_to=week_end
        )
        
        week_tasks = self.task_repository.get_tasks(filters)
        
        # Group tasks by date
        daily_data = []
        current_date = week_start
        
        while current_date <= week_end:
            day_tasks = [task for task in week_tasks if task.target_date == current_date]
            daily_data.append(CalendarData(current_date, day_tasks))
            current_date += timedelta(days=1)
        
        return daily_data
    
    def get_monthly_view(self, target_date: date = None) -> List[List[CalendarData]]:
        """Get tasks for a month, organized by weeks"""
        if not target_date:
            target_date = date.today()
        
        month_start, month_end = get_month_dates(target_date)
        
        # Get all tasks for the month
        filters = TaskFilter(
            date_from=month_start,
            date_to=month_end
        )
        
        month_tasks = self.task_repository.get_tasks(filters)
        
        # Create calendar grid
        year = target_date.year
        month = target_date.month
        
        # Get first day of month and its weekday
        first_day = date(year, month, 1)
        first_weekday = first_day.weekday()  # Monday = 0
        
        # Get number of days in month
        days_in_month = monthrange(year, month)[1]
        
        # Create calendar grid (weeks x days)
        calendar_grid = []
        current_week = []
        
        # Add empty cells for days before month starts
        for _ in range(first_weekday):
            current_week.append(CalendarData(None, []))
        
        # Add days of the month
        for day in range(1, days_in_month + 1):
            current_date = date(year, month, day)
            day_tasks = [task for task in month_tasks if task.target_date == current_date]
            
            current_week.append(CalendarData(current_date, day_tasks))
            
            # If week is complete (7 days), start new week
            if len(current_week) == 7:
                calendar_grid.append(current_week)
                current_week = []
        
        # Add remaining empty cells if needed
        while len(current_week) < 7:
            current_week.append(CalendarData(None, []))
        
        if current_week:
            calendar_grid.append(current_week)
        
        return calendar_grid
    
    def get_calendar_navigation_data(self, current_date: date) -> Dict[str, Any]:
        """Get navigation data for calendar"""
        return {
            "current_month": current_date.strftime("%B %Y"),
            "current_month_short": current_date.strftime("%b %Y"),
            "previous_month": (current_date.replace(day=1) - timedelta(days=1)).replace(day=1),
            "next_month": self._get_next_month(current_date),
            "today": date.today(),
            "is_current_month": current_date.month == date.today().month and current_date.year == date.today().year
        }
    
    def _get_next_month(self, current_date: date) -> date:
        """Get first day of next month"""
        if current_date.month == 12:
            return date(current_date.year + 1, 1, 1)
        else:
            return date(current_date.year, current_date.month + 1, 1)
    
    def get_upcoming_tasks(self, days_ahead: int = 7) -> List[Any]:
        """Get tasks coming up in the next N days"""
        today = date.today()
        end_date = today + timedelta(days=days_ahead)
        
        filters = TaskFilter(
            date_from=today,
            date_to=end_date,
            completed=False
        )
        
        return self.task_repository.get_tasks(filters)
    
    def get_tasks_for_date_range(self, start_date: date, end_date: date) -> Dict[str, List[Any]]:
        """Get tasks grouped by date for a date range"""
        filters = TaskFilter(
            date_from=start_date,
            date_to=end_date
        )
        
        tasks = self.task_repository.get_tasks(filters)
        
        # Group by date
        grouped_tasks = {}
        current_date = start_date
        
        while current_date <= end_date:
            date_str = current_date.isoformat()
            grouped_tasks[date_str] = [
                task for task in tasks 
                if task.target_date == current_date
            ]
            current_date += timedelta(days=1)
        
        return grouped_tasks

# Global calendar adapter instance
calendar_adapter = CalendarAdapter()