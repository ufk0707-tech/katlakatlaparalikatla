"""
Theme helper for consistent styling across the application
"""
from typing import Dict, Any, Tuple

class ThemeHelper:
    """Helper class for theme management and consistent styling"""
    
    def __init__(self):
        self.light_colors = {
            "primary": "#2196F3",
            "primary_variant": "#1976D2",
            "secondary": "#03DAC6",
            "background": "#FFFFFF",
            "surface": "#FFFFFF",
            "error": "#F44336",
            "on_primary": "#FFFFFF",
            "on_secondary": "#000000",
            "on_background": "#000000",
            "on_surface": "#000000",
            "on_error": "#FFFFFF",
            "text_primary": "#212121",
            "text_secondary": "#757575",
            "divider": "#BDBDBD"
        }
        
        self.dark_colors = {
            "primary": "#BB86FC",
            "primary_variant": "#3700B3",
            "secondary": "#03DAC6",
            "background": "#121212",
            "surface": "#1E1E1E",
            "error": "#CF6679",
            "on_primary": "#000000",
            "on_secondary": "#000000",
            "on_background": "#FFFFFF",
            "on_surface": "#FFFFFF",
            "on_error": "#000000",
            "text_primary": "#FFFFFF",
            "text_secondary": "#B3B3B3",
            "divider": "#373737"
        }
    
    def hex_to_rgba(self, hex_color: str, alpha: float = 1.0) -> Tuple[float, float, float, float]:
        """Convert hex color to RGBA tuple (0-1 range for Kivy)"""
        hex_color = hex_color.lstrip('#')
        if len(hex_color) != 6:
            raise ValueError(f"Invalid hex color: {hex_color}")
        
        r = int(hex_color[0:2], 16) / 255.0
        g = int(hex_color[2:4], 16) / 255.0
        b = int(hex_color[4:6], 16) / 255.0
        
        return (r, g, b, alpha)
    
    def get_colors(self, is_dark_theme: bool = False) -> Dict[str, str]:
        """Get color palette based on theme"""
        return self.dark_colors if is_dark_theme else self.light_colors
    
    def get_input_style(self, is_dark_theme: bool = False) -> Dict[str, Any]:
        """Get input field styling for MDTextField"""
        colors = self.get_colors(is_dark_theme)
        
        return {
            "mode": "line",
            "line_color_normal": colors["divider"],
            "line_color_focus": colors["primary"],
            "text_color_normal": colors["text_primary"],
            "text_color_focus": colors["text_primary"],
            "hint_text_color_normal": colors["text_secondary"],
            "hint_text_color_focus": colors["primary"]
        }
    
    def get_card_style(self, is_dark_theme: bool = False) -> Dict[str, Any]:
        """Get card styling for MDCard"""
        colors = self.get_colors(is_dark_theme)
        
        return {
            "md_bg_color": colors["surface"],
            "radius": [8, 8, 8, 8],
            "padding": "16dp",
            "elevation": 2,
            "shadow_radius": 4,
            "shadow_offset": (0, 2)
        }
    
    def get_text_style(self, kind: str, is_dark_theme: bool = False) -> Dict[str, Any]:
        """Get text styling based on text type"""
        colors = self.get_colors(is_dark_theme)
        
        styles = {
            "title": {
                "font_size": "24sp",
                "theme_text_color": "Custom",
                "text_color": colors["text_primary"],
                "font_name": "Roboto-Medium"
            },
            "subtitle": {
                "font_size": "18sp",
                "theme_text_color": "Custom", 
                "text_color": colors["text_primary"],
                "font_name": "Roboto-Medium"
            },
            "body": {
                "font_size": "14sp",
                "theme_text_color": "Custom",
                "text_color": colors["text_primary"],
                "font_name": "Roboto-Regular"
            },
            "caption": {
                "font_size": "12sp",
                "theme_text_color": "Custom",
                "text_color": colors["text_secondary"],
                "font_name": "Roboto-Regular"
            }
        }
        
        return styles.get(kind, styles["body"])
    
    def get_button_style(self, style_type: str = "raised", is_dark_theme: bool = False) -> Dict[str, Any]:
        """Get button styling"""
        colors = self.get_colors(is_dark_theme)
        
        if style_type == "raised":
            return {
                "md_bg_color": colors["primary"],
                "theme_text_color": "Custom",
                "text_color": colors["on_primary"],
                "elevation": 2
            }
        elif style_type == "flat":
            return {
                "md_bg_color": "transparent",
                "theme_text_color": "Custom",
                "text_color": colors["primary"],
                "elevation": 0
            }
        else:  # icon button
            return {
                "theme_icon_color": "Custom",
                "icon_color": colors["primary"]
            }
    
    def get_fab_style(self, is_dark_theme: bool = False) -> Dict[str, Any]:
        """Get floating action button styling"""
        colors = self.get_colors(is_dark_theme)
        
        return {
            "md_bg_color": colors["secondary"],
            "theme_icon_color": "Custom",
            "icon_color": colors["on_secondary"]
        }
    
    def get_app_bar_style(self, is_dark_theme: bool = False) -> Dict[str, Any]:
        """Get app bar styling"""
        colors = self.get_colors(is_dark_theme)
        
        return {
            "md_bg_color": colors["primary"],
            "specific_text_color": colors["on_primary"]
        }

# Global theme helper instance
theme_helper = ThemeHelper()