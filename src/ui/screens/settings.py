"""
Settings screen for app configuration
"""
from kivy.clock import Clock
from kivy.properties import BooleanProperty
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard
from kivymd.uix.switch import MDSwitch
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton

from ...core.theme import theme_helper
from ...core.settings import settings
from ...services.ai import ai_service
from ...services.sync_supabase import supabase_service
from ..widgets.animated_button import AnimatedFlatButton, AnimatedRaisedButton

class SettingsScreen(MDScreen):
    """Screen for app settings and configuration"""
    
    dark_theme_enabled = BooleanProperty(False)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "settings"
        
        Clock.schedule_once(self._build_content, 0)
    
    def _build_content(self, dt):
        """Build settings screen content"""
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
            text="Ayarlar",
            adaptive_height=True,
            **title_style
        )
        header_layout.add_widget(title_label)
        
        main_layout.add_widget(header_layout)
        
        # Scrollable settings
        scroll = MDScrollView()
        settings_layout = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="16dp"
        )
        
        # Theme settings
        theme_card = self._create_theme_card()
        settings_layout.add_widget(theme_card)
        
        # Notification settings
        notification_card = self._create_notification_card()
        settings_layout.add_widget(notification_card)
        
        # AI settings
        ai_card = self._create_ai_card()
        settings_layout.add_widget(ai_card)
        
        # Sync settings
        sync_card = self._create_sync_card()
        settings_layout.add_widget(sync_card)
        
        # About card
        about_card = self._create_about_card()
        settings_layout.add_widget(about_card)
        
        scroll.add_widget(settings_layout)
        main_layout.add_widget(scroll)
        
        self.add_widget(main_layout)
    
    def _create_theme_card(self) -> MDCard:
        """Create theme settings card"""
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
            text="🎨 Tema Ayarları",
            adaptive_height=True,
            **title_style
        )
        card_layout.add_widget(title_label)
        
        # Dark theme toggle
        theme_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="8dp"
        )
        
        theme_label = MDLabel(
            text="Karanlık Tema",
            adaptive_height=True,
            **theme_helper.get_text_style("body")
        )
        theme_layout.add_widget(theme_label)
        
        self.theme_switch = MDSwitch(
            active=self.dark_theme_enabled,
            on_active=self._toggle_theme
        )
        theme_layout.add_widget(self.theme_switch)
        
        card_layout.add_widget(theme_layout)
        card.add_widget(card_layout)
        return card
    
    def _create_notification_card(self) -> MDCard:
        """Create notification settings card"""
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
            text="🔔 Bildirim Ayarları",
            adaptive_height=True,
            **title_style
        )
        card_layout.add_widget(title_label)
        
        # Notification toggle
        notif_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="8dp"
        )
        
        notif_label = MDLabel(
            text="Bildirimleri Etkinleştir",
            adaptive_height=True,
            **theme_helper.get_text_style("body")
        )
        notif_layout.add_widget(notif_label)
        
        notif_switch = MDSwitch(
            active=True,
            on_active=self._toggle_notifications
        )
        notif_layout.add_widget(notif_switch)
        
        card_layout.add_widget(notif_layout)
        
        # Reminder hours before
        reminder_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="8dp"
        )
        
        reminder_label = MDLabel(
            text="Kaç saat önceden hatırlat:",
            adaptive_height=True,
            size_hint_x=0.6,
            **theme_helper.get_text_style("body")
        )
        reminder_layout.add_widget(reminder_label)
        
        input_style = theme_helper.get_input_style()
        self.reminder_hours_field = MDTextField(
            text="24",
            input_filter="int",
            size_hint_x=0.4,
            **input_style
        )
        reminder_layout.add_widget(self.reminder_hours_field)
        
        card_layout.add_widget(reminder_layout)
        
        card.add_widget(card_layout)
        return card
    
    def _create_ai_card(self) -> MDCard:
        """Create AI settings card"""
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
            text="🤖 Yapay Zeka Ayarları",
            adaptive_height=True,
            **title_style
        )
        card_layout.add_widget(title_label)
        
        # API status
        status_text = "✅ API Anahtarı Mevcut" if settings.has_openai_api else "❌ API Anahtarı Yok"
        status_style = theme_helper.get_text_style("body")
        status_label = MDLabel(
            text=status_text,
            adaptive_height=True,
            **status_style
        )
        card_layout.add_widget(status_label)
        
        # Test AI button
        test_btn = AnimatedFlatButton(
            text="AI Bağlantısını Test Et",
            on_release=self._test_ai_connection
        )
        card_layout.add_widget(test_btn)
        
        card.add_widget(card_layout)
        return card
    
    def _create_sync_card(self) -> MDCard:
        """Create sync settings card"""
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
            text="☁️ Senkronizasyon",
            adaptive_height=True,
            **title_style
        )
        card_layout.add_widget(title_label)
        
        # Sync status
        supabase_status = "✅ Supabase Bağlı" if settings.has_supabase_config else "❌ Supabase Yapılandırılmamış"
        status_style = theme_helper.get_text_style("body")
        status_label = MDLabel(
            text=supabase_status,
            adaptive_height=True,
            **status_style
        )
        card_layout.add_widget(status_label)
        
        # Manual sync button
        sync_btn = AnimatedFlatButton(
            text="Manuel Senkronizasyon",
            on_release=self._manual_sync,
            disabled=not settings.has_supabase_config
        )
        card_layout.add_widget(sync_btn)
        
        card.add_widget(card_layout)
        return card
    
    def _create_about_card(self) -> MDCard:
        """Create about card"""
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
            text="ℹ️ Uygulama Hakkında",
            adaptive_height=True,
            **title_style
        )
        card_layout.add_widget(title_label)
        
        # App info
        info_items = [
            "Görev Yöneticisi v1.0",
            "Kivy + KivyMD ile geliştirildi",
            "Çapraz platform desteği",
            "Yapay zeka entegrasyonu",
            "Bulut senkronizasyonu"
        ]
        
        for info in info_items:
            info_style = theme_helper.get_text_style("body")
            info_label = MDLabel(
                text=f"• {info}",
                adaptive_height=True,
                **info_style
            )
            card_layout.add_widget(info_label)
        
        card.add_widget(card_layout)
        return card
    
    def _toggle_theme(self, switch, active):
        """Toggle dark/light theme"""
        self.dark_theme_enabled = active
        
        # Update app theme
        from kivy.app import App
        app = App.get_running_app()
        if hasattr(app, 'theme_cls'):
            app.theme_cls.theme_style = "Dark" if active else "Light"
    
    def _toggle_notifications(self, switch, active):
        """Toggle notifications"""
        # Save notification preference
        print(f"Notifications {'enabled' if active else 'disabled'}")
    
    def _test_ai_connection(self, *args):
        """Test AI connection"""
        try:
            # Test with dummy data
            test_data = [{
                "title": "Test görevi",
                "priority": "medium",
                "duration": "short",
                "completed": False
            }]
            
            analysis = ai_service.analyze_tasks(test_data)
            
            # Show success message
            self._show_message("✅ AI bağlantısı başarılı!")
            
        except Exception as e:
            print(f"AI test error: {e}")
            self._show_message("❌ AI bağlantısı başarısız")
    
    def _manual_sync(self, *args):
        """Perform manual sync"""
        try:
            if supabase_service.is_enabled():
                # Get all tasks and sync
                from ...core.models import TaskFilter
                tasks = task_repo.get_tasks(TaskFilter())
                
                success = supabase_service.sync_tasks_to_cloud(tasks)
                
                if success:
                    self._show_message("✅ Senkronizasyon başarılı!")
                else:
                    self._show_message("❌ Senkronizasyon başarısız")
            else:
                self._show_message("❌ Bulut servisi yapılandırılmamış")
                
        except Exception as e:
            print(f"Sync error: {e}")
            self._show_message("❌ Senkronizasyon hatası")
    
    def _show_message(self, message: str):
        """Show a temporary message"""
        # For now, just print - in a full implementation, 
        # this would show a snackbar or toast
        print(message)
    
    def _go_back(self, *args):
        """Go back to home screen"""
        from kivy.app import App
        app = App.get_running_app()
        if hasattr(app.root, 'current'):
            app.root.current = "home"