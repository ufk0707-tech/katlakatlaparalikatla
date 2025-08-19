"""
Custom animated button widgets with proper property definitions
"""
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.properties import NumericProperty, StringProperty, BooleanProperty, ObjectProperty
from kivy.uix.behaviors import ButtonBehavior
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
from kivymd.uix.label import MDLabel

from ...core.theme import theme_helper

class AnimatedButton(ButtonBehavior, MDBoxLayout):
    """Custom animated button with scale properties"""
    
    # Animation properties - defined in this class to avoid AttributeError
    scale_x = NumericProperty(1.0)
    scale_y = NumericProperty(1.0)
    
    # Button properties
    button_color = StringProperty("#2196F3")
    text_color = StringProperty("#FFFFFF")
    button_text = StringProperty("")
    icon = StringProperty("")
    
    # State properties
    is_loading = BooleanProperty(False)
    enabled = BooleanProperty(True)
    
    # Callback
    on_press_callback = ObjectProperty(None)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "horizontal"
        self.adaptive_height = True
        self.spacing = "8dp"
        self.padding = "12dp"
        
        # Apply initial styling
        self._setup_styling()
        
        # Bind properties for updates
        self.bind(
            scale_x=self._update_transform,
            scale_y=self._update_transform,
            button_color=self._update_styling,
            text_color=self._update_styling
        )
    
    def _setup_styling(self):
        """Setup initial button styling"""
        # Convert hex color to rgba if needed
        try:
            rgba_color = theme_helper.hex_to_rgba(self.button_color)
            self.md_bg_color = rgba_color
        except:
            self.md_bg_color = theme_helper.hex_to_rgba("#2196F3")
    
    def _update_transform(self, *args):
        """Update widget transform based on scale properties"""
        # This will be handled by the canvas when scale properties change
        pass
    
    def _update_styling(self, *args):
        """Update button styling when properties change"""
        self._setup_styling()
    
    def on_press(self):
        """Handle button press with animation"""
        if not self.enabled or self.is_loading:
            return
        
        # Scale down animation
        anim_down = Animation(scale_x=0.95, scale_y=0.95, duration=0.1)
        anim_up = Animation(scale_x=1.0, scale_y=1.0, duration=0.1)
        
        anim_down.bind(on_complete=lambda *args: anim_up.start(self))
        anim_down.start(self)
        
        # Call callback if provided
        if self.on_press_callback:
            Clock.schedule_once(lambda dt: self.on_press_callback(), 0.1)
    
    def set_loading(self, loading: bool):
        """Set loading state"""
        self.is_loading = loading
        self.enabled = not loading
    
    def pulse_animation(self):
        """Create a pulse animation effect"""
        if self.is_loading:
            return
        
        anim = Animation(scale_x=1.1, scale_y=1.1, duration=0.2)
        anim += Animation(scale_x=1.0, scale_y=1.0, duration=0.2)
        anim.start(self)

class AnimatedRaisedButton(MDRaisedButton):
    """Animated version of MDRaisedButton"""
    
    # Animation properties
    scale_x = NumericProperty(1.0)
    scale_y = NumericProperty(1.0)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Bind animation properties
        self.bind(
            scale_x=self._update_transform,
            scale_y=self._update_transform
        )
    
    def _update_transform(self, *args):
        """Update transform matrix"""
        pass
    
    def on_press(self):
        """Animated press effect"""
        super().on_press()
        
        # Scale animation
        anim_down = Animation(scale_x=0.95, scale_y=0.95, duration=0.1)
        anim_up = Animation(scale_x=1.0, scale_y=1.0, duration=0.1)
        
        anim_down.bind(on_complete=lambda *args: anim_up.start(self))
        anim_down.start(self)

class AnimatedFlatButton(MDFlatButton):
    """Animated version of MDFlatButton"""
    
    # Animation properties
    scale_x = NumericProperty(1.0)
    scale_y = NumericProperty(1.0)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Bind animation properties
        self.bind(
            scale_x=self._update_transform,
            scale_y=self._update_transform
        )
    
    def _update_transform(self, *args):
        """Update transform matrix"""
        pass
    
    def on_press(self):
        """Animated press effect"""
        super().on_press()
        
        # Scale animation
        anim_down = Animation(scale_x=0.95, scale_y=0.95, duration=0.1)
        anim_up = Animation(scale_x=1.0, scale_y=1.0, duration=0.1)
        
        anim_down.bind(on_complete=lambda *args: anim_up.start(self))
        anim_down.start(self)

class AnimatedIconButton(MDIconButton):
    """Animated version of MDIconButton"""
    
    # Animation properties
    scale_x = NumericProperty(1.0)
    scale_y = NumericProperty(1.0)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Bind animation properties
        self.bind(
            scale_x=self._update_transform,
            scale_y=self._update_transform
        )
    
    def _update_transform(self, *args):
        """Update transform matrix"""
        pass
    
    def on_press(self):
        """Animated press effect"""
        super().on_press()
        
        # Rotation animation for icon buttons
        anim = Animation(scale_x=1.2, scale_y=1.2, duration=0.1)
        anim += Animation(scale_x=1.0, scale_y=1.0, duration=0.1)
        anim.start(self)