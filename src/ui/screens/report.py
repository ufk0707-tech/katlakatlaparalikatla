"""
Report and statistics screen with charts
"""
import os
from datetime import date, timedelta
from kivy.clock import Clock
from kivy.properties import StringProperty
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDFlatButton
from kivymd.uix.card import MDCard
from kivy.uix.image import Image

from ...core.repo import task_repo
from ...core.theme import theme_helper
from ...core.utils import get_week_dates, get_month_dates
from ..widgets.animated_button import AnimatedFlatButton
from ..widgets.cards import StatCard, ProgressCard

class ReportScreen(MDScreen):
    """Screen for reports and statistics"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "report"
        
        self.current_period = "week"  # week, month, year
        self.stats_data = None
        
        Clock.schedule_once(self._build_content, 0)
    
    def _build_content(self, dt):
        """Build report screen content"""
        main_layout = MDBoxLayout(
            orientation="vertical",
            spacing="16dp",
            padding="16dp"
        )
        
        # Header
        header_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="8dp"
        )
        
        back_btn = AnimatedFlatButton(
            text="Geri",
            on_release=self._go_back
        )
        header_layout.add_widget(back_btn)
        
        title_style = theme_helper.get_text_style("title")
        title_label = MDLabel(
            text="Raporlar ve İstatistikler",
            adaptive_height=True,
            **title_style
        )
        header_layout.add_widget(title_label)
        
        main_layout.add_widget(header_layout)
        
        # Period selection
        period_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="8dp",
            size_hint_y=None,
            height="48dp"
        )
        
        periods = [
            ("week", "Haftalık"),
            ("month", "Aylık"),
            ("year", "Yıllık")
        ]
        
        for period_key, period_text in periods:
            btn_style = "raised" if self.current_period == period_key else "flat"
            period_btn = AnimatedFlatButton(
                text=period_text,
                on_release=lambda x, p=period_key: self._change_period(p)
            )
            period_layout.add_widget(period_btn)
        
        main_layout.add_widget(period_layout)
        
        # Scrollable content
        scroll = MDScrollView()
        self.content_layout = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="16dp"
        )
        scroll.add_widget(self.content_layout)
        main_layout.add_widget(scroll)
        
        self.add_widget(main_layout)
        
        # Load initial data
        self._load_report_data()
    
    def _change_period(self, period: str):
        """Change report period"""
        self.current_period = period
        self._load_report_data()
    
    def _load_report_data(self):
        """Load report data for current period"""
        try:
            # Calculate date range based on period
            today = date.today()
            
            if self.current_period == "week":
                date_from, date_to = get_week_dates(today)
            elif self.current_period == "month":
                date_from, date_to = get_month_dates(today)
            else:  # year
                date_from = date(today.year, 1, 1)
                date_to = date(today.year, 12, 31)
            
            # Get statistics
            self.stats_data = task_repo.get_task_stats(date_from, date_to)
            self._update_report_display()
            
            # Generate charts
            self._generate_charts()
            
        except Exception as e:
            print(f"Error loading report data: {e}")
    
    def _update_report_display(self):
        """Update report display with current data"""
        self.content_layout.clear_widgets()
        
        if not self.stats_data:
            return
        
        # Overview statistics
        overview_card = self._create_overview_card()
        self.content_layout.add_widget(overview_card)
        
        # Category breakdown
        if self.stats_data.category_stats:
            category_card = self._create_category_card()
            self.content_layout.add_widget(category_card)
        
        # Priority breakdown
        priority_card = self._create_priority_card()
        self.content_layout.add_widget(priority_card)
        
        # Charts
        charts_card = self._create_charts_card()
        self.content_layout.add_widget(charts_card)
    
    def _create_overview_card(self) -> MDCard:
        """Create overview statistics card"""
        card_style = theme_helper.get_card_style()
        card = MDCard(**card_style)
        
        card_layout = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="16dp"
        )
        
        # Title
        title_style = theme_helper.get_text_style("subtitle")
        title_label = MDLabel(
            text=f"{self.current_period.title()} Özet",
            adaptive_height=True,
            **title_style
        )
        card_layout.add_widget(title_label)
        
        # Stats grid
        from kivymd.uix.gridlayout import MDGridLayout
        stats_grid = MDGridLayout(
            cols=2,
            adaptive_height=True,
            spacing="8dp"
        )
        
        overview_stats = [
            ("chart-box", "Toplam", str(self.stats_data.total_tasks), "#2196F3"),
            ("check-circle", "Tamamlanan", str(self.stats_data.completed_tasks), "#4CAF50"),
            ("clock", "Bekleyen", str(self.stats_data.pending_tasks), "#FF9800"),
            ("alert-circle", "Geciken", str(self.stats_data.overdue_tasks), "#F44336")
        ]
        
        for icon, title, value, color in overview_stats:
            stat_card = StatCard(
                stat_icon=icon,
                stat_title=title,
                stat_value=value,
                stat_color=color,
                size_hint_y=None,
                height="80dp"
            )
            stats_grid.add_widget(stat_card)
        
        card_layout.add_widget(stats_grid)
        
        # Completion rate
        progress_card = ProgressCard(
            progress_title="Tamamlanma Oranı",
            progress_value=self.stats_data.completion_rate,
            progress_text=f"%{self.stats_data.completion_rate:.1f}"
        )
        card_layout.add_widget(progress_card)
        
        card.add_widget(card_layout)
        return card
    
    def _create_category_card(self) -> MDCard:
        """Create category breakdown card"""
        card_style = theme_helper.get_card_style()
        card = MDCard(**card_style)
        
        card_layout = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="12dp"
        )
        
        # Title
        title_style = theme_helper.get_text_style("subtitle")
        title_label = MDLabel(
            text="Kategori Dağılımı",
            adaptive_height=True,
            **title_style
        )
        card_layout.add_widget(title_label)
        
        # Category stats
        for category_name, stats in self.stats_data.category_stats.items():
            cat_layout = MDBoxLayout(
                orientation="horizontal",
                adaptive_height=True,
                spacing="8dp"
            )
            
            # Category name
            name_style = theme_helper.get_text_style("body")
            name_label = MDLabel(
                text=category_name,
                adaptive_height=True,
                size_hint_x=0.4,
                **name_style
            )
            cat_layout.add_widget(name_label)
            
            # Progress
            completion_rate = (stats["completed"] / stats["total"] * 100) if stats["total"] > 0 else 0
            progress_card = ProgressCard(
                progress_title=f"{stats['completed']}/{stats['total']}",
                progress_value=completion_rate,
                progress_text=f"%{completion_rate:.0f}",
                size_hint_x=0.6
            )
            cat_layout.add_widget(progress_card)
            
            card_layout.add_widget(cat_layout)
        
        card.add_widget(card_layout)
        return card
    
    def _create_priority_card(self) -> MDCard:
        """Create priority breakdown card"""
        card_style = theme_helper.get_card_style()
        card = MDCard(**card_style)
        
        card_layout = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="12dp"
        )
        
        # Title
        title_style = theme_helper.get_text_style("subtitle")
        title_label = MDLabel(
            text="Öncelik Dağılımı",
            adaptive_height=True,
            **title_style
        )
        card_layout.add_widget(title_label)
        
        # Priority stats
        priority_colors = {
            "high": "#F44336",
            "medium": "#FF9800", 
            "low": "#4CAF50"
        }
        
        priority_texts = {
            "high": "Yüksek",
            "medium": "Orta",
            "low": "Düşük"
        }
        
        from kivymd.uix.gridlayout import MDGridLayout
        priority_grid = MDGridLayout(
            cols=3,
            adaptive_height=True,
            spacing="8dp"
        )
        
        for priority_key, count in self.stats_data.priority_stats.items():
            stat_card = StatCard(
                stat_title=priority_texts[priority_key],
                stat_value=str(count),
                stat_color=priority_colors[priority_key],
                size_hint_y=None,
                height="80dp"
            )
            priority_grid.add_widget(stat_card)
        
        card_layout.add_widget(priority_grid)
        card.add_widget(card_layout)
        return card
    
    def _create_charts_card(self) -> MDCard:
        """Create charts card"""
        card_style = theme_helper.get_card_style()
        card = MDCard(**card_style)
        
        card_layout = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="12dp"
        )
        
        # Title
        title_style = theme_helper.get_text_style("subtitle")
        title_label = MDLabel(
            text="Grafikler",
            adaptive_height=True,
            **title_style
        )
        card_layout.add_widget(title_label)
        
        # Chart image placeholder
        self.chart_image = Image(
            size_hint_y=None,
            height="200dp",
            allow_stretch=True
        )
        card_layout.add_widget(self.chart_image)
        
        card.add_widget(card_layout)
        return card
    
    def _generate_charts(self):
        """Generate charts using matplotlib"""
        try:
            import matplotlib.pyplot as plt
            import matplotlib
            matplotlib.use('Agg')  # Non-interactive backend
            
            # Create pie chart for completion status
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
            fig.patch.set_facecolor('white')
            
            # Completion pie chart
            completion_data = [
                self.stats_data.completed_tasks,
                self.stats_data.pending_tasks
            ]
            completion_labels = ['Tamamlanan', 'Bekleyen']
            completion_colors = ['#4CAF50', '#FF9800']
            
            if sum(completion_data) > 0:
                ax1.pie(completion_data, labels=completion_labels, colors=completion_colors, autopct='%1.1f%%')
                ax1.set_title('Görev Durumu')
            
            # Priority bar chart
            priority_data = list(self.stats_data.priority_stats.values())
            priority_labels = ['Düşük', 'Orta', 'Yüksek']
            priority_colors = ['#4CAF50', '#FF9800', '#F44336']
            
            if sum(priority_data) > 0:
                ax2.bar(priority_labels, priority_data, color=priority_colors)
                ax2.set_title('Öncelik Dağılımı')
                ax2.set_ylabel('Görev Sayısı')
            
            # Save chart
            chart_dir = "/workspace/src/assets/charts"
            os.makedirs(chart_dir, exist_ok=True)
            
            chart_path = os.path.join(chart_dir, f"report_{self.current_period}.png")
            plt.tight_layout()
            plt.savefig(chart_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            # Update image source
            self.chart_image.source = chart_path
            
        except Exception as e:
            print(f"Error generating charts: {e}")
            # Show text fallback
            fallback_style = theme_helper.get_text_style("body")
            fallback_label = MDLabel(
                text="Grafik oluşturulamadı",
                adaptive_height=True,
                **fallback_style
            )
            # Replace chart image with text
            if hasattr(self, 'chart_image') and self.chart_image.parent:
                self.chart_image.parent.remove_widget(self.chart_image)
                self.chart_image.parent.add_widget(fallback_label)
    
    def _go_back(self, *args):
        """Go back to home screen"""
        from kivy.app import App
        app = App.get_running_app()
        if hasattr(app.root, 'current'):
            app.root.current = "home"
    
    def on_enter(self):
        """Called when screen is entered"""
        Clock.schedule_once(lambda dt: self._load_report_data(), 0.1)