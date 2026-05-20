from tkinter import ttk

class Theme:
    COLORS = {
        "primary": "#1E40AF",
        "secondary": "#1D4ED8",
        "accent": "#4338CA",
        "background": "#F8FAFC",
        "background_page": "#F1F5F9",
        "white": "#FFFFFF",
        "sidebar_bg": "#0F172A",
        "sidebar_hover_bg": "#1E293B", 
        "sidebar_active_bg": "#1E40AF", 
        "text_light": "#FFFFFF",
        "text_dark": "#0F172A",
        "text_muted": "#64748B",
        "success": "#15803D",
        "error": "#B91C1C",
        "warning": "#B45309",
        "border": "#E2E8F0",
        
        "card_bg": "#FFFFFF",
        "divider": "#E2E8F0",
        "icon_muted": "#94A3B8",
        "input_border": "#E2E8F0",
        "input_focus": "#1E40AF",
        "table_header_bg": "#F1F5F9",
        "table_header_fg": "#1E293B",
        "table_row_even": "#FFFFFF",
        "table_row_odd": "#F8FAFC",
        
        "stat_blue": "#6366F1",
        "stat_green": "#10B981",
        "stat_amber": "#F59E0B",
        "stat_pink": "#EC4899",
        "stat_clock": "#38BDF8",
        
        "scrollbar_bg": "#CBD5E1",
        
        "present": "#22C55E",
        "absent": "#EF4444"
    }

    FONTS = {
        "default": ("Inter", 10),
        "header": ("Inter", 11, "bold"),
        "title": ("Inter", 24, "bold"), 
        "sidebar": ("Inter", 10, "bold"),
        "user_name": ("Inter", 10, "bold"),
        "hero": ("Inter", 22, "bold")
    }

    @staticmethod
    def apply_styles():
        # global ttk configurations
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure("Vertical.TScrollbar", gripcount=0,
                        background=Theme.COLORS["scrollbar_bg"], 
                        darkcolor=Theme.COLORS["scrollbar_bg"], 
                        lightcolor=Theme.COLORS["scrollbar_bg"],
                        troughcolor=Theme.COLORS["background"], 
                        bordercolor=Theme.COLORS["background"], arrowsize=10)
        
        style.configure("Treeview", 
                        font=Theme.FONTS["default"], 
                        rowheight=42,
                        background=Theme.COLORS["table_row_even"],
                        fieldbackground=Theme.COLORS["table_row_even"],
                        borderwidth=0)
        
        style.configure("Treeview.Heading", 
                        font=("Inter", 10, "bold"), 
                        background=Theme.COLORS["table_header_bg"], 
                        foreground=Theme.COLORS["table_header_fg"],
                        padding=(10, 15),
                        relief="flat")
        
        style.map("Treeview.Heading", background=[('active', Theme.COLORS["border"])])
        style.map("Treeview", background=[('selected', Theme.COLORS["primary"])])
        
        style.configure("TEntry", padding=10, relief="flat")
        style.configure("TCombobox", padding=10, relief="flat")


