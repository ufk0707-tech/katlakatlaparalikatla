"""
Custom card components for displaying various content
"""
from kivy.properties import StringProperty, BooleanProperty, ObjectProperty, ListProperty
from kivy.clock import Clock
from kivymd.uix.card import MDCard
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDIconButton
from kivymd.uix.progressbar import MDProgressBar

from ...core.theme import theme_helper
from ...core.utils import format_date, get_priority_color, get_priority_text

class TaskCard(MDCard):
    """Card component for displaying task information"""
    
    task_title = StringProperty("")
    task_description = StringProperty("")
    task_priority = StringProperty("medium")
    task_due_date = StringProperty("")
    task_completed = BooleanProperty(False)
    task_category = StringProperty("")
    task_tags = ListProperty([])
    
    # Callbacks
    on_task_tap = ObjectProperty(None)
    on_complete_toggle = ObjectProperty(None)
    on_edit_task = ObjectProperty(None)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Apply card styling
        self._apply_card_style()
        
        # Build card content
        Clock.schedule_once(self._build_content, 0)
    
    def _apply_card_style(self):
        """Apply theme-based card styling"""
        # This will be updated when theme changes
        card_style = theme_helper.get_card_style()
        for key, value in card_style.items():
            if hasattr(self, key):
                setattr(self, key, value)
    
    def _build_content(self, dt):
        """Build the card content layout"""
        self.clear_widgets()
        
        main_layout = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="8dp"
        )
        
        # Header with title and actions
        header_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="8dp"
        )
        
        # Title and description
        text_layout = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            size_hint_x=0.8
        )
        
        title_style = theme_helper.get_text_style("subtitle")
        title_label = MDLabel(
            text=self.task_title,
            adaptive_height=True,
            **title_style
        )
        text_layout.add_widget(title_label)
        
        if self.task_description:
            desc_style = theme_helper.get_text_style("body")
            desc_label = MDLabel(
                text=self.task_description,
                adaptive_height=True,
                **desc_style
            )
            text_layout.add_widget(desc_label)
        
        header_layout.add_widget(text_layout)
        
        # Action buttons
        action_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            size_hint_x=0.2,
            spacing="4dp"
        )
        
        # Complete button
        complete_icon = "check-circle" if self.task_completed else "circle-outline"
        complete_btn = MDIconButton(
            icon=complete_icon,
            on_release=self._on_complete_toggle
        )
        action_layout.add_widget(complete_btn)
        
        # Edit button
        edit_btn = MDIconButton(
            icon="pencil",
            on_release=self._on_edit_task
        )
        action_layout.add_widget(edit_btn)
        
        header_layout.add_widget(action_layout)
        main_layout.add_widget(header_layout)
        
        # Footer with metadata
        footer_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="8dp"
        )
        
        # Priority indicator
        priority_color = get_priority_color(self.task_priority)
        priority_text = get_priority_text(self.task_priority)
        
        priority_style = theme_helper.get_text_style("caption")
        priority_label = MDLabel(
            text=f"Öncelik: {priority_text}",
            adaptive_height=True,
            **priority_style
        )
        priority_label.text_color = theme_helper.hex_to_rgba(priority_color)
        footer_layout.add_widget(priority_label)
        
        # Due date
        if self.task_due_date:
            due_style = theme_helper.get_text_style("caption")
            due_label = MDLabel(
                text=f"Hedef: {self.task_due_date}",
                adaptive_height=True,
                **due_style
            )
            footer_layout.add_widget(due_label)
        
        main_layout.add_widget(footer_layout)
        
        # Tags
        if self.task_tags:
            tags_layout = MDBoxLayout(
                orientation="horizontal",
                adaptive_height=True,
                spacing="4dp"
            )
            
            for tag in self.task_tags[:3]:  # Show max 3 tags
                tag_style = theme_helper.get_text_style("caption")
                tag_label = MDLabel(
                    text=f"#{tag}",
                    adaptive_height=True,
                    **tag_style
                )
                tags_layout.add_widget(tag_label)
            
            main_layout.add_widget(tags_layout)
        
        self.add_widget(main_layout)
    
    def _on_complete_toggle(self, *args):
        """Handle complete toggle"""
        if self.on_complete_toggle:
            self.on_complete_toggle(self)
    
    def _on_edit_task(self, *args):
        """Handle edit task"""
        if self.on_edit_task:
            self.on_edit_task(self)
    
    def on_release(self):
        """Handle card tap"""
        if self.on_task_tap:
            self.on_task_tap(self)

class AIAnalysisCard(MDCard):
    """Card for displaying AI analysis results"""
    
    analysis_data = ObjectProperty(None)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Apply card styling
        card_style = theme_helper.get_card_style()
        for key, value in card_style.items():
            if hasattr(self, key):
                setattr(self, key, value)
        
        Clock.schedule_once(self._build_content, 0)
    
    def _build_content(self, dt):
        """Build the analysis card content"""
        self.clear_widgets()
        
        main_layout = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="16dp"
        )
        
        # Title
        title_style = theme_helper.get_text_style("title")
        title_label = MDLabel(
            text="🤖 Yapay Zeka Analizi",
            adaptive_height=True,
            **title_style
        )
        main_layout.add_widget(title_label)
        
        if self.analysis_data:
            # Add each analysis section
            sections = [
                ("🎯 Önceliklendirme", self.analysis_data.get("prioritization", "")),
                ("⏰ Zaman Planlama", self.analysis_data.get("time_planning", "")),
                ("💪 Motivasyon", self.analysis_data.get("motivation", "")),
                ("⚠️ Risk Analizi", self.analysis_data.get("risk_analysis", ""))
            ]
            
            for section_title, section_content in sections:
                if section_content:
                    # Section title
                    section_style = theme_helper.get_text_style("subtitle")
                    section_label = MDLabel(
                        text=section_title,
                        adaptive_height=True,
                        **section_style
                    )
                    main_layout.add_widget(section_label)
                    
                    # Section content
                    content_style = theme_helper.get_text_style("body")
                    content_label = MDLabel(
                        text=section_content,
                        adaptive_height=True,
                        text_size=(None, None),
                        **content_style
                    )
                    main_layout.add_widget(content_label)
        else:
            # Loading or error state
            loading_style = theme_helper.get_text_style("body")
            loading_label = MDLabel(
                text="Analiz yükleniyor...",
                adaptive_height=True,
                **loading_style
            )
            main_layout.add_widget(loading_label)
        
        self.add_widget(main_layout)

class StatCard(MDCard):
    """Card for displaying statistics"""
    
    stat_title = StringProperty("")
    stat_value = StringProperty("")
    stat_icon = StringProperty("")
    stat_color = StringProperty("#2196F3")
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Apply card styling
        card_style = theme_helper.get_card_style()
        for key, value in card_style.items():
            if hasattr(self, key):
                setattr(self, key, value)
        
        Clock.schedule_once(self._build_content, 0)
    
    def _build_content(self, dt):
        """Build the stat card content"""
        self.clear_widgets()
        
        main_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="16dp"
        )
        
        # Icon
        if self.stat_icon:
            icon_btn = MDIconButton(
                icon=self.stat_icon,
                disabled=True
            )
            icon_style = theme_helper.get_button_style("icon")
            icon_btn.icon_color = theme_helper.hex_to_rgba(self.stat_color)
            main_layout.add_widget(icon_btn)
        
        # Text content
        text_layout = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True
        )
        
        # Value
        value_style = theme_helper.get_text_style("title")
        value_label = MDLabel(
            text=self.stat_value,
            adaptive_height=True,
            **value_style
        )
        text_layout.add_widget(value_label)
        
        # Title
        title_style = theme_helper.get_text_style("body")
        title_label = MDLabel(
            text=self.stat_title,
            adaptive_height=True,
            **title_style
        )
        text_layout.add_widget(title_label)
        
        main_layout.add_widget(text_layout)
        self.add_widget(main_layout)

class ProgressCard(MDCard):
    """Card with progress bar"""
    
    progress_title = StringProperty("")
    progress_value = NumericProperty(0.0)  # 0-100
    progress_text = StringProperty("")
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Apply card styling
        card_style = theme_helper.get_card_style()
        for key, value in card_style.items():
            if hasattr(self, key):
                setattr(self, key, value)
        
        Clock.schedule_once(self._build_content, 0)
    
    def _build_content(self, dt):
        """Build the progress card content"""
        self.clear_widgets()
        
        main_layout = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="8dp"
        )
        
        # Title
        title_style = theme_helper.get_text_style("subtitle")
        title_label = MDLabel(
            text=self.progress_title,
            adaptive_height=True,
            **title_style
        )
        main_layout.add_widget(title_label)
        
        # Progress bar
        progress_bar = MDProgressBar(
            value=self.progress_value,
            size_hint_y=None,
            height="4dp"
        )
        main_layout.add_widget(progress_bar)
        
        # Progress text
        if self.progress_text:
            text_style = theme_helper.get_text_style("body")
            text_label = MDLabel(
                text=self.progress_text,
                adaptive_height=True,
                **text_style
            )
            main_layout.add_widget(text_label)
        
        self.add_widget(main_layout)