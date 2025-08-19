"""
Utility functions for date handling, filtering, and other helpers
"""
from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Optional
import re

def format_date(date_obj: Optional[date]) -> str:
    """Format date for display"""
    if not date_obj:
        return ""
    
    today = date.today()
    if date_obj == today:
        return "Bugün"
    elif date_obj == today + timedelta(days=1):
        return "Yarın"
    elif date_obj == today - timedelta(days=1):
        return "Dün"
    elif date_obj.year == today.year:
        return date_obj.strftime("%d %B")
    else:
        return date_obj.strftime("%d %B %Y")

def format_datetime(datetime_obj: Optional[datetime]) -> str:
    """Format datetime for display"""
    if not datetime_obj:
        return ""
    
    today = date.today()
    if datetime_obj.date() == today:
        return datetime_obj.strftime("%H:%M")
    else:
        return datetime_obj.strftime("%d/%m/%Y %H:%M")

def is_overdue(target_date: Optional[date]) -> bool:
    """Check if a task is overdue"""
    if not target_date:
        return False
    return target_date < date.today()

def get_priority_color(priority: str) -> str:
    """Get color for priority level"""
    colors = {
        "low": "#4CAF50",      # Green
        "medium": "#FF9800",   # Orange
        "high": "#F44336"      # Red
    }
    return colors.get(priority, "#757575")

def get_duration_text(duration: str) -> str:
    """Get display text for duration"""
    texts = {
        "short": "Kısa Vade",
        "medium": "Orta Vade", 
        "long": "Uzun Vade"
    }
    return texts.get(duration, "Bilinmiyor")

def get_priority_text(priority: str) -> str:
    """Get display text for priority"""
    texts = {
        "low": "Düşük",
        "medium": "Orta",
        "high": "Yüksek"
    }
    return texts.get(priority, "Bilinmiyor")

def parse_tags(tag_text: str) -> List[str]:
    """Parse hashtags from text"""
    if not tag_text:
        return []
    
    # Find all hashtags in text
    hashtags = re.findall(r'#(\w+)', tag_text)
    return [tag.lower() for tag in hashtags]

def calculate_completion_percentage(completed_count: int, total_count: int) -> float:
    """Calculate completion percentage"""
    if total_count == 0:
        return 0.0
    return round((completed_count / total_count) * 100, 1)

def get_week_dates(target_date: date = None) -> tuple:
    """Get start and end dates of the week containing target_date"""
    if not target_date:
        target_date = date.today()
    
    # Monday is 0, Sunday is 6
    days_since_monday = target_date.weekday()
    week_start = target_date - timedelta(days=days_since_monday)
    week_end = week_start + timedelta(days=6)
    
    return week_start, week_end

def get_month_dates(target_date: date = None) -> tuple:
    """Get start and end dates of the month containing target_date"""
    if not target_date:
        target_date = date.today()
    
    month_start = target_date.replace(day=1)
    
    # Get last day of month
    if target_date.month == 12:
        next_month = target_date.replace(year=target_date.year + 1, month=1, day=1)
    else:
        next_month = target_date.replace(month=target_date.month + 1, day=1)
    
    month_end = next_month - timedelta(days=1)
    
    return month_start, month_end

def safe_int(value: Any, default: int = 0) -> int:
    """Safely convert value to int"""
    try:
        return int(value)
    except (ValueError, TypeError):
        return default

def safe_float(value: Any, default: float = 0.0) -> float:
    """Safely convert value to float"""
    try:
        return float(value)
    except (ValueError, TypeError):
        return default

def truncate_text(text: str, max_length: int = 50) -> str:
    """Truncate text with ellipsis"""
    if not text:
        return ""
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length-3] + "..."

def validate_hex_color(color: str) -> bool:
    """Validate hex color format"""
    if not color:
        return False
    
    pattern = r'^#[0-9A-Fa-f]{6}$'
    return bool(re.match(pattern, color))