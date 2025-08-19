"""
Home screen with task tabs and main navigation
"""
from datetime import date, datetime
from kivy.clock import Clock
from kivy.properties import ObjectProperty, StringProperty
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.tab import MDTabs, MDTabsBase
from kivymd.uix.floatlayout import MDFloatLayout
from kivymd.uix.button import MDFloatingActionButton
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.gridlayout import MDGridLayout

from ...core.repo import task_repo, category_repo, tag_repo
from ...core.models import TaskFilter
from ...core.theme import theme_helper
from ...core.utils import format_date
from ..widgets.cards import TaskCard
from ..widgets.animated_button import AnimatedIconButton

class Tab(MDFloatLayout, MDTabsBase):
    """Custom tab class"""
    pass

class TaskListTab(Tab):
    """Tab for displaying task lists"""
    
    def __init__(self, filter_completed=None, **kwargs):
        super().__init__(**kwargs)
        self.filter_completed = filter_completed
        self.tasks = []
        
        Clock.schedule_once(self._build_content, 0)
        Clock.schedule_once(self._load_tasks, 0.1)
    
    def _build_content(self, dt):
        """Build tab content"""
        main_layout = MDBoxLayout(
            orientation="vertical",
            spacing="8dp",
            padding="16dp"
        )
        
        # Scrollable task list
        scroll = MDScrollView()
        
        self.task_list_layout = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="8dp"
        )
        
        scroll.add_widget(self.task_list_layout)
        main_layout.add_widget(scroll)
        
        self.add_widget(main_layout)
    
    def _load_tasks(self, dt):
        """Load tasks from database"""
        try:
            filters = TaskFilter()
            if self.filter_completed is not None:
                filters.completed = self.filter_completed
            
            self.tasks = task_repo.get_tasks(filters)
            self._update_task_list()
        except Exception as e:
            print(f"Error loading tasks: {e}")
    
    def _update_task_list(self):
        """Update the task list display"""
        self.task_list_layout.clear_widgets()
        
        if not self.tasks:
            # Show empty state
            from kivymd.uix.label import MDLabel
            empty_style = theme_helper.get_text_style("body")
            empty_label = MDLabel(
                text="Henüz görev yok. Yeni görev eklemek için + butonuna tıklayın.",
                adaptive_height=True,
                halign="center",
                **empty_style
            )
            self.task_list_layout.add_widget(empty_label)
            return
        
        # Add task cards
        for task in self.tasks:
            task_card = TaskCard(
                task_title=task.title,
                task_description=task.description or "",
                task_priority=task.priority,
                task_due_date=format_date(task.target_date),
                task_completed=task.completed,
                task_category=task.category.name if task.category else "",
                task_tags=[tag.name for tag in task.tags],
                on_task_tap=self._on_task_tap,
                on_complete_toggle=self._on_complete_toggle,
                on_edit_task=self._on_edit_task
            )
            
            self.task_list_layout.add_widget(task_card)
    
    def _on_task_tap(self, task_card):
        """Handle task card tap"""
        # Navigate to task detail
        print(f"Task tapped: {task_card.task_title}")
    
    def _on_complete_toggle(self, task_card):
        """Handle task completion toggle"""
        # Find the task and toggle completion
        for task in self.tasks:
            if task.title == task_card.task_title:
                try:
                    from ...core.models import TaskUpdate
                    update_data = TaskUpdate(completed=not task.completed)
                    task_repo.update_task(task.id, update_data)
                    
                    # Refresh the task list
                    Clock.schedule_once(lambda dt: self._load_tasks(dt), 0.1)
                    break
                except Exception as e:
                    print(f"Error updating task: {e}")
    
    def _on_edit_task(self, task_card):
        """Handle task edit"""
        print(f"Edit task: {task_card.task_title}")
    
    def refresh_tasks(self):
        """Refresh the task list"""
        self._load_tasks(0)

class CalendarTab(Tab):
    """Tab for calendar view"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_date = date.today()
        self.view_mode = "month"  # day, week, month
        
        Clock.schedule_once(self._build_content, 0)
    
    def _build_content(self, dt):
        """Build calendar content"""
        from kivymd.uix.label import MDLabel
        
        main_layout = MDBoxLayout(
            orientation="vertical",
            spacing="16dp",
            padding="16dp"
        )
        
        # Calendar header with navigation
        header_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="8dp"
        )
        
        # Previous button
        prev_btn = AnimatedIconButton(
            icon="chevron-left",
            on_release=self._previous_period
        )
        header_layout.add_widget(prev_btn)
        
        # Current period label
        title_style = theme_helper.get_text_style("title")
        self.period_label = MDLabel(
            text=self.current_date.strftime("%B %Y"),
            adaptive_height=True,
            halign="center",
            **title_style
        )
        header_layout.add_widget(self.period_label)
        
        # Next button
        next_btn = AnimatedIconButton(
            icon="chevron-right",
            on_release=self._next_period
        )
        header_layout.add_widget(next_btn)
        
        main_layout.add_widget(header_layout)
        
        # View mode buttons
        mode_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="8dp",
            size_hint_y=None,
            height="48dp"
        )
        
        for mode in ["day", "week", "month"]:
            mode_text = {"day": "Gün", "week": "Hafta", "month": "Ay"}[mode]
            btn_style = "raised" if self.view_mode == mode else "flat"
            
            mode_btn = AnimatedIconButton(
                icon={"day": "calendar-today", "week": "calendar-week", "month": "calendar-month"}[mode],
                on_release=lambda x, m=mode: self._change_view_mode(m)
            )
            mode_layout.add_widget(mode_btn)
        
        main_layout.add_widget(mode_layout)
        
        # Calendar content area
        scroll = MDScrollView()
        self.calendar_content = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="8dp"
        )
        scroll.add_widget(self.calendar_content)
        main_layout.add_widget(scroll)
        
        self.add_widget(main_layout)
        
        # Load calendar data
        self._load_calendar_data()
    
    def _load_calendar_data(self):
        """Load calendar data based on current view mode"""
        self.calendar_content.clear_widgets()
        
        from kivymd.uix.label import MDLabel
        
        # For now, show a simple task list grouped by date
        from ...services.calendar_adapter import calendar_adapter
        
        if self.view_mode == "day":
            daily_data = calendar_adapter.get_daily_view(self.current_date)
            self._show_daily_view(daily_data)
        elif self.view_mode == "week":
            weekly_data = calendar_adapter.get_weekly_view(self.current_date)
            self._show_weekly_view(weekly_data)
        else:  # month
            monthly_data = calendar_adapter.get_monthly_view(self.current_date)
            self._show_monthly_view(monthly_data)
    
    def _show_daily_view(self, daily_data):
        """Show daily view"""
        from kivymd.uix.label import MDLabel
        
        date_style = theme_helper.get_text_style("title")
        date_label = MDLabel(
            text=format_date(daily_data.date),
            adaptive_height=True,
            **date_style
        )
        self.calendar_content.add_widget(date_label)
        
        if daily_data.tasks:
            for task in daily_data.tasks:
                task_card = TaskCard(
                    task_title=task.title,
                    task_description=task.description or "",
                    task_priority=task.priority,
                    task_due_date=format_date(task.target_date),
                    task_completed=task.completed,
                    task_category=task.category.name if task.category else "",
                    task_tags=[tag.name for tag in task.tags]
                )
                self.calendar_content.add_widget(task_card)
        else:
            empty_style = theme_helper.get_text_style("body")
            empty_label = MDLabel(
                text="Bu tarihte görev yok",
                adaptive_height=True,
                **empty_style
            )
            self.calendar_content.add_widget(empty_label)
    
    def _show_weekly_view(self, weekly_data):
        """Show weekly view"""
        from kivymd.uix.label import MDLabel
        
        for day_data in weekly_data:
            if day_data.date:
                # Day header
                day_style = theme_helper.get_text_style("subtitle")
                day_label = MDLabel(
                    text=f"{day_data.date.strftime('%A')} - {format_date(day_data.date)}",
                    adaptive_height=True,
                    **day_style
                )
                self.calendar_content.add_widget(day_label)
                
                # Tasks for this day
                if day_data.tasks:
                    for task in day_data.tasks:
                        task_card = TaskCard(
                            task_title=task.title,
                            task_priority=task.priority,
                            task_completed=task.completed,
                            size_hint_y=None,
                            height="80dp"
                        )
                        self.calendar_content.add_widget(task_card)
    
    def _show_monthly_view(self, monthly_data):
        """Show monthly view"""
        from kivymd.uix.label import MDLabel
        
        # Weekday headers
        weekdays = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
        header_layout = MDGridLayout(
            cols=7,
            adaptive_height=True,
            spacing="2dp"
        )
        
        for weekday in weekdays:
            header_style = theme_helper.get_text_style("caption")
            day_label = MDLabel(
                text=weekday,
                adaptive_height=True,
                halign="center",
                **header_style
            )
            header_layout.add_widget(day_label)
        
        self.calendar_content.add_widget(header_layout)
        
        # Calendar grid
        for week in monthly_data:
            week_layout = MDGridLayout(
                cols=7,
                adaptive_height=True,
                spacing="2dp"
            )
            
            for day_data in week:
                day_layout = MDBoxLayout(
                    orientation="vertical",
                    adaptive_height=True,
                    size_hint_y=None,
                    height="60dp"
                )
                
                if day_data.date:
                    # Day number
                    day_style = theme_helper.get_text_style("body")
                    day_label = MDLabel(
                        text=str(day_data.date.day),
                        adaptive_height=True,
                        halign="center",
                        **day_style
                    )
                    day_layout.add_widget(day_label)
                    
                    # Task count indicator
                    if day_data.task_count > 0:
                        count_style = theme_helper.get_text_style("caption")
                        count_label = MDLabel(
                            text=f"{day_data.task_count} görev",
                            adaptive_height=True,
                            halign="center",
                            **count_style
                        )
                        day_layout.add_widget(count_label)
                
                week_layout.add_widget(day_layout)
            
            self.calendar_content.add_widget(week_layout)
    
    def _previous_period(self, *args):
        """Navigate to previous period"""
        if self.view_mode == "day":
            self.current_date -= timedelta(days=1)
        elif self.view_mode == "week":
            self.current_date -= timedelta(weeks=1)
        else:  # month
            if self.current_date.month == 1:
                self.current_date = self.current_date.replace(year=self.current_date.year - 1, month=12)
            else:
                self.current_date = self.current_date.replace(month=self.current_date.month - 1)
        
        self._update_period_label()
        self._load_calendar_data()
    
    def _next_period(self, *args):
        """Navigate to next period"""
        if self.view_mode == "day":
            self.current_date += timedelta(days=1)
        elif self.view_mode == "week":
            self.current_date += timedelta(weeks=1)
        else:  # month
            if self.current_date.month == 12:
                self.current_date = self.current_date.replace(year=self.current_date.year + 1, month=1)
            else:
                self.current_date = self.current_date.replace(month=self.current_date.month + 1)
        
        self._update_period_label()
        self._load_calendar_data()
    
    def _change_view_mode(self, mode):
        """Change calendar view mode"""
        self.view_mode = mode
        self._update_period_label()
        self._load_calendar_data()
    
    def _update_period_label(self):
        """Update period label based on current date and view mode"""
        if self.view_mode == "day":
            self.period_label.text = format_date(self.current_date)
        elif self.view_mode == "week":
            from ...core.utils import get_week_dates
            week_start, week_end = get_week_dates(self.current_date)
            self.period_label.text = f"{format_date(week_start)} - {format_date(week_end)}"
        else:  # month
            self.period_label.text = self.current_date.strftime("%B %Y")

class StatsTab(Tab):
    """Tab for displaying statistics"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        Clock.schedule_once(self._build_content, 0)
        Clock.schedule_once(self._load_stats, 0.1)
    
    def _build_content(self, dt):
        """Build stats content"""
        main_layout = MDBoxLayout(
            orientation="vertical",
            spacing="16dp",
            padding="16dp"
        )
        
        scroll = MDScrollView()
        self.stats_layout = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="16dp"
        )
        scroll.add_widget(self.stats_layout)
        main_layout.add_widget(scroll)
        
        self.add_widget(main_layout)
    
    def _load_stats(self, dt):
        """Load statistics"""
        try:
            stats = task_repo.get_task_stats()
            self._update_stats_display(stats)
        except Exception as e:
            print(f"Error loading stats: {e}")
    
    def _update_stats_display(self, stats):
        """Update statistics display"""
        from ..widgets.cards import StatCard, ProgressCard
        
        self.stats_layout.clear_widgets()
        
        # Overview stats
        overview_cards = [
            ("chart-box", "Toplam Görev", str(stats.total_tasks), "#2196F3"),
            ("check-circle", "Tamamlanan", str(stats.completed_tasks), "#4CAF50"),
            ("clock", "Bekleyen", str(stats.pending_tasks), "#FF9800"),
            ("alert-circle", "Geciken", str(stats.overdue_tasks), "#F44336")
        ]
        
        # Create grid for overview cards
        overview_grid = MDGridLayout(
            cols=2,
            adaptive_height=True,
            spacing="8dp"
        )
        
        for icon, title, value, color in overview_cards:
            stat_card = StatCard(
                stat_icon=icon,
                stat_title=title,
                stat_value=value,
                stat_color=color,
                size_hint_y=None,
                height="100dp"
            )
            overview_grid.add_widget(stat_card)
        
        self.stats_layout.add_widget(overview_grid)
        
        # Completion rate progress
        progress_card = ProgressCard(
            progress_title="Tamamlanma Oranı",
            progress_value=stats.completion_rate,
            progress_text=f"%{stats.completion_rate:.1f} tamamlandı"
        )
        self.stats_layout.add_widget(progress_card)

class HomeScreen(MDScreen):
    """Main home screen with tabs"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "home"
        
        Clock.schedule_once(self._build_content, 0)
    
    def _build_content(self, dt):
        """Build home screen content"""
        main_layout = MDBoxLayout(orientation="vertical")
        
        # Create tabs
        tabs = MDTabs(
            tab_indicator_anim=True,
            tab_indicator_height="2dp"
        )
        
        # All tasks tab
        all_tasks_tab = TaskListTab(filter_completed=None)
        all_tasks_tab.text = "Tümü"
        tabs.add_widget(all_tasks_tab)
        
        # Completed tasks tab
        completed_tab = TaskListTab(filter_completed=True)
        completed_tab.text = "Tamamlanan"
        tabs.add_widget(completed_tab)
        
        # Calendar tab
        calendar_tab = CalendarTab()
        calendar_tab.text = "Takvim"
        tabs.add_widget(calendar_tab)
        
        # Statistics tab
        stats_tab = StatsTab()
        stats_tab.text = "İstatistik"
        tabs.add_widget(stats_tab)
        
        main_layout.add_widget(tabs)
        
        # Floating Action Button
        fab_style = theme_helper.get_fab_style()
        fab = MDFloatingActionButton(
            icon="plus",
            pos_hint={"center_x": 0.9, "center_y": 0.1},
            on_release=self._add_task,
            **fab_style
        )
        
        # Use float layout to position FAB
        float_layout = MDFloatLayout()
        float_layout.add_widget(main_layout)
        float_layout.add_widget(fab)
        
        self.add_widget(float_layout)
        
        # Store references
        self.tabs = tabs
        self.all_tasks_tab = all_tasks_tab
        self.completed_tab = completed_tab
        self.calendar_tab = calendar_tab
        self.stats_tab = stats_tab
    
    def _add_task(self, *args):
        """Navigate to add task screen"""
        from kivy.app import App
        app = App.get_running_app()
        if hasattr(app.root, 'current'):
            app.root.current = "add_task"
    
    def refresh_all_tabs(self):
        """Refresh all tabs"""
        try:
            self.all_tasks_tab.refresh_tasks()
            self.completed_tab.refresh_tasks()
            self.stats_tab._load_stats(0)
        except Exception as e:
            print(f"Error refreshing tabs: {e}")
    
    def on_enter(self):
        """Called when screen is entered"""
        # Refresh data when returning to home screen
        Clock.schedule_once(lambda dt: self.refresh_all_tabs(), 0.1)