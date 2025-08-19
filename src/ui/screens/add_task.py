"""
Add/Edit task screen
"""
from datetime import date, datetime, timedelta
from kivy.clock import Clock
from kivy.properties import ObjectProperty, StringProperty, BooleanProperty
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.selectioncontrol import MDCheckbox
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.pickers import MDDatePicker
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.gridlayout import MDGridLayout
from kivymd.uix.chip import MDChip
from kivymd.uix.label import MDLabel

from ...core.repo import task_repo, category_repo, tag_repo
from ...core.models import TaskCreate, TaskUpdate
from ...core.theme import theme_helper
from ...core.notifications import notification_service
from ..widgets.animated_button import AnimatedRaisedButton, AnimatedFlatButton

class AddTaskScreen(MDScreen):
    """Screen for adding or editing tasks"""
    
    task_id = ObjectProperty(None)  # None for new task, ID for editing
    is_edit_mode = BooleanProperty(False)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "add_task"
        
        # Form data
        self.selected_category_id = None
        self.selected_tag_ids = []
        self.selected_date = None
        self.selected_priority = "medium"
        self.selected_duration = "short"
        
        # UI references
        self.title_field = None
        self.description_field = None
        self.notes_field = None
        self.date_button = None
        self.category_button = None
        self.priority_button = None
        self.duration_button = None
        
        Clock.schedule_once(self._build_content, 0)
    
    def _build_content(self, dt):
        """Build add task screen content"""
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
        
        # Back button
        back_btn = AnimatedFlatButton(
            text="Geri",
            on_release=self._go_back
        )
        header_layout.add_widget(back_btn)
        
        # Title
        title_style = theme_helper.get_text_style("title")
        title_text = "Görev Düzenle" if self.is_edit_mode else "Yeni Görev"
        title_label = MDLabel(
            text=title_text,
            adaptive_height=True,
            **title_style
        )
        header_layout.add_widget(title_label)
        
        main_layout.add_widget(header_layout)
        
        # Scrollable form
        scroll = MDScrollView()
        form_layout = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="16dp"
        )
        
        # Task title
        input_style = theme_helper.get_input_style()
        self.title_field = MDTextField(
            hint_text="Görev başlığı",
            required=True,
            **input_style
        )
        form_layout.add_widget(self.title_field)
        
        # Task description
        self.description_field = MDTextField(
            hint_text="Açıklama (isteğe bağlı)",
            multiline=True,
            **input_style
        )
        form_layout.add_widget(self.description_field)
        
        # Date selection
        date_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="8dp"
        )
        
        date_label = MDLabel(
            text="Hedef Tarih:",
            adaptive_height=True,
            size_hint_x=0.3,
            **theme_helper.get_text_style("body")
        )
        date_layout.add_widget(date_label)
        
        self.date_button = MDFlatButton(
            text="Tarih Seç",
            on_release=self._show_date_picker,
            size_hint_x=0.7
        )
        date_layout.add_widget(self.date_button)
        
        form_layout.add_widget(date_layout)
        
        # Category selection
        category_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="8dp"
        )
        
        category_label = MDLabel(
            text="Kategori:",
            adaptive_height=True,
            size_hint_x=0.3,
            **theme_helper.get_text_style("body")
        )
        category_layout.add_widget(category_label)
        
        self.category_button = MDFlatButton(
            text="Kategori Seç",
            on_release=self._show_category_menu,
            size_hint_x=0.7
        )
        category_layout.add_widget(self.category_button)
        
        form_layout.add_widget(category_layout)
        
        # Priority selection
        priority_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="8dp"
        )
        
        priority_label = MDLabel(
            text="Öncelik:",
            adaptive_height=True,
            size_hint_x=0.3,
            **theme_helper.get_text_style("body")
        )
        priority_layout.add_widget(priority_label)
        
        self.priority_button = MDFlatButton(
            text="Orta",
            on_release=self._show_priority_menu,
            size_hint_x=0.7
        )
        priority_layout.add_widget(self.priority_button)
        
        form_layout.add_widget(priority_layout)
        
        # Duration selection
        duration_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="8dp"
        )
        
        duration_label = MDLabel(
            text="Süre:",
            adaptive_height=True,
            size_hint_x=0.3,
            **theme_helper.get_text_style("body")
        )
        duration_layout.add_widget(duration_label)
        
        self.duration_button = MDFlatButton(
            text="Kısa Vade",
            on_release=self._show_duration_menu,
            size_hint_x=0.7
        )
        duration_layout.add_widget(self.duration_button)
        
        form_layout.add_widget(duration_layout)
        
        # Notes
        self.notes_field = MDTextField(
            hint_text="Notlar (isteğe bağlı)",
            multiline=True,
            **input_style
        )
        form_layout.add_widget(self.notes_field)
        
        # Tag chips area
        tags_label = MDLabel(
            text="Etiketler:",
            adaptive_height=True,
            **theme_helper.get_text_style("body")
        )
        form_layout.add_widget(tags_label)
        
        self.tags_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="8dp"
        )
        form_layout.add_widget(self.tags_layout)
        
        scroll.add_widget(form_layout)
        main_layout.add_widget(scroll)
        
        # Action buttons
        button_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="16dp",
            size_hint_y=None,
            height="56dp"
        )
        
        cancel_btn = AnimatedFlatButton(
            text="İptal",
            on_release=self._go_back,
            size_hint_x=0.4
        )
        button_layout.add_widget(cancel_btn)
        
        save_text = "Güncelle" if self.is_edit_mode else "Kaydet"
        save_btn = AnimatedRaisedButton(
            text=save_text,
            on_release=self._save_task,
            size_hint_x=0.6
        )
        button_layout.add_widget(save_btn)
        
        main_layout.add_widget(button_layout)
        
        self.add_widget(main_layout)
        
        # Load initial data
        self._load_categories()
        self._load_tags()
    
    def _load_categories(self):
        """Load available categories"""
        try:
            self.categories = category_repo.get_all_categories()
        except Exception as e:
            print(f"Error loading categories: {e}")
            self.categories = []
    
    def _load_tags(self):
        """Load available tags"""
        try:
            self.tags = tag_repo.get_all_tags()
            self._update_tag_chips()
        except Exception as e:
            print(f"Error loading tags: {e}")
            self.tags = []
    
    def _update_tag_chips(self):
        """Update tag selection chips"""
        self.tags_layout.clear_widgets()
        
        for tag in self.tags:
            chip = MDChip(
                text=f"#{tag.name}",
                check=tag.id in self.selected_tag_ids,
                on_release=lambda x, tag_id=tag.id: self._toggle_tag(tag_id)
            )
            self.tags_layout.add_widget(chip)
    
    def _toggle_tag(self, tag_id):
        """Toggle tag selection"""
        if tag_id in self.selected_tag_ids:
            self.selected_tag_ids.remove(tag_id)
        else:
            self.selected_tag_ids.append(tag_id)
        
        self._update_tag_chips()
    
    def _show_date_picker(self, *args):
        """Show date picker dialog"""
        date_picker = MDDatePicker(
            min_date=date.today(),
            max_date=date.today() + timedelta(days=365*2)
        )
        date_picker.bind(on_save=self._on_date_selected)
        date_picker.open()
    
    def _on_date_selected(self, instance, value, date_range):
        """Handle date selection"""
        self.selected_date = value
        from ...core.utils import format_date
        self.date_button.text = format_date(value)
    
    def _show_category_menu(self, *args):
        """Show category selection menu"""
        menu_items = []
        for category in self.categories:
            menu_items.append({
                "text": category.name,
                "on_release": lambda x, cat_id=category.id, cat_name=category.name: self._select_category(cat_id, cat_name)
            })
        
        if menu_items:
            menu = MDDropdownMenu(
                caller=self.category_button,
                items=menu_items,
                width_mult=4
            )
            menu.open()
    
    def _select_category(self, category_id, category_name):
        """Select a category"""
        self.selected_category_id = category_id
        self.category_button.text = category_name
    
    def _show_priority_menu(self, *args):
        """Show priority selection menu"""
        priorities = [
            ("low", "Düşük"),
            ("medium", "Orta"),
            ("high", "Yüksek")
        ]
        
        menu_items = []
        for priority_key, priority_text in priorities:
            menu_items.append({
                "text": priority_text,
                "on_release": lambda x, key=priority_key, text=priority_text: self._select_priority(key, text)
            })
        
        menu = MDDropdownMenu(
            caller=self.priority_button,
            items=menu_items,
            width_mult=4
        )
        menu.open()
    
    def _select_priority(self, priority_key, priority_text):
        """Select priority level"""
        self.selected_priority = priority_key
        self.priority_button.text = priority_text
    
    def _show_duration_menu(self, *args):
        """Show duration selection menu"""
        durations = [
            ("short", "Kısa Vade"),
            ("medium", "Orta Vade"),
            ("long", "Uzun Vade")
        ]
        
        menu_items = []
        for duration_key, duration_text in durations:
            menu_items.append({
                "text": duration_text,
                "on_release": lambda x, key=duration_key, text=duration_text: self._select_duration(key, text)
            })
        
        menu = MDDropdownMenu(
            caller=self.duration_button,
            items=menu_items,
            width_mult=4
        )
        menu.open()
    
    def _select_duration(self, duration_key, duration_text):
        """Select duration"""
        self.selected_duration = duration_key
        self.duration_button.text = duration_text
    
    def _save_task(self, *args):
        """Save the task"""
        # Validate required fields
        if not self.title_field.text.strip():
            self.title_field.error = True
            self.title_field.helper_text = "Başlık gerekli"
            return
        
        try:
            if self.is_edit_mode and self.task_id:
                # Update existing task
                update_data = TaskUpdate(
                    title=self.title_field.text.strip(),
                    description=self.description_field.text.strip() or None,
                    target_date=self.selected_date,
                    priority=self.selected_priority,
                    duration=self.selected_duration,
                    notes=self.notes_field.text.strip() or None,
                    category_id=self.selected_category_id
                )
                
                task_repo.update_task(self.task_id, update_data)
            else:
                # Create new task
                task_data = TaskCreate(
                    title=self.title_field.text.strip(),
                    description=self.description_field.text.strip() or None,
                    target_date=self.selected_date,
                    priority=self.selected_priority,
                    duration=self.selected_duration,
                    notes=self.notes_field.text.strip() or None,
                    category_id=self.selected_category_id,
                    tag_ids=self.selected_tag_ids
                )
                
                new_task = task_repo.create_task(task_data)
                
                # Schedule reminder if target date is set
                if self.selected_date:
                    notification_service.schedule_task_reminder(new_task.id)
            
            # Go back to home screen
            self._go_back()
            
        except Exception as e:
            print(f"Error saving task: {e}")
            # Show error message to user
            self.title_field.error = True
            self.title_field.helper_text = "Kaydetme hatası"
    
    def _go_back(self, *args):
        """Go back to home screen"""
        from kivy.app import App
        app = App.get_running_app()
        if hasattr(app.root, 'current'):
            app.root.current = "home"
            
            # Refresh home screen
            home_screen = app.root.get_screen("home")
            if hasattr(home_screen, 'refresh_all_tabs'):
                home_screen.refresh_all_tabs()
    
    def load_task_for_editing(self, task_id: int):
        """Load task data for editing"""
        try:
            task = task_repo.get_task(task_id)
            if task:
                self.task_id = task_id
                self.is_edit_mode = True
                
                # Populate form fields
                self.title_field.text = task.title
                self.description_field.text = task.description or ""
                self.notes_field.text = task.notes or ""
                
                self.selected_date = task.target_date
                if task.target_date:
                    from ...core.utils import format_date
                    self.date_button.text = format_date(task.target_date)
                
                self.selected_priority = task.priority
                from ...core.utils import get_priority_text
                self.priority_button.text = get_priority_text(task.priority)
                
                self.selected_duration = task.duration
                from ...core.utils import get_duration_text
                self.duration_button.text = get_duration_text(task.duration)
                
                if task.category:
                    self.selected_category_id = task.category.id
                    self.category_button.text = task.category.name
                
                self.selected_tag_ids = [tag.id for tag in task.tags]
                self._update_tag_chips()
                
        except Exception as e:
            print(f"Error loading task for editing: {e}")
    
    def reset_form(self):
        """Reset form to default state"""
        self.task_id = None
        self.is_edit_mode = False
        
        if self.title_field:
            self.title_field.text = ""
            self.title_field.error = False
        
        if self.description_field:
            self.description_field.text = ""
        
        if self.notes_field:
            self.notes_field.text = ""
        
        self.selected_category_id = None
        self.selected_tag_ids = []
        self.selected_date = None
        self.selected_priority = "medium"
        self.selected_duration = "short"
        
        if self.date_button:
            self.date_button.text = "Tarih Seç"
        
        if self.category_button:
            self.category_button.text = "Kategori Seç"
        
        if self.priority_button:
            self.priority_button.text = "Orta"
        
        if self.duration_button:
            self.duration_button.text = "Kısa Vade"
    
    def on_enter(self):
        """Called when screen is entered"""
        if not self.is_edit_mode:
            self.reset_form()