"""
Task detail screen with subtasks and full information
"""
from datetime import datetime
from kivy.clock import Clock
from kivy.properties import ObjectProperty, NumericProperty
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.label import MDLabel
from kivymd.uix.textfield import MDTextField
from kivymd.uix.card import MDCard
from kivymd.uix.list import MDList, OneLineListItem, OneLineAvatarIconListItem
from kivymd.uix.selectioncontrol import MDCheckbox
from kivymd.uix.button import MDFlatButton, MDRaisedButton

from ...core.repo import task_repo, subtask_repo
from ...core.models import SubTaskCreate, SubTaskUpdate, TaskUpdate
from ...core.theme import theme_helper
from ...core.utils import format_date, format_datetime, get_priority_text, get_duration_text
from ..widgets.animated_button import AnimatedRaisedButton, AnimatedFlatButton
from ..widgets.cards import AIAnalysisCard

class TaskDetailScreen(MDScreen):
    """Screen for viewing and editing task details"""
    
    task_id = NumericProperty(0)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "task_detail"
        
        self.task = None
        self.subtasks = []
        
        Clock.schedule_once(self._build_content, 0)
    
    def _build_content(self, dt):
        """Build task detail screen content"""
        main_layout = MDBoxLayout(
            orientation="vertical",
            spacing="16dp",
            padding="16dp"
        )
        
        # Header with back button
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
        self.screen_title = MDLabel(
            text="Görev Detayı",
            adaptive_height=True,
            **title_style
        )
        header_layout.add_widget(self.screen_title)
        
        main_layout.add_widget(header_layout)
        
        # Scrollable content
        scroll = MDScrollView()
        self.content_layout = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="16dp"
        )
        scroll.add_widget(self.content_layout)
        main_layout.add_widget(scroll)
        
        # Action buttons
        action_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="8dp",
            size_hint_y=None,
            height="56dp"
        )
        
        edit_btn = AnimatedFlatButton(
            text="Düzenle",
            on_release=self._edit_task
        )
        action_layout.add_widget(edit_btn)
        
        complete_btn = AnimatedRaisedButton(
            text="Tamamla",
            on_release=self._toggle_completion
        )
        action_layout.add_widget(complete_btn)
        
        ai_btn = AnimatedFlatButton(
            text="AI Analizi",
            on_release=self._analyze_with_ai
        )
        action_layout.add_widget(ai_btn)
        
        main_layout.add_widget(action_layout)
        
        self.add_widget(main_layout)
        
        # Store references
        self.complete_btn = complete_btn
    
    def load_task(self, task_id: int):
        """Load task data"""
        self.task_id = task_id
        try:
            self.task = task_repo.get_task(task_id)
            if self.task:
                self._update_content()
            else:
                self._show_error("Görev bulunamadı")
        except Exception as e:
            print(f"Error loading task: {e}")
            self._show_error("Görev yüklenirken hata oluştu")
    
    def _update_content(self):
        """Update screen content with task data"""
        self.content_layout.clear_widgets()
        
        if not self.task:
            return
        
        # Task info card
        task_card = self._create_task_info_card()
        self.content_layout.add_widget(task_card)
        
        # Subtasks section
        subtasks_card = self._create_subtasks_card()
        self.content_layout.add_widget(subtasks_card)
        
        # Update action buttons
        self._update_action_buttons()
    
    def _create_task_info_card(self) -> MDCard:
        """Create task information card"""
        card_style = theme_helper.get_card_style()
        card = MDCard(**card_style)
        
        card_layout = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="12dp"
        )
        
        # Task title
        title_style = theme_helper.get_text_style("title")
        title_label = MDLabel(
            text=self.task.title,
            adaptive_height=True,
            **title_style
        )
        card_layout.add_widget(title_label)
        
        # Task description
        if self.task.description:
            desc_style = theme_helper.get_text_style("body")
            desc_label = MDLabel(
                text=self.task.description,
                adaptive_height=True,
                text_size=(None, None),
                **desc_style
            )
            card_layout.add_widget(desc_label)
        
        # Metadata
        metadata_items = [
            ("Oluşturulma", format_datetime(self.task.created_at)),
            ("Hedef Tarih", format_date(self.task.target_date) if self.task.target_date else "Belirtilmemiş"),
            ("Öncelik", get_priority_text(self.task.priority)),
            ("Süre", get_duration_text(self.task.duration)),
            ("Kategori", self.task.category.name if self.task.category else "Kategorisiz"),
            ("Durum", "Tamamlandı" if self.task.completed else "Devam Ediyor")
        ]
        
        if self.task.completed_at:
            metadata_items.append(("Tamamlanma", format_datetime(self.task.completed_at)))
        
        for label, value in metadata_items:
            meta_layout = MDBoxLayout(
                orientation="horizontal",
                adaptive_height=True,
                spacing="8dp"
            )
            
            label_style = theme_helper.get_text_style("caption")
            meta_label = MDLabel(
                text=f"{label}:",
                adaptive_height=True,
                size_hint_x=0.4,
                **label_style
            )
            meta_layout.add_widget(meta_label)
            
            value_style = theme_helper.get_text_style("body")
            value_label = MDLabel(
                text=value,
                adaptive_height=True,
                size_hint_x=0.6,
                **value_style
            )
            meta_layout.add_widget(value_label)
            
            card_layout.add_widget(meta_layout)
        
        # Tags
        if self.task.tags:
            tags_layout = MDBoxLayout(
                orientation="horizontal",
                adaptive_height=True,
                spacing="8dp"
            )
            
            tags_label = MDLabel(
                text="Etiketler:",
                adaptive_height=True,
                size_hint_x=0.4,
                **theme_helper.get_text_style("caption")
            )
            tags_layout.add_widget(tags_label)
            
            tags_text = ", ".join([f"#{tag.name}" for tag in self.task.tags])
            tags_value = MDLabel(
                text=tags_text,
                adaptive_height=True,
                size_hint_x=0.6,
                **theme_helper.get_text_style("body")
            )
            tags_layout.add_widget(tags_value)
            
            card_layout.add_widget(tags_layout)
        
        # Notes
        if self.task.notes:
            notes_style = theme_helper.get_text_style("subtitle")
            notes_title = MDLabel(
                text="Notlar:",
                adaptive_height=True,
                **notes_style
            )
            card_layout.add_widget(notes_title)
            
            notes_style = theme_helper.get_text_style("body")
            notes_label = MDLabel(
                text=self.task.notes,
                adaptive_height=True,
                text_size=(None, None),
                **notes_style
            )
            card_layout.add_widget(notes_label)
        
        card.add_widget(card_layout)
        return card
    
    def _create_subtasks_card(self) -> MDCard:
        """Create subtasks card"""
        card_style = theme_helper.get_card_style()
        card = MDCard(**card_style)
        
        card_layout = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="12dp"
        )
        
        # Subtasks header
        header_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="8dp"
        )
        
        subtitle_style = theme_helper.get_text_style("subtitle")
        subtasks_title = MDLabel(
            text="Alt Görevler",
            adaptive_height=True,
            **subtitle_style
        )
        header_layout.add_widget(subtasks_title)
        
        add_subtask_btn = AnimatedFlatButton(
            text="Ekle",
            on_release=self._add_subtask
        )
        header_layout.add_widget(add_subtask_btn)
        
        card_layout.add_widget(header_layout)
        
        # Subtasks list
        self.subtasks_list = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="8dp"
        )
        card_layout.add_widget(self.subtasks_list)
        
        # Add subtask input (initially hidden)
        self.add_subtask_field = MDTextField(
            hint_text="Yeni alt görev başlığı",
            **theme_helper.get_input_style()
        )
        self.add_subtask_field.opacity = 0
        self.add_subtask_field.size_hint_y = None
        self.add_subtask_field.height = 0
        card_layout.add_widget(self.add_subtask_field)
        
        # Add subtask buttons
        self.add_subtask_buttons = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="8dp"
        )
        self.add_subtask_buttons.opacity = 0
        self.add_subtask_buttons.size_hint_y = None
        self.add_subtask_buttons.height = 0
        
        cancel_subtask_btn = AnimatedFlatButton(
            text="İptal",
            on_release=self._cancel_add_subtask
        )
        self.add_subtask_buttons.add_widget(cancel_subtask_btn)
        
        save_subtask_btn = AnimatedRaisedButton(
            text="Kaydet",
            on_release=self._save_subtask
        )
        self.add_subtask_buttons.add_widget(save_subtask_btn)
        
        card_layout.add_widget(self.add_subtask_buttons)
        
        card.add_widget(card_layout)
        
        # Load subtasks
        self._load_subtasks()
        
        return card
    
    def _load_subtasks(self):
        """Load subtasks for the current task"""
        if not self.task:
            return
        
        self.subtasks_list.clear_widgets()
        
        if not self.task.subtasks:
            empty_style = theme_helper.get_text_style("body")
            empty_label = MDLabel(
                text="Alt görev yok",
                adaptive_height=True,
                **empty_style
            )
            self.subtasks_list.add_widget(empty_label)
            return
        
        for subtask in self.task.subtasks:
            subtask_layout = MDBoxLayout(
                orientation="horizontal",
                adaptive_height=True,
                spacing="8dp"
            )
            
            # Checkbox
            checkbox = MDCheckbox(
                active=subtask.completed,
                size_hint_x=None,
                width="32dp",
                on_active=lambda checkbox, active, st_id=subtask.id: self._toggle_subtask(st_id, active)
            )
            subtask_layout.add_widget(checkbox)
            
            # Subtask text
            text_style = theme_helper.get_text_style("body")
            if subtask.completed:
                text_style["text_color"] = theme_helper.get_colors()["text_secondary"]
            
            subtask_label = MDLabel(
                text=subtask.title,
                adaptive_height=True,
                **text_style
            )
            subtask_layout.add_widget(subtask_label)
            
            self.subtasks_list.add_widget(subtask_layout)
    
    def _add_subtask(self, *args):
        """Show add subtask input"""
        from kivy.animation import Animation
        
        # Show input field and buttons
        Animation(opacity=1, height="48dp", duration=0.3).start(self.add_subtask_field)
        Animation(opacity=1, height="48dp", duration=0.3).start(self.add_subtask_buttons)
        
        # Focus on input
        Clock.schedule_once(lambda dt: setattr(self.add_subtask_field, 'focus', True), 0.4)
    
    def _cancel_add_subtask(self, *args):
        """Cancel adding subtask"""
        from kivy.animation import Animation
        
        # Hide input field and buttons
        Animation(opacity=0, height=0, duration=0.3).start(self.add_subtask_field)
        Animation(opacity=0, height=0, duration=0.3).start(self.add_subtask_buttons)
        
        # Clear input
        self.add_subtask_field.text = ""
    
    def _save_subtask(self, *args):
        """Save new subtask"""
        if not self.add_subtask_field.text.strip():
            return
        
        try:
            subtask_data = SubTaskCreate(title=self.add_subtask_field.text.strip())
            subtask_repo.create_subtask(self.task_id, subtask_data)
            
            # Reload task data
            self.load_task(self.task_id)
            
            # Hide input
            self._cancel_add_subtask()
            
        except Exception as e:
            print(f"Error creating subtask: {e}")
    
    def _toggle_subtask(self, subtask_id: int, completed: bool):
        """Toggle subtask completion"""
        try:
            update_data = SubTaskUpdate(completed=completed)
            subtask_repo.update_subtask(subtask_id, update_data)
            
            # Reload task data
            self.load_task(self.task_id)
            
        except Exception as e:
            print(f"Error updating subtask: {e}")
    
    def _edit_task(self, *args):
        """Navigate to edit task screen"""
        from kivy.app import App
        app = App.get_running_app()
        
        if hasattr(app.root, 'get_screen'):
            add_screen = app.root.get_screen("add_task")
            add_screen.load_task_for_editing(self.task_id)
            app.root.current = "add_task"
    
    def _toggle_completion(self, *args):
        """Toggle task completion"""
        if not self.task:
            return
        
        try:
            update_data = TaskUpdate(completed=not self.task.completed)
            task_repo.update_task(self.task_id, update_data)
            
            # Reload task data
            self.load_task(self.task_id)
            
        except Exception as e:
            print(f"Error updating task: {e}")
    
    def _analyze_with_ai(self, *args):
        """Analyze task with AI"""
        if not self.task:
            return
        
        # Create task data for AI analysis
        task_data = [{
            "title": self.task.title,
            "description": self.task.description,
            "priority": self.task.priority,
            "duration": self.task.duration,
            "target_date": self.task.target_date.isoformat() if self.task.target_date else None,
            "completed": self.task.completed,
            "subtasks": [{"title": st.title, "completed": st.completed} for st in self.task.subtasks]
        }]
        
        # Get AI analysis
        from ...services.ai import ai_service
        analysis = ai_service.analyze_tasks(task_data)
        
        # Show analysis in a card
        ai_card = AIAnalysisCard(analysis_data=analysis)
        self.content_layout.add_widget(ai_card)
    
    def _update_action_buttons(self):
        """Update action button states"""
        if self.task:
            if self.task.completed:
                self.complete_btn.text = "Yeniden Aç"
            else:
                self.complete_btn.text = "Tamamla"
    
    def _show_error(self, message: str):
        """Show error message"""
        self.content_layout.clear_widgets()
        
        error_style = theme_helper.get_text_style("body")
        error_label = MDLabel(
            text=message,
            adaptive_height=True,
            halign="center",
            **error_style
        )
        self.content_layout.add_widget(error_label)
    
    def _go_back(self, *args):
        """Go back to previous screen"""
        from kivy.app import App
        app = App.get_running_app()
        if hasattr(app.root, 'current'):
            app.root.current = "home"
    
    def load_task(self, task_id: int):
        """Public method to load task"""
        self.task_id = task_id
        Clock.schedule_once(lambda dt: self._load_task_data(), 0)
    
    def _load_task_data(self):
        """Load task data from database"""
        try:
            self.task = task_repo.get_task(self.task_id)
            if self.task:
                self.screen_title.text = f"Görev: {self.task.title}"
                self._update_content()
            else:
                self._show_error("Görev bulunamadı")
        except Exception as e:
            print(f"Error loading task: {e}")
            self._show_error("Görev yüklenirken hata oluştu")