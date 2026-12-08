# ==============================================================================
# TAXI BOOKING SYSTEM - GUI MODULE (gui.py)
# Clean White & Royal Blue Design | Sidebar Navigation | Interactive Selection
# Simple OpenStreetMap Integration (tkintermapview) with Safe Canvas Fallback
# ==============================================================================

import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk

try:
    import tkintermapview
    HAS_MAPVIEW = True
except Exception:
    HAS_MAPVIEW = False

import database as db
import functions as fn

# ----------------- Theme Palette Configuration -----------------
THEME = {
    "bg_main": "#F8FAFC",          # Clean slate canvas
    "bg_card": "#FFFFFF",          # Pure white card surface
    "bg_soft": "#F1F5F9",          # Subtle light slate surface
    "bg_tint": "#EFF6FF",          # Soft royal blue tint (selected state)
    "bg_input": "#F8FAFC",         # Input background
    "primary": "#1D4ED8",          # Corporate royal blue
    "primary_hover": "#1E40AF",    # Darker blue hover
    "accent_blue": "#0284C7",      # Sky blue accent
    "text_main": "#0F172A",        # Deep charcoal typography
    "text_muted": "#64748B",       # Muted slate text
    "border": "#E2E8F0",           # Subtle border
    "border_blue": "#93C5FD",      # Highlight border
    "success": "#059669",          # Forest green
    "success_bg": "#ECFDF5",
    "warning": "#D97706",          # Amber
    "warning_bg": "#FFFBEB",
    "danger": "#DC2626",           # Crimson red
    "danger_bg": "#FEF2F2",
}

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


# ==============================================================================
# SIMPLE REUSABLE MAP WIDGET (OpenStreetMap + Canvas Fallback)
# ==============================================================================
class SimpleRouteMap(ctk.CTkFrame):
    """
    Lightweight map widget displaying Kathmandu & Lalitpur pickup/dropoff pins
    and a direct route path. Uses tkintermapview when available and falls back
    cleanly to a coordinate Canvas if offline or unavailable.
    """

    def __init__(self, master, on_map_click=None, height=340):
        super().__init__(
            master,
            fg_color=THEME["bg_soft"],
            corner_radius=10,
            border_width=1,
            border_color=THEME["border"],
            height=height,
        )
        self.on_map_click = on_map_click
        self.map_widget = None
        self.canvas = None
        self.markers = []
        self.path_obj = None

        self.pack_propagate(False)
        self._build_map()

    def _build_map(self):
        if HAS_MAPVIEW:
            try:
                self.map_widget = tkintermapview.TkinterMapView(
                    self, corner_radius=8
                )
                self.map_widget.pack(fill="both", expand=True, padx=2, pady=2)
                # Center on Kathmandu Valley
                self.map_widget.set_position(27.6950, 85.3200)
                self.map_widget.set_zoom(12)
                if self.on_map_click:
                    self.map_widget.add_left_click_map_command(self._handle_click)
                return
            except Exception:
                self.map_widget = None

        # Fallback Canvas map if tkintermapview cannot initialize
        self.canvas = tk.Canvas(
            self, bg="#EFF6FF", highlightthickness=0, cursor="crosshair"
        )
        self.canvas.pack(fill="both", expand=True, padx=2, pady=2)
        if self.on_map_click:
            self.canvas.bind("<Button-1>", self._handle_canvas_click)

    def _handle_click(self, coords):
        if self.on_map_click and coords:
            self.on_map_click(coords[0], coords[1])

    def _handle_canvas_click(self, event):
        if not self.on_map_click or not self.canvas:
            return
        w = max(self.canvas.winfo_width(), 400)
        h = max(self.canvas.winfo_height(), 300)
        # Map canvas pixels back to approximate Kathmandu/Lalitpur lat/lng
        lat = 27.785 - (event.y / h) * (27.785 - 27.635)
        lng = 85.275 + (event.x / w) * (85.375 - 85.275)
        self.on_map_click(lat, lng)

    def reset_valley_view(self):
        """Centers the map back on Kathmandu & Lalitpur Valley."""
        if self.map_widget and self.map_widget.winfo_exists():
            try:
                self.map_widget.set_position(27.6950, 85.3200)
                self.map_widget.set_zoom(12)
            except Exception:
                pass

    def show_route(self, pickup_name, destination_name):
        """Plots pickup marker, destination marker, and connecting line."""
        p_lat, p_lng = fn.get_location_coords(pickup_name)
        d_lat, d_lng = fn.get_location_coords(destination_name)

        if self.map_widget and self.map_widget.winfo_exists():
            try:
                for m in self.markers:
                    m.delete()
                self.markers.clear()
                if self.path_obj:
                    self.path_obj.delete()
                    self.path_obj = None

                short_p = pickup_name.split(",")[0]
                short_d = destination_name.split(",")[0]

                m1 = self.map_widget.set_marker(
                    p_lat, p_lng, text=f"Pickup: {short_p}",
                    marker_color_circle="#1D4ED8", marker_color_outside="#DBEAFE"
                )
                m2 = self.map_widget.set_marker(
                    d_lat, d_lng, text=f"Dropoff: {short_d}",
                    marker_color_circle="#059669", marker_color_outside="#D1FAE5"
                )
                self.markers.extend([m1, m2])

                if pickup_name != destination_name:
                    self.path_obj = self.map_widget.set_path(
                        [(p_lat, p_lng), (d_lat, d_lng)],
                        color="#1D4ED8", width=4
                    )

                mid_lat = (p_lat + d_lat) / 2
                mid_lng = (p_lng + d_lng) / 2
                self.map_widget.set_position(mid_lat, mid_lng)
                return
            except Exception:
                pass

        if self.canvas and self.canvas.winfo_exists():
            self._draw_fallback_route(pickup_name, destination_name, p_lat, p_lng, d_lat, d_lng)

    def _draw_fallback_route(self, p_name, d_name, p_lat, p_lng, d_lat, d_lng):
        c = self.canvas
        c.delete("all")
        w = max(c.winfo_width(), 520)
        h = max(c.winfo_height(), 320)

        def to_xy(lat, lng):
            x = ((lng - 85.275) / (85.375 - 85.275)) * (w - 80) + 40
            y = ((27.785 - lat) / (27.785 - 27.635)) * (h - 70) + 35
            return x, y

        # Subtle coordinate grid
        for gx in range(40, w, 60):
            c.create_line(gx, 0, gx, h, fill="#DBEAFE")
        for gy in range(35, h, 50):
            c.create_line(0, gy, w, gy, fill="#DBEAFE")

        px, py = to_xy(p_lat, p_lng)
        dx, dy = to_xy(d_lat, d_lng)

        c.create_line(px, py, dx, dy, fill="#1D4ED8", width=3, dash=(6, 4))
        c.create_oval(px - 7, py - 7, px + 7, py + 7, fill="#1D4ED8", outline="#FFFFFF", width=2)
        c.create_oval(dx - 7, dy - 7, dx + 7, dy + 7, fill="#059669", outline="#FFFFFF", width=2)
        c.create_text(px, py - 14, text=p_name.split(",")[0], fill="#0F172A", font=("Helvetica", 9, "bold"))
        c.create_text(dx, dy + 16, text=d_name.split(",")[0], fill="#059669", font=("Helvetica", 9, "bold"))

    def destroy(self):
        """Clean up markers/paths before destroying the map widget."""
        try:
            for m in self.markers:
                m.delete()
            self.markers.clear()
            if self.path_obj:
                self.path_obj.delete()
                self.path_obj = None
        except Exception:
            pass
        super().destroy()


# ==============================================================================
# MAIN APPLICATION WINDOW
# ==============================================================================
class TaxiBookingApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Metro Cab Nepal - Kathmandu & Lalitpur Transit")
        self.geometry("1240x780")
        self.minsize(1080, 700)
        self.configure(fg_color=THEME["bg_main"])

        db.init_db()
        self._configure_treeview_styles()

        self.current_user = None
        self._scroll_targets = []
        self.bind_all("<MouseWheel>", self._dispatch_mousewheel, add=True)
        self.bind_all("<Button-4>", self._dispatch_mousewheel, add=True)
        self.bind_all("<Button-5>", self._dispatch_mousewheel, add=True)
        self._build_top_header()

        self.container = ctk.CTkFrame(self, fg_color=THEME["bg_main"], corner_radius=0)
        self.container.pack(fill="both", expand=True)

        self.show_auth_screen()

    def _configure_treeview_styles(self):
        """Sets explicit Treeview colors for crisp, readable tables."""
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure(
            "Treeview",
            background="#FFFFFF",
            foreground="#0F172A",
            fieldbackground="#FFFFFF",
            font=("Helvetica", 10),
            rowheight=32,
            bordercolor="#E2E8F0",
            borderwidth=1,
        )
        style.configure(
            "Treeview.Heading",
            font=("Helvetica", 10, "bold"),
            background="#F1F5F9",
            foreground="#1D4ED8",
            relief="flat",
        )
        style.map(
            "Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", "#1D4ED8")],
        )

    # ----------------- Top Bar -----------------
    def _build_top_header(self):
        header = ctk.CTkFrame(
            self,
            fg_color=THEME["bg_card"],
            height=58,
            corner_radius=0,
            border_width=1,
            border_color=THEME["border"],
        )
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        brand_frame = ctk.CTkFrame(header, fg_color="transparent")
        brand_frame.pack(side="left", padx=24)

        badge = ctk.CTkFrame(brand_frame, fg_color=THEME["primary"], corner_radius=6)
        badge.pack(side="left", padx=(0, 10))
        ctk.CTkLabel(
            badge, text="MC", font=("Helvetica Neue", 12, "bold"), text_color="#FFFFFF"
        ).pack(padx=8, pady=3)

        ctk.CTkLabel(
            brand_frame,
            text="METRO CAB NEPAL",
            font=("Helvetica Neue", 15, "bold"),
            text_color=THEME["text_main"],
        ).pack(side="left")

        ctk.CTkLabel(
            brand_frame,
            text="  |  Kathmandu & Lalitpur Smart Dispatch",
            font=("Helvetica Neue", 11),
            text_color=THEME["text_muted"],
        ).pack(side="left")

        self.header_status = ctk.CTkLabel(
            header,
            text="VALLEY TRANSIT GATEWAY",
            font=("Helvetica Neue", 10, "bold"),
            text_color=THEME["primary"],
        )
        self.header_status.pack(side="right", padx=24)

    def _clear_container(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    # ----------------- Reusable Distinct UI Helpers -----------------
    def _create_pill_group(self, parent, options, default_value, on_change, font_size=10):
        """
        Creates a custom pill-chip selector bar (distinct alternative to generic gray boxes).
        Returns (frame, getter, setter).
        """
        bar = ctk.CTkFrame(parent, fg_color="transparent")
        selected = tk.StringVar(value=default_value)
        buttons = {}

        def refresh_styles():
            curr = selected.get()
            for opt, btn in buttons.items():
                if opt == curr:
                    btn.configure(
                        fg_color=THEME["primary"],
                        hover_color=THEME["primary_hover"],
                        text_color="#FFFFFF",
                        border_color=THEME["primary"],
                    )
                else:
                    btn.configure(
                        fg_color=THEME["bg_card"],
                        hover_color=THEME["bg_tint"],
                        text_color=THEME["text_main"],
                        border_color=THEME["border"],
                    )

        def select_option(opt, trigger=True):
            selected.set(opt)
            refresh_styles()
            if trigger and on_change:
                on_change(opt)

        for opt in options:
            btn = ctk.CTkButton(
                bar,
                text=opt,
                font=("Helvetica Neue", font_size, "bold"),
                height=28,
                corner_radius=14,
                border_width=1,
                cursor="hand2",
                command=lambda o=opt: select_option(o, trigger=True),
            )
            btn.pack(side="left", fill="x", expand=True, padx=2)
            buttons[opt] = btn

        refresh_styles()
        return bar, selected.get, lambda v: select_option(v, trigger=False)

    def _create_scrollable_container(self, parent, height=290, bg_color=None):
        """
        Reliable scrollable frame built with tk.Canvas + CTkScrollbar.
        Properly refreshes scrollregion on dynamic content toggles (e.g. Driver fields)
        and supports trackpad/mousewheel scrolling without leaking global bindings.
        Returns (outer_frame, inner_frame, refresh_fn).
        """
        bg = bg_color or THEME["bg_card"]
        outer = ctk.CTkFrame(parent, fg_color=bg, corner_radius=0)
        outer.grid_columnconfigure(0, weight=1)
        outer.grid_columnconfigure(1, weight=0)
        outer.grid_rowconfigure(0, weight=1)

        canvas = tk.Canvas(outer, bg=bg, highlightthickness=0, bd=0, height=height)
        canvas.grid(row=0, column=0, sticky="nsew")

        scrollbar = ctk.CTkScrollbar(
            outer,
            orientation="vertical",
            command=canvas.yview,
            fg_color=THEME["bg_soft"],
            button_color="#94A3B8",
            button_hover_color=THEME["primary"],
            width=14,
        )
        scrollbar.grid(row=0, column=1, sticky="ns", padx=(6, 0))
        canvas.configure(yscrollcommand=scrollbar.set, yscrollincrement=14)

        inner = ctk.CTkFrame(canvas, fg_color=bg, corner_radius=0)
        win_id = canvas.create_window((0, 0), window=inner, anchor="nw")

        def refresh_scroll(*_):
            if not canvas.winfo_exists() or not inner.winfo_exists():
                return
            inner.update_idletasks()
            bbox = canvas.bbox("all")
            if bbox:
                canvas.configure(scrollregion=bbox)

        def on_canvas_configure(event):
            canvas.itemconfigure(win_id, width=event.width)
            refresh_scroll()

        inner.bind("<Configure>", refresh_scroll)
        canvas.bind("<Configure>", on_canvas_configure)

        def _is_descendant(widget, ancestor):
            curr = widget
            while curr is not None:
                if curr == ancestor:
                    return True
                curr = getattr(curr, "master", None)
            return False

        self._scroll_targets.append((outer, canvas, _is_descendant))

        return outer, inner, lambda reset_top=False: (
            refresh_scroll(),
            canvas.yview_moveto(0.0) if reset_top and canvas.winfo_exists() else None,
        )

    def _dispatch_mousewheel(self, event):
        """Routes mousewheel events cleanly to any active scrollable container under pointer."""
        # Prune destroyed scroll containers
        self._scroll_targets = [
            item for item in self._scroll_targets
            if item[0].winfo_exists() and item[1].winfo_exists()
        ]
        target_widget = getattr(event, "widget", None)
        if not target_widget or isinstance(target_widget, str):
            try:
                px, py = self.winfo_pointerxy()
                target_widget = self.winfo_containing(px, py)
            except Exception:
                return
        if not target_widget or isinstance(target_widget, str):
            return

        for outer, canvas, is_desc in self._scroll_targets:
            if is_desc(target_widget, outer):
                if canvas.yview() == (0.0, 1.0):
                    return
                delta = getattr(event, "delta", 0)
                if delta == 0:
                    num = getattr(event, "num", 0)
                    step = -2 if num == 4 else (2 if num == 5 else 0)
                else:
                    step = -1 if delta > 0 else 1
                if step != 0:
                    canvas.yview_scroll(step, "units")
                return

    def _create_scrollable_table(self, parent, columns, widths, center_cols=(), height=12):
        """Creates a ttk.Treeview paired with a vertical scrollbar."""
        wrap = ctk.CTkFrame(parent, fg_color="transparent")
        wrap.grid_columnconfigure(0, weight=1)
        wrap.grid_columnconfigure(1, weight=0)
        wrap.grid_rowconfigure(0, weight=1)

        tree = ttk.Treeview(wrap, columns=columns, show="headings", height=height)
        for c in columns:
            tree.heading(c, text=c)
            tree.column(c, width=widths.get(c, 100), anchor="center" if c in center_cols else "w")

        vsb = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)

        tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        return wrap, tree

    def _build_workspace_shell(self, nav_items, active_key, on_nav_select):
        """
        Builds a distinct left navigation sidebar + main content area used across
        Customer, Driver, and Admin workspaces.
        """
        shell = ctk.CTkFrame(self.container, fg_color="transparent")
        shell.pack(fill="both", expand=True, padx=18, pady=14)
        shell.grid_columnconfigure(0, weight=0, minsize=220)
        shell.grid_columnconfigure(1, weight=1)
        shell.grid_rowconfigure(0, weight=1)

        sidebar = ctk.CTkFrame(
            shell,
            fg_color=THEME["bg_card"],
            corner_radius=14,
            border_width=1,
            border_color=THEME["border"],
            width=220,
        )
        sidebar.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        sidebar.grid_propagate(False)

        # User profile card at top of sidebar
        profile_box = ctk.CTkFrame(sidebar, fg_color=THEME["bg_tint"], corner_radius=10)
        profile_box.pack(fill="x", padx=14, pady=(16, 14))

        role_text = self.current_user.get("role", "Customer").upper()
        ctk.CTkLabel(
            profile_box,
            text=role_text,
            font=("Helvetica Neue", 9, "bold"),
            text_color=THEME["primary"],
        ).pack(anchor="w", padx=12, pady=(10, 1))

        ctk.CTkLabel(
            profile_box,
            text=self.current_user.get("name", "User"),
            font=("Helvetica Neue", 13, "bold"),
            text_color=THEME["text_main"],
        ).pack(anchor="w", padx=12)

        ctk.CTkLabel(
            profile_box,
            text=f"@{self.current_user.get('username', '')}",
            font=("Helvetica Neue", 10),
            text_color=THEME["text_muted"],
        ).pack(anchor="w", padx=12, pady=(0, 10))

        ctk.CTkLabel(
            sidebar,
            text="WORKSPACE MENU",
            font=("Helvetica Neue", 9, "bold"),
            text_color=THEME["text_muted"],
        ).pack(anchor="w", padx=16, pady=(4, 6))

        nav_buttons = {}

        def update_nav_highlight(curr_key):
            for k, btn in nav_buttons.items():
                if k == curr_key:
                    btn.configure(
                        fg_color=THEME["bg_tint"],
                        text_color=THEME["primary"],
                        border_color=THEME["border_blue"],
                        border_width=1,
                    )
                else:
                    btn.configure(
                        fg_color="transparent",
                        text_color=THEME["text_main"],
                        border_width=0,
                    )

        def handle_nav(k):
            update_nav_highlight(k)
            on_nav_select(k)

        for key, label in nav_items:
            btn = ctk.CTkButton(
                sidebar,
                text=f"  {label}",
                anchor="w",
                font=("Helvetica Neue", 11, "bold"),
                height=38,
                corner_radius=8,
                hover_color=THEME["bg_soft"],
                cursor="hand2",
                command=lambda k=key: handle_nav(k),
            )
            btn.pack(fill="x", padx=12, pady=3)
            nav_buttons[key] = btn

        update_nav_highlight(active_key)

        # Sign Out button pinned to bottom of sidebar
        ctk.CTkButton(
            sidebar,
            text="Sign Out",
            font=("Helvetica Neue", 11, "bold"),
            fg_color=THEME["bg_card"],
            hover_color=THEME["danger_bg"],
            text_color=THEME["danger"],
            border_width=1,
            border_color=THEME["border"],
            height=36,
            corner_radius=8,
            cursor="hand2",
            command=self.show_auth_screen,
        ).pack(side="bottom", fill="x", padx=14, pady=16)

        content_area = ctk.CTkFrame(shell, fg_color="transparent")
        content_area.grid(row=0, column=1, sticky="nsew")
        return content_area, handle_nav

    # =========================================================================
    # SCREEN 1: UNIVERSAL LOGIN & REGISTRATION
    # =========================================================================
    def show_auth_screen(self):
        self._clear_container()
        self.current_user = None
        self.header_status.configure(text="VALLEY TRANSIT GATEWAY", text_color=THEME["primary"])

        wrapper = ctk.CTkFrame(self.container, fg_color="transparent")
        wrapper.place(relx=0.5, rely=0.5, anchor="center")

        card = ctk.CTkFrame(
            wrapper,
            fg_color=THEME["bg_card"],
            corner_radius=16,
            border_width=1,
            border_color=THEME["border"],
            width=980,
            height=590,
        )
        card.pack()
        card.pack_propagate(False)
        card.grid_columnconfigure(0, weight=4, minsize=390)
        card.grid_columnconfigure(1, weight=6, minsize=560)
        card.grid_rowconfigure(0, weight=1)

        # Left Panel: Clean Ice-Blue Hero with Mini Route Graphic & Fare Strip
        hero = ctk.CTkFrame(card, fg_color=THEME["bg_tint"], corner_radius=0)
        hero.grid(row=0, column=0, sticky="nsew")

        inner = ctk.CTkFrame(hero, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=28, pady=28)

        ctk.CTkLabel(
            inner,
            text="KATHMANDU & LALITPUR",
            font=("Helvetica Neue", 10, "bold"),
            text_color=THEME["primary"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            inner,
            text="Smart City Dispatch",
            font=("Helvetica Neue", 23, "bold"),
            text_color=THEME["text_main"],
        ).pack(anchor="w", pady=(2, 12))

        # Mini Route Preview Canvas (visual polish without clutter)
        route_box = ctk.CTkFrame(
            inner, fg_color=THEME["bg_card"], corner_radius=10,
            border_width=1, border_color=THEME["border_blue"]
        )
        route_box.pack(fill="x", pady=(0, 14))

        mini_canvas = tk.Canvas(route_box, height=64, bg="#FFFFFF", highlightthickness=0)
        mini_canvas.pack(fill="x", padx=12, pady=8)
        mini_canvas.create_line(32, 26, 280, 26, fill="#1D4ED8", width=3, dash=(5, 3))
        mini_canvas.create_oval(24, 18, 40, 34, fill="#1D4ED8", outline="#DBEAFE", width=3)
        mini_canvas.create_oval(272, 18, 288, 34, fill="#059669", outline="#D1FAE5", width=3)
        mini_canvas.create_text(32, 48, text="Thamel", fill="#0F172A", font=("Helvetica", 9, "bold"))
        mini_canvas.create_text(156, 14, text="5.8 km  •  Live Map", fill="#1D4ED8", font=("Helvetica", 9, "bold"))
        mini_canvas.create_text(276, 48, text="TIA Airport", fill="#059669", font=("Helvetica", 9, "bold"))

        # Transparent Fare Strip
        ctk.CTkLabel(
            inner, text="STANDARD VALLEY FARES",
            font=("Helvetica Neue", 9, "bold"), text_color=THEME["text_muted"]
        ).pack(anchor="w", pady=(2, 6))

        rates_row = ctk.CTkFrame(inner, fg_color="transparent")
        rates_row.pack(fill="x", pady=(0, 16))
        for tier, info in [("Bike", "Rs. 40\n+20/km"), ("Car", "Rs. 80\n+45/km"), ("Premium", "Rs. 150\n+75/km")]:
            r_card = ctk.CTkFrame(
                rates_row, fg_color=THEME["bg_card"], corner_radius=8,
                border_width=1, border_color=THEME["border"]
            )
            r_card.pack(side="left", fill="both", expand=True, padx=3)
            ctk.CTkLabel(r_card, text=tier, font=("Helvetica Neue", 10, "bold"), text_color=THEME["primary"]).pack(pady=(6, 0))
            ctk.CTkLabel(r_card, text=info, font=("Helvetica Neue", 9), text_color=THEME["text_muted"]).pack(pady=(0, 6))

        # Quick Test Demo Buttons
        demo_card = ctk.CTkFrame(
            inner, fg_color=THEME["bg_card"], corner_radius=10,
            border_width=1, border_color=THEME["border"]
        )
        demo_card.pack(fill="x", side="bottom")

        ctk.CTkLabel(
            demo_card, text="ONE-CLICK DEMO ACCOUNTS",
            font=("Helvetica Neue", 9, "bold"), text_color=THEME["text_muted"]
        ).pack(anchor="w", padx=12, pady=(10, 6))

        btn_row = ctk.CTkFrame(demo_card, fg_color="transparent")
        btn_row.pack(fill="x", padx=10, pady=(0, 10))

        def quick_sign_in(username, password):
            self.auth_mode_set("Sign In")
            self._render_signin_view()
            self.entry_login_user.delete(0, "end")
            self.entry_login_user.insert(0, username)
            self.entry_login_pass.delete(0, "end")
            self.entry_login_pass.insert(0, password)
            self._handle_universal_login()

        for label, u, p in [("Passenger", "aarysh", "pass123"),
                           ("Driver", "bikram", "pass123"),
                           ("Admin", "admin", "admin123")]:
            ctk.CTkButton(
                btn_row,
                text=label,
                font=("Helvetica Neue", 10, "bold"),
                height=30,
                corner_radius=8,
                fg_color=THEME["bg_tint"],
                hover_color=THEME["border_blue"],
                text_color=THEME["primary"],
                border_width=1,
                border_color=THEME["border_blue"],
                cursor="hand2",
                command=lambda user=u, pw=p: quick_sign_in(user, pw),
            ).pack(side="left", fill="x", expand=True, padx=3)

        # Right Panel: Sign In / Create Account Forms
        right = ctk.CTkFrame(card, fg_color=THEME["bg_card"], corner_radius=0)
        right.grid(row=0, column=1, sticky="nsew", padx=38, pady=28)

        mode_bar, _, self.auth_mode_set = self._create_pill_group(
            right, ["Sign In", "Create Account"], "Sign In", self._on_auth_mode_switch, font_size=11
        )
        mode_bar.configure(width=250)
        mode_bar.pack(anchor="e", pady=(0, 16))

        self.form_container = ctk.CTkFrame(right, fg_color="transparent")
        self.form_container.pack(fill="both", expand=True)
        self._render_signin_view()

    def _on_auth_mode_switch(self, mode):
        if mode == "Sign In":
            self._render_signin_view()
        else:
            self._render_register_view()

    def _render_signin_view(self):
        for w in self.form_container.winfo_children():
            w.destroy()

        ctk.CTkLabel(
            self.form_container, text="Sign in to Metro Cab",
            font=("Helvetica Neue", 22, "bold"), text_color=THEME["text_main"]
        ).pack(anchor="w", pady=(8, 4))

        ctk.CTkLabel(
            self.form_container,
            text="Universal Login automatically routes you to Passenger, Driver, or Admin workspace.",
            font=("Helvetica Neue", 11), text_color=THEME["text_muted"], wraplength=470, justify="left"
        ).pack(anchor="w", pady=(0, 22))

        ctk.CTkLabel(
            self.form_container, text="Username",
            font=("Helvetica Neue", 11, "bold"), text_color=THEME["text_main"]
        ).pack(anchor="w", pady=(0, 4))

        self.entry_login_user = ctk.CTkEntry(
            self.form_container, placeholder_text="e.g. aarysh, bikram, admin",
            height=42, fg_color=THEME["bg_input"], border_color=THEME["border"], text_color=THEME["text_main"]
        )
        self.entry_login_user.pack(fill="x", pady=(0, 14))
        self.entry_login_user.insert(0, "aarysh")

        ctk.CTkLabel(
            self.form_container, text="Password",
            font=("Helvetica Neue", 11, "bold"), text_color=THEME["text_main"]
        ).pack(anchor="w", pady=(0, 4))

        pass_row = ctk.CTkFrame(self.form_container, fg_color="transparent")
        pass_row.pack(fill="x", pady=(0, 22))

        self.entry_login_pass = ctk.CTkEntry(
            pass_row, placeholder_text="Enter password", show="•",
            height=42, fg_color=THEME["bg_input"], border_color=THEME["border"], text_color=THEME["text_main"]
        )
        self.entry_login_pass.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.entry_login_pass.insert(0, "pass123")

        def toggle_pw():
            if self.entry_login_pass.cget("show") == "•":
                self.entry_login_pass.configure(show="")
                btn_show.configure(text="Hide")
            else:
                self.entry_login_pass.configure(show="•")
                btn_show.configure(text="Show")

        btn_show = ctk.CTkButton(
            pass_row, text="Show", width=64, height=42,
            fg_color=THEME["bg_soft"], hover_color=THEME["border"],
            text_color=THEME["text_main"], font=("Helvetica Neue", 10, "bold"),
            command=toggle_pw
        )
        btn_show.pack(side="right")

        self.entry_login_user.bind("<Return>", lambda e: self._handle_universal_login())
        self.entry_login_pass.bind("<Return>", lambda e: self._handle_universal_login())

        ctk.CTkButton(
            self.form_container,
            text="Sign In to Platform",
            font=("Helvetica Neue", 12, "bold"),
            fg_color=THEME["primary"],
            hover_color=THEME["primary_hover"],
            height=44,
            corner_radius=10,
            cursor="hand2",
            command=self._handle_universal_login,
        ).pack(fill="x")

    def _render_register_view(self):
        for w in self.form_container.winfo_children():
            w.destroy()

        ctk.CTkLabel(
            self.form_container, text="Create your account",
            font=("Helvetica Neue", 20, "bold"), text_color=THEME["text_main"]
        ).pack(anchor="w", pady=(2, 2))

        ctk.CTkLabel(
            self.form_container,
            text="Register as a Passenger or Driver Partner (Admin accounts are internal only).",
            font=("Helvetica Neue", 10), text_color=THEME["text_muted"]
        ).pack(anchor="w", pady=(0, 10))

        self.reg_role_var = tk.StringVar(value="Customer")
        role_bar, _, _ = self._create_pill_group(
            self.form_container,
            ["Passenger Account", "Driver Partner"],
            "Passenger Account",
            self._on_reg_role_toggle,
            font_size=10,
        )
        role_bar.pack(fill="x", pady=(0, 10))

        scroll_outer, scroll, self.reg_refresh_scroll = self._create_scrollable_container(
            self.form_container, height=310, bg_color=THEME["bg_card"]
        )
        scroll_outer.pack(fill="both", expand=True, pady=(0, 8))

        self.reg_grid = ctk.CTkFrame(scroll, fg_color="transparent")
        self.reg_grid.pack(fill="x", expand=True)
        self.reg_grid.grid_columnconfigure(0, weight=1, uniform="regcol")
        self.reg_grid.grid_columnconfigure(1, weight=1, uniform="regcol")

        self.account_box = ctk.CTkFrame(self.reg_grid, fg_color="transparent")
        self.account_box.grid(row=0, column=0, columnspan=2, sticky="ew")

        def add_field(parent_w, label_text, placeholder, show_char="", color=None):
            ctk.CTkLabel(
                parent_w, text=label_text, font=("Helvetica Neue", 10, "bold"),
                text_color=color or THEME["text_main"]
            ).pack(anchor="w", pady=(2, 2))
            entry = ctk.CTkEntry(
                parent_w, placeholder_text=placeholder, show=show_char,
                height=34, fg_color=THEME["bg_input"], border_color=THEME["border"]
            )
            entry.pack(fill="x", pady=(0, 6))
            return entry

        self.e_reg_name = add_field(self.account_box, "Full Legal Name", "e.g. Ramesh Shrestha")
        self.e_reg_user = add_field(self.account_box, "Username", "Choose a unique username")
        self.e_reg_phone = add_field(self.account_box, "Contact Phone", "+977-98XXXXXXXX")
        self.e_reg_pass = add_field(self.account_box, "Password", "Create password", show_char="•")

        self.driver_box = ctk.CTkFrame(self.reg_grid, fg_color="transparent")
        self.e_reg_lic = add_field(self.driver_box, "Driver License Number", "e.g. 01-02-XXXXXXX", color=THEME["primary"])
        self.e_reg_model = add_field(self.driver_box, "Vehicle Make & Model", "e.g. Suzuki Dzire or Honda Shine", color=THEME["primary"])
        self.e_reg_plate = add_field(self.driver_box, "License Plate Number", "e.g. BA 2 JA 4521", color=THEME["primary"])

        ctk.CTkLabel(self.driver_box, text="Vehicle Category", font=("Helvetica Neue", 10, "bold"), text_color=THEME["primary"]).pack(anchor="w", pady=(2, 2))
        self.c_reg_vtype = ctk.CTkOptionMenu(
            self.driver_box, values=["Bike", "Car", "Premium Car"],
            fg_color=THEME["bg_soft"], button_color=THEME["primary"], text_color=THEME["text_main"], height=34
        )
        self.c_reg_vtype.set("Car")
        self.c_reg_vtype.pack(fill="x", pady=(0, 6))
        self.driver_box.grid_forget()
        self.after_idle(lambda: self.reg_refresh_scroll(True))

        ctk.CTkButton(
            self.form_container,
            text="Complete Registration",
            font=("Helvetica Neue", 12, "bold"),
            fg_color=THEME["primary"],
            hover_color=THEME["primary_hover"],
            height=40,
            corner_radius=10,
            cursor="hand2",
            command=self._handle_registration,
        ).pack(fill="x", pady=(4, 0))

    def _on_reg_role_toggle(self, value):
        if value == "Driver Partner":
            self.reg_role_var.set("Driver")
            self.account_box.grid(row=0, column=0, columnspan=1, sticky="nsew", padx=(0, 8))
            self.driver_box.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        else:
            self.reg_role_var.set("Customer")
            self.driver_box.grid_forget()
            self.account_box.grid(row=0, column=0, columnspan=2, sticky="ew", padx=0)
        self.after_idle(lambda: self.reg_refresh_scroll(True))

    def _handle_universal_login(self):
        u = self.entry_login_user.get().strip()
        p = self.entry_login_pass.get().strip()
        if not u or not p:
            messagebox.showerror("Error", "Please provide both username and password.")
            return

        user = fn.login_user(u, p)
        if not user:
            messagebox.showerror("Access Denied", "Invalid username or password.")
            return

        self.current_user = user
        role = user.get("role", "Customer").title()

        if role == "Driver":
            driver_profile = db.get_driver_by_username(user["username"])
            if not driver_profile:
                messagebox.showerror("Account Error", "Driver vehicle profile is missing. Please contact administrator.")
                return
            if driver_profile["approval_status"] != "Approved":
                messagebox.showwarning("Pending Approval", "Your driver account is pending administrator approval.")
                return
            self.show_driver_dashboard()
        elif role == "Admin":
            self.show_admin_dashboard()
        else:
            self.show_customer_dashboard()

    def _handle_registration(self):
        role = self.reg_role_var.get()
        name = self.e_reg_name.get().strip()
        user = self.e_reg_user.get().strip()
        phone = self.e_reg_phone.get().strip()
        pw = self.e_reg_pass.get().strip()

        if not all([name, user, phone, pw]):
            messagebox.showerror("Validation Error", "All primary profile fields are required.")
            return

        if role == "Customer":
            if fn.register_customer(name, user, pw, phone):
                messagebox.showinfo("Registration Complete", "Passenger account created! Signing you in...")
                self.auth_mode_set("Sign In")
                self._render_signin_view()
                self.entry_login_user.delete(0, "end")
                self.entry_login_user.insert(0, user)
                self.entry_login_pass.delete(0, "end")
                self.entry_login_pass.insert(0, pw)
                self._handle_universal_login()
            else:
                messagebox.showerror("Error", "Username already exists. Please choose another.")
        else:
            lic = self.e_reg_lic.get().strip()
            vmodel = self.e_reg_model.get().strip()
            vnum = self.e_reg_plate.get().strip()
            vtype = self.c_reg_vtype.get()

            if not all([lic, vmodel, vnum]):
                messagebox.showerror("Validation Error", "Driver license, vehicle model, and plate number are mandatory.")
                return

            if fn.register_driver(name, user, pw, phone, lic, vmodel, vnum, vtype):
                messagebox.showinfo("Application Submitted", "Driver account registered!\nStatus: Pending administrator approval.")
                self.auth_mode_set("Sign In")
                self._render_signin_view()
            else:
                messagebox.showerror("Error", "Username or Plate Number already registered.")

    # =========================================================================
    # SCREEN 2: CUSTOMER WORKSPACE (DISTINCT SELECTION + SIMPLE LIVE MAP)
    # =========================================================================
    def show_customer_dashboard(self):
        self._clear_container()
        self.header_status.configure(
            text=f"PASSENGER: {self.current_user['name'].upper()}",
            text_color=THEME["success"],
        )

        nav_items = [
            ("book", "Book a Ride & Map"),
            ("history", "My Trips History"),
        ]

        main_area, self.cust_nav_go = self._build_workspace_shell(
            nav_items, "book", lambda k: self._render_customer_tab(main_area, k)
        )
        self._render_customer_tab(main_area, "book")

    def _render_customer_tab(self, main_area, tab_key):
        for w in main_area.winfo_children():
            w.destroy()

        if tab_key == "book":
            self._build_customer_booking_view(main_area)
        else:
            self._build_customer_history_view(main_area)

    def _build_customer_booking_view(self, parent):
        parent.grid_columnconfigure(0, weight=5, minsize=430)
        parent.grid_columnconfigure(1, weight=6, minsize=460)
        parent.grid_rowconfigure(0, weight=1)

        # ----------------- LEFT: DISTINCT ROUTE & VEHICLE SELECTOR -----------------
        left_card = ctk.CTkFrame(
            parent, fg_color=THEME["bg_card"], corner_radius=14,
            border_width=1, border_color=THEME["border"]
        )
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        ctk.CTkLabel(
            left_card, text="Plan Your Route",
            font=("Helvetica Neue", 16, "bold"), text_color=THEME["text_main"]
        ).pack(anchor="w", padx=18, pady=(12, 1))

        ctk.CTkLabel(
            left_card, text="Pick locations below, tap quick hubs, or click on the map.",
            font=("Helvetica Neue", 10), text_color=THEME["text_muted"]
        ).pack(anchor="w", padx=18, pady=(0, 8))

        # 1) Custom Area Filter Pills
        area_row = ctk.CTkFrame(left_card, fg_color="transparent")
        area_row.pack(fill="x", padx=18, pady=(0, 8))

        self.cust_area_filter = "All"
        area_bar, _, area_set = self._create_pill_group(
            area_row,
            ["All Valley", "Kathmandu", "Lalitpur"],
            "All Valley",
            lambda v: on_area_change(v),
            font_size=10,
        )
        area_bar.pack(fill="x")

        # 2) Visual Route Stepper Box (Pickup ● -> ■ Dropoff + Swap Button)
        stepper_box = ctk.CTkFrame(
            left_card, fg_color=THEME["bg_soft"], corner_radius=12,
            border_width=1, border_color=THEME["border"]
        )
        stepper_box.pack(fill="x", padx=18, pady=(0, 8))
        stepper_box.grid_columnconfigure(0, weight=0)
        stepper_box.grid_columnconfigure(1, weight=1)
        stepper_box.grid_columnconfigure(2, weight=0)

        # Left vertical timeline dots
        timeline = tk.Canvas(stepper_box, width=24, height=96, bg=THEME["bg_soft"], highlightthickness=0)
        timeline.grid(row=0, column=0, rowspan=2, padx=(10, 4), pady=8)
        timeline.create_line(12, 18, 12, 76, fill="#94A3B8", width=2, dash=(3, 3))
        timeline.create_oval(6, 12, 18, 24, fill="#1D4ED8", outline="#FFFFFF", width=2)
        timeline.create_rectangle(7, 70, 17, 80, fill="#059669", outline="#FFFFFF", width=2)

        all_locs = fn.get_all_locations()

        p_wrap = ctk.CTkFrame(stepper_box, fg_color="transparent")
        p_wrap.grid(row=0, column=1, sticky="ew", padx=4, pady=(8, 2))
        ctk.CTkLabel(p_wrap, text="PICKUP POINT", font=("Helvetica Neue", 8, "bold"), text_color=THEME["primary"]).pack(anchor="w")
        combo_p = ctk.CTkOptionMenu(
            p_wrap, values=all_locs, height=30,
            fg_color=THEME["bg_card"], button_color=THEME["primary"],
            text_color=THEME["text_main"], dropdown_fg_color=THEME["bg_card"]
        )
        combo_p.pack(fill="x")
        combo_p.set("Tribhuvan International Airport (TIA)")

        d_wrap = ctk.CTkFrame(stepper_box, fg_color="transparent")
        d_wrap.grid(row=1, column=1, sticky="ew", padx=4, pady=(2, 8))
        ctk.CTkLabel(d_wrap, text="DROPOFF DESTINATION", font=("Helvetica Neue", 8, "bold"), text_color=THEME["success"]).pack(anchor="w")
        combo_d = ctk.CTkOptionMenu(
            d_wrap, values=all_locs, height=30,
            fg_color=THEME["bg_card"], button_color=THEME["success"],
            text_color=THEME["text_main"], dropdown_fg_color=THEME["bg_card"]
        )
        combo_d.pack(fill="x")
        combo_d.set("Thamel, Kathmandu")

        def swap_locations():
            curr_p = combo_p.get()
            curr_d = combo_d.get()
            combo_p.set(curr_d)
            combo_d.set(curr_p)
            update_route_and_cards()

        ctk.CTkButton(
            stepper_box, text="⇅", width=32, height=58,
            fg_color=THEME["bg_card"], hover_color=THEME["bg_tint"],
            text_color=THEME["primary"], border_width=1, border_color=THEME["border"],
            font=("Helvetica Neue", 15, "bold"), corner_radius=8, cursor="hand2",
            command=swap_locations,
        ).grid(row=0, column=2, rowspan=2, padx=(6, 10), pady=8)

        # 3) Popular Quick-Tap Hubs Chips (uses active Map Pin target: Pickup or Dropoff)
        hubs_header = ctk.CTkFrame(left_card, fg_color="transparent")
        hubs_header.pack(fill="x", padx=18, pady=(0, 3))
        ctk.CTkLabel(
            hubs_header, text="QUICK-TAP HUBS (APPLIES TO ACTIVE PIN)",
            font=("Helvetica Neue", 8, "bold"), text_color=THEME["text_muted"]
        ).pack(side="left")

        hubs_grid = ctk.CTkFrame(left_card, fg_color="transparent")
        hubs_grid.pack(fill="x", padx=18, pady=(0, 8))
        for idx, (short_label, full_name) in enumerate(fn.get_popular_hubs()):
            r, c = divmod(idx, 3)
            hubs_grid.grid_columnconfigure(c, weight=1)
            ctk.CTkButton(
                hubs_grid, text=short_label, height=24, corner_radius=12,
                fg_color=THEME["bg_soft"], hover_color=THEME["bg_tint"],
                text_color=THEME["text_main"], border_width=1, border_color=THEME["border"],
                font=("Helvetica Neue", 9, "bold"), cursor="hand2",
                command=lambda target=full_name: apply_quick_location(target),
            ).grid(row=r, column=c, sticky="ew", padx=2, pady=2)

        # 4) Distinct Interactive Selectable Vehicle Cards (Bike, Car, Premium Car)
        ctk.CTkLabel(
            left_card, text="Choose Your Ride Tier",
            font=("Helvetica Neue", 11, "bold"), text_color=THEME["text_main"]
        ).pack(anchor="w", padx=18, pady=(0, 4))

        self.selected_vehicle = tk.StringVar(value="Car")
        cards_row = ctk.CTkFrame(left_card, fg_color="transparent")
        cards_row.pack(fill="x", padx=18, pady=(0, 8))

        vehicle_cards = {}
        tier_meta = [
            ("Bike", "1 Seat", "Fast traffic"),
            ("Car", "4 Seats", "AC Comfort"),
            ("Premium Car", "4 Seats", "Executive"),
        ]

        def select_vehicle_card(v_name):
            self.selected_vehicle.set(v_name)
            for name, info in vehicle_cards.items():
                is_sel = name == v_name
                info["frame"].configure(
                    fg_color=THEME["bg_tint"] if is_sel else THEME["bg_card"],
                    border_color=THEME["primary"] if is_sel else THEME["border"],
                    border_width=2 if is_sel else 1,
                )
                info["tag"].configure(
                    text="SELECTED" if is_sel else "TAP TO PICK",
                    text_color=THEME["primary"] if is_sel else THEME["text_muted"],
                )
            refresh_confirm_button()

        for v_name, seats, note in tier_meta:
            v_card = ctk.CTkFrame(
                cards_row, fg_color=THEME["bg_card"], corner_radius=10,
                border_width=1, border_color=THEME["border"], cursor="hand2"
            )
            v_card.pack(side="left", fill="both", expand=True, padx=3)

            lbl_tag = ctk.CTkLabel(v_card, text="TAP TO PICK", font=("Helvetica Neue", 8, "bold"), text_color=THEME["text_muted"])
            lbl_tag.pack(pady=(8, 2))

            lbl_title = ctk.CTkLabel(v_card, text=v_name, font=("Helvetica Neue", 11, "bold"), text_color=THEME["text_main"])
            lbl_title.pack()

            lbl_sub = ctk.CTkLabel(v_card, text=f"{seats} • {note}", font=("Helvetica Neue", 9), text_color=THEME["text_muted"])
            lbl_sub.pack(pady=(0, 4))

            lbl_price = ctk.CTkLabel(v_card, text="Rs. 0", font=("Helvetica Neue", 13, "bold"), text_color=THEME["primary"])
            lbl_price.pack(pady=(2, 8))

            for widget in (v_card, lbl_tag, lbl_title, lbl_sub, lbl_price):
                widget.bind("<Button-1>", lambda e, vn=v_name: select_vehicle_card(vn))

            vehicle_cards[v_name] = {"frame": v_card, "tag": lbl_tag, "price": lbl_price}

        # Confirm Booking Button
        btn_confirm = ctk.CTkButton(
            left_card,
            text="Confirm & Book Car",
            font=("Helvetica Neue", 12, "bold"),
            fg_color=THEME["primary"],
            hover_color=THEME["primary_hover"],
            height=42,
            corner_radius=10,
            cursor="hand2",
        )
        btn_confirm.pack(fill="x", side="bottom", padx=18, pady=(2, 14))

        # ----------------- RIGHT: SIMPLE LIVE MAP + ACTIVE RIDE BANNER -----------------
        right_col = ctk.CTkFrame(parent, fg_color="transparent")
        right_col.grid(row=0, column=1, sticky="nsew")
        right_col.grid_rowconfigure(0, weight=1)
        right_col.grid_rowconfigure(1, weight=0)
        right_col.grid_columnconfigure(0, weight=1)

        map_card = ctk.CTkFrame(
            right_col, fg_color=THEME["bg_card"], corner_radius=14,
            border_width=1, border_color=THEME["border"]
        )
        map_card.grid(row=0, column=0, sticky="nsew", pady=(0, 10))

        map_toolbar = ctk.CTkFrame(map_card, fg_color="transparent")
        map_toolbar.pack(fill="x", padx=16, pady=(12, 8))

        lbl_route_summary = ctk.CTkLabel(
            map_toolbar, text="Route: 5.8 km  •  ~20 mins",
            font=("Helvetica Neue", 12, "bold"), text_color=THEME["text_main"]
        )
        lbl_route_summary.pack(side="left")

        pin_mode_bar, get_pin_mode, _ = self._create_pill_group(
            map_toolbar, ["Pin Pickup", "Pin Dropoff"], "Pin Pickup", None, font_size=9
        )
        pin_mode_bar.pack(side="right", padx=(8, 0))

        def on_map_clicked(lat, lng):
            area_arg = "All" if self.cust_area_filter == "All Valley" else self.cust_area_filter
            nearest = fn.find_nearest_location(lat, lng, area_arg)
            apply_quick_location(nearest)

        route_map = SimpleRouteMap(map_card, on_map_click=on_map_clicked, height=380)
        route_map.pack(fill="both", expand=True, padx=14, pady=(0, 10))

        map_footer = ctk.CTkFrame(map_card, fg_color="transparent")
        map_footer.pack(fill="x", padx=16, pady=(0, 12))
        ctk.CTkLabel(
            map_footer,
            text="Tip: Click anywhere on the map to snap to the nearest Kathmandu/Lalitpur stop.",
            font=("Helvetica Neue", 9), text_color=THEME["text_muted"]
        ).pack(side="left")

        ctk.CTkButton(
            map_footer, text="Center Valley", width=100, height=26,
            fg_color=THEME["bg_soft"], hover_color=THEME["border"],
            text_color=THEME["text_main"], font=("Helvetica Neue", 9, "bold"),
            command=route_map.reset_valley_view,
        ).pack(side="right")

        # Active Trip Strip below Map
        active_card = ctk.CTkFrame(
            right_col, fg_color=THEME["bg_card"], corner_radius=12,
            border_width=1, border_color=THEME["border"]
        )
        active_card.grid(row=1, column=0, sticky="ew")

        active_header = ctk.CTkFrame(active_card, fg_color="transparent")
        active_header.pack(fill="x", padx=16, pady=(10, 2))

        lbl_active_title = ctk.CTkLabel(
            active_header, text="Live Trip Status: No active ride",
            font=("Helvetica Neue", 11, "bold"), text_color=THEME["text_main"]
        )
        lbl_active_title.pack(side="left")

        ctk.CTkButton(
            active_header, text="View All Rides →", width=110, height=24,
            fg_color="transparent", hover_color=THEME["bg_tint"],
            text_color=THEME["primary"], font=("Helvetica Neue", 10, "bold"),
            command=lambda: self.cust_nav_go("history"),
        ).pack(side="right")

        lbl_active_desc = ctk.CTkLabel(
            active_card, text="Confirm a ride on the left to start live driver dispatch.",
            font=("Helvetica Neue", 10), text_color=THEME["text_muted"], justify="left"
        )
        lbl_active_desc.pack(anchor="w", padx=16, pady=(0, 10))

        # ----------------- Reactive Handlers -----------------
        def refresh_confirm_button():
            p_name = combo_p.get()
            d_name = combo_d.get()
            v_type = self.selected_vehicle.get()
            _, fare, _ = fn.calculate_fare(p_name, d_name, v_type)
            btn_confirm.configure(text=f"Confirm & Book {v_type}  •  Rs. {fare:.0f}")

        def update_route_and_cards(*_):
            p_name = combo_p.get()
            d_name = combo_d.get()
            dist, _, est_t = fn.calculate_fare(p_name, d_name, "Car")
            lbl_route_summary.configure(text=f"Route: {dist} km  •  ~{est_t} mins")

            for v_name in vehicle_cards:
                _, v_fare, _ = fn.calculate_fare(p_name, d_name, v_name)
                vehicle_cards[v_name]["price"].configure(text=f"Rs. {v_fare:.0f}")

            refresh_confirm_button()
            route_map.show_route(p_name, d_name)

        def apply_quick_location(loc_name):
            # Ensure dropdown includes loc_name even if filtered
            if loc_name not in combo_p.cget("values"):
                all_v = fn.get_all_locations()
                combo_p.configure(values=all_v)
                combo_d.configure(values=all_v)
                self.cust_area_filter = "All Valley"
                area_set("All Valley")
            if get_pin_mode() == "Pin Pickup":
                combo_p.set(loc_name)
            else:
                combo_d.set(loc_name)
            update_route_and_cards()

        def on_area_change(val):
            self.cust_area_filter = val
            area_key = "All" if val == "All Valley" else val
            locs = fn.get_locations_by_area(area_key)
            combo_p.configure(values=locs)
            combo_d.configure(values=locs)
            if locs:
                combo_p.set(locs[0])
                combo_d.set(locs[1] if len(locs) > 1 else locs[0])
            update_route_and_cards()

        def refresh_active_banner():
            bookings = fn.get_customer_bookings(self.current_user["name"])
            for b in bookings:
                if b["status"] in ("Pending", "Assigned"):
                    color = THEME["warning"] if b["status"] == "Pending" else THEME["success"]
                    lbl_active_title.configure(
                        text=f"Active Booking #{b['id']}  [{b['status'].upper()}]",
                        text_color=color
                    )
                    lbl_active_desc.configure(
                        text=f"{b['pickup']}  →  {b['destination']}  |  {b['vehicle_type']}  •  Rs. {b['fare']:.2f}  •  Driver: {b['driver_name']}"
                    )
                    return
            lbl_active_title.configure(text="Live Trip Status: No active ride", text_color=THEME["text_main"])
            lbl_active_desc.configure(text="Confirm a ride on the left to start live driver dispatch.")

        def handle_booking():
            p_name = combo_p.get()
            d_name = combo_d.get()
            v_type = self.selected_vehicle.get()

            if p_name == d_name:
                messagebox.showwarning("Warning", "Pickup and dropoff cannot be the same location.")
                return

            bid, _, fare, _ = fn.book_taxi(self.current_user["name"], p_name, d_name, v_type)
            messagebox.showinfo(
                "Ride Requested",
                f"Booking #{bid} placed!\nVehicle: {v_type}\nEstimated Fare: Rs. {fare:.2f}"
            )
            refresh_active_banner()

        combo_p.configure(command=lambda _: update_route_and_cards())
        combo_d.configure(command=lambda _: update_route_and_cards())
        btn_confirm.configure(command=handle_booking)

        select_vehicle_card("Car")
        update_route_and_cards()
        refresh_active_banner()

    def _build_customer_history_view(self, parent):
        card = ctk.CTkFrame(
            parent, fg_color=THEME["bg_card"], corner_radius=14,
            border_width=1, border_color=THEME["border"]
        )
        card.pack(fill="both", expand=True)

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=20, pady=(18, 10))

        ctk.CTkLabel(
            top, text="My Rides History",
            font=("Helvetica Neue", 17, "bold"), text_color=THEME["text_main"]
        ).pack(side="left")

        ctk.CTkButton(
            top, text="Refresh", width=90, height=30,
            fg_color=THEME["bg_soft"], hover_color=THEME["border"],
            text_color=THEME["text_main"], font=("Helvetica Neue", 10, "bold"),
            command=lambda: load_history()
        ).pack(side="right")

        cols = ("ID", "Pickup", "Destination", "Category", "Dist (km)", "Fare", "Driver", "Status")
        widths = {"ID": 45, "Pickup": 175, "Destination": 175, "Category": 85, "Dist (km)": 70, "Fare": 80, "Driver": 115, "Status": 85}
        table_wrap, tree = self._create_scrollable_table(
            card, cols, widths, center_cols=("ID", "Category", "Dist (km)", "Fare", "Status"), height=14
        )
        table_wrap.pack(fill="both", expand=True, padx=20, pady=(0, 12))

        def load_history():
            for r in tree.get_children():
                tree.delete(r)
            for b in fn.get_customer_bookings(self.current_user["name"]):
                tree.insert("", "end", values=(
                    b["id"], b["pickup"], b["destination"], b["vehicle_type"],
                    b["distance_km"], f"Rs. {b['fare']:.2f}", b["driver_name"], b["status"]
                ))

        def handle_cancel():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Notice", "Please select a booking from the table to cancel.")
                return
            vals = tree.item(sel[0])["values"]
            bid, st = vals[0], vals[7]
            if st != "Pending":
                messagebox.showwarning("Notice", "Only pending bookings can be cancelled.")
                return
            if messagebox.askyesno("Confirm Cancel", f"Cancel Booking #{bid}?"):
                if fn.cancel_booking(bid):
                    messagebox.showinfo("Cancelled", f"Booking #{bid} has been cancelled.")
                else:
                    messagebox.showwarning("Notice", "Booking could not be cancelled (status changed).")
                load_history()

        ctk.CTkButton(
            card, text="Cancel Selected Pending Ride",
            font=("Helvetica Neue", 11, "bold"),
            fg_color=THEME["bg_card"], hover_color=THEME["danger_bg"],
            text_color=THEME["danger"], border_width=1, border_color=THEME["border"],
            height=34, cursor="hand2", command=handle_cancel
        ).pack(side="right", padx=20, pady=(0, 16))

        load_history()

    # =========================================================================
    # SCREEN 3: DRIVER CONSOLE (DISPATCH QUEUE + SELECTED ROUTE MAP PREVIEW)
    # =========================================================================
    def show_driver_dashboard(self):
        self._clear_container()
        self.header_status.configure(
            text=f"DRIVER ON DUTY: {self.current_user['name'].upper()}",
            text_color=THEME["success"],
        )

        driver_profile = db.get_driver_by_username(self.current_user["username"]) or {}
        driver_vtype = driver_profile.get("vehicle_type", "Car")

        nav_items = [("dispatch", "Dispatch Feed & Map")]
        main_area, _ = self._build_workspace_shell(
            nav_items, "dispatch", lambda k: None
        )

        main_area.grid_columnconfigure(0, weight=6)
        main_area.grid_columnconfigure(1, weight=4)
        main_area.grid_rowconfigure(0, weight=1)

        # Left: Dispatch Queue Table
        feed_card = ctk.CTkFrame(
            main_area, fg_color=THEME["bg_card"], corner_radius=14,
            border_width=1, border_color=THEME["border"]
        )
        feed_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        top_bar = ctk.CTkFrame(feed_card, fg_color="transparent")
        top_bar.pack(fill="x", padx=18, pady=(16, 10))

        ctk.CTkLabel(
            top_bar, text=f"Live Dispatch Feed ({driver_vtype})",
            font=("Helvetica Neue", 15, "bold"), text_color=THEME["text_main"]
        ).pack(side="left")

        filter_state = {"mode": f"My {driver_vtype} Only"}

        filter_bar, _, _ = self._create_pill_group(
            top_bar,
            [f"My {driver_vtype} Only", "All Vehicles"],
            f"My {driver_vtype} Only",
            lambda v: on_filter_switch(v),
            font_size=9,
        )
        filter_bar.pack(side="right")

        cols = ("ID", "Customer", "Pickup", "Destination", "Type", "Fare", "Status")
        widths = {"ID": 40, "Customer": 110, "Pickup": 135, "Destination": 135, "Type": 75, "Fare": 75, "Status": 75}
        drv_table_wrap, tree_drv = self._create_scrollable_table(
            feed_card, cols, widths, center_cols=("ID", "Type", "Fare", "Status"), height=13
        )
        drv_table_wrap.pack(fill="both", expand=True, padx=18, pady=(0, 12))

        # Right: Map Preview for Selected Trip
        map_panel = ctk.CTkFrame(
            main_area, fg_color=THEME["bg_card"], corner_radius=14,
            border_width=1, border_color=THEME["border"]
        )
        map_panel.grid(row=0, column=1, sticky="nsew")

        ctk.CTkLabel(
            map_panel, text="Selected Trip Route",
            font=("Helvetica Neue", 14, "bold"), text_color=THEME["primary"]
        ).pack(anchor="w", padx=16, pady=(14, 2))

        lbl_drv_route = ctk.CTkLabel(
            map_panel, text="Click any booking row to inspect pickup & dropoff.",
            font=("Helvetica Neue", 10), text_color=THEME["text_muted"]
        )
        lbl_drv_route.pack(anchor="w", padx=16, pady=(0, 10))

        drv_map = SimpleRouteMap(map_panel, height=400)
        drv_map.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        def refresh_table():
            for r in tree_drv.get_children():
                tree_drv.delete(r)
            v_arg = driver_vtype if filter_state["mode"].startswith("My ") else None
            rows = fn.get_driver_bookings(self.current_user["name"], v_arg)
            for t in rows:
                tree_drv.insert("", "end", values=(
                    t["id"], t["customer_name"], t["pickup"], t["destination"],
                    t["vehicle_type"], f"Rs. {t['fare']:.2f}", t["status"]
                ))
            children = tree_drv.get_children()
            if children:
                tree_drv.selection_set(children[0])
                on_row_select(None)

        def on_filter_switch(val):
            filter_state["mode"] = val
            refresh_table()

        def on_row_select(_event):
            sel = tree_drv.selection()
            if not sel:
                return
            vals = tree_drv.item(sel[0])["values"]
            if len(vals) < 4:
                return
            p_loc, d_loc = vals[2], vals[3]
            lbl_drv_route.configure(text=f"{p_loc.split(',')[0]}  →  {d_loc.split(',')[0]}")
            drv_map.show_route(p_loc, d_loc)

        tree_drv.bind("<<TreeviewSelect>>", on_row_select)

        btn_bar = ctk.CTkFrame(feed_card, fg_color="transparent")
        btn_bar.pack(fill="x", padx=18, pady=(0, 16))

        def handle_accept():
            sel = tree_drv.selection()
            if not sel:
                messagebox.showwarning("Notice", "Select a pending trip to accept.")
                return
            vals = tree_drv.item(sel[0])["values"]
            if vals[6] != "Pending":
                messagebox.showwarning("Notice", "This trip is already assigned or completed.")
                return
            if fn.accept_trip(vals[0], self.current_user["name"]):
                messagebox.showinfo("Trip Accepted", f"Trip #{vals[0]} assigned to you!")
            else:
                messagebox.showwarning("Notice", "Trip is no longer pending.")
            refresh_table()

        def handle_complete():
            sel = tree_drv.selection()
            if not sel:
                messagebox.showwarning("Notice", "Select an assigned trip to complete.")
                return
            vals = tree_drv.item(sel[0])["values"]
            if vals[6] != "Assigned":
                messagebox.showwarning("Notice", "Only assigned trips can be completed.")
                return
            if fn.complete_trip(vals[0]):
                messagebox.showinfo("Completed", f"Trip #{vals[0]} marked Completed!")
            else:
                messagebox.showwarning("Notice", "Trip could not be completed.")
            refresh_table()

        ctk.CTkButton(
            btn_bar, text="Accept Trip", fg_color=THEME["success"], hover_color="#047857",
            font=("Helvetica Neue", 11, "bold"), height=36, cursor="hand2", command=handle_accept
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            btn_bar, text="Complete & Collect Fare", fg_color=THEME["primary"], hover_color=THEME["primary_hover"],
            font=("Helvetica Neue", 11, "bold"), height=36, cursor="hand2", command=handle_complete
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            btn_bar, text="Refresh", fg_color=THEME["bg_soft"], hover_color=THEME["border"],
            text_color=THEME["text_main"], font=("Helvetica Neue", 10, "bold"), height=36,
            width=80, cursor="hand2", command=refresh_table
        ).pack(side="right")

        refresh_table()

    # =========================================================================
    # SCREEN 4: ADMINISTRATOR DASHBOARD
    # =========================================================================
    def show_admin_dashboard(self):
        self._clear_container()
        self.header_status.configure(
            text="ADMINISTRATOR COMMAND CENTER",
            text_color=THEME["warning"],
        )

        nav_items = [
            ("drivers", "Driver Approvals & Fleet"),
            ("bookings", "All Platform Bookings"),
            ("users", "User Directory"),
        ]

        main_area, _ = self._build_workspace_shell(
            nav_items, "drivers", lambda k: self._render_admin_tab(admin_body, k)
        )

        # KPI Cards Strip at top of Admin Main Area
        self.admin_kpi_frame = ctk.CTkFrame(main_area, fg_color="transparent")
        self.admin_kpi_frame.pack(fill="x", pady=(0, 12))
        self._refresh_admin_kpis()

        admin_body = ctk.CTkFrame(
            main_area, fg_color=THEME["bg_card"], corner_radius=14,
            border_width=1, border_color=THEME["border"]
        )
        admin_body.pack(fill="both", expand=True)
        self._render_admin_tab(admin_body, "drivers")

    def _refresh_admin_kpis(self):
        for w in self.admin_kpi_frame.winfo_children():
            w.destroy()
        stats = fn.get_admin_stats()
        kpis = [
            ("PASSENGERS", str(stats["customers"]), THEME["primary"]),
            ("FLEET DRIVERS", str(stats["drivers"]), THEME["accent_blue"]),
            ("ACTIVE DISPATCHES", str(stats["active_trips"]), THEME["warning"]),
            ("TOTAL REVENUE", f"Rs. {stats['revenue']:.2f}", THEME["success"]),
        ]
        for title, val, color in kpis:
            card = ctk.CTkFrame(
                self.admin_kpi_frame, fg_color=THEME["bg_card"], corner_radius=10,
                border_width=1, border_color=THEME["border"]
            )
            card.pack(side="left", fill="both", expand=True, padx=4)
            ctk.CTkLabel(card, text=title, font=("Helvetica Neue", 9, "bold"), text_color=THEME["text_muted"]).pack(anchor="w", padx=14, pady=(10, 2))
            ctk.CTkLabel(card, text=val, font=("Helvetica Neue", 18, "bold"), text_color=color).pack(anchor="w", padx=14, pady=(0, 10))

    def _render_admin_tab(self, parent, tab_key):
        for w in parent.winfo_children():
            w.destroy()

        if tab_key == "drivers":
            ctk.CTkLabel(parent, text="Driver Approvals & Fleet", font=("Helvetica Neue", 15, "bold"), text_color=THEME["text_main"]).pack(anchor="w", padx=18, pady=(16, 8))
            cols = ("ID", "Name", "Username", "Phone", "Vehicle", "Plate", "Category", "Status")
            widths = {"ID": 55, "Name": 120, "Username": 95, "Phone": 100, "Vehicle": 120, "Plate": 105, "Category": 85, "Status": 85}
            drv_wrap, tree = self._create_scrollable_table(
                parent, cols, widths, center_cols=("ID", "Category", "Status"), height=12
            )
            drv_wrap.pack(fill="both", expand=True, padx=18, pady=(0, 10))

            def load_drivers():
                for r in tree.get_children():
                    tree.delete(r)
                for d in fn.get_all_drivers():
                    tree.insert("", "end", values=(
                        d["driver_id"], d["name"], d["username"], d["phone"],
                        d["vehicle_model"], d["vehicle_number"], d["vehicle_type"], d["approval_status"]
                    ))

            def approve_sel():
                sel = tree.selection()
                if not sel:
                    messagebox.showwarning("Notice", "Select a driver to approve.")
                    return
                vals = tree.item(sel[0])["values"]
                if vals[7] == "Approved":
                    messagebox.showinfo("Notice", f"Driver {vals[1]} is already approved.")
                    return
                fn.approve_driver(vals[0])
                messagebox.showinfo("Approved", f"Driver {vals[1]} approved!")
                load_drivers()
                self._refresh_admin_kpis()

            load_drivers()
            ctk.CTkButton(
                parent, text="Approve Selected Driver",
                fg_color=THEME["success"], hover_color="#047857",
                font=("Helvetica Neue", 11, "bold"), height=34, cursor="hand2",
                command=approve_sel,
            ).pack(side="right", padx=18, pady=(0, 14))

        elif tab_key == "bookings":
            ctk.CTkLabel(parent, text="All Platform Bookings", font=("Helvetica Neue", 15, "bold"), text_color=THEME["text_main"]).pack(anchor="w", padx=18, pady=(16, 8))
            cols = ("ID", "Customer", "Pickup", "Destination", "Type", "Fare", "Driver", "Status")
            widths = {"ID": 50, "Customer": 125, "Pickup": 150, "Destination": 150, "Type": 80, "Fare": 80, "Driver": 115, "Status": 80}
            book_wrap, tree = self._create_scrollable_table(
                parent, cols, widths, center_cols=("ID", "Type", "Fare", "Status"), height=14
            )
            book_wrap.pack(fill="both", expand=True, padx=18, pady=(0, 16))
            for b in fn.get_all_bookings():
                tree.insert("", "end", values=(
                    b["id"], b["customer_name"], b["pickup"], b["destination"],
                    b["vehicle_type"], f"Rs. {b['fare']:.2f}", b["driver_name"], b["status"]
                ))

        else:
            ctk.CTkLabel(parent, text="Registered User Directory", font=("Helvetica Neue", 15, "bold"), text_color=THEME["text_main"]).pack(anchor="w", padx=18, pady=(16, 8))
            cols = ("ID", "Name", "Username", "Phone", "Role")
            widths = {"ID": 65, "Name": 180, "Username": 140, "Phone": 140, "Role": 100}
            usr_wrap, tree = self._create_scrollable_table(
                parent, cols, widths, center_cols=("ID", "Role"), height=14
            )
            usr_wrap.pack(fill="both", expand=True, padx=18, pady=(0, 16))
            for u in fn.get_all_users():
                tree.insert("", "end", values=(u["id"], u["name"], u["username"], u["phone"], u["role"]))


if __name__ == "__main__":
    app = TaxiBookingApp()
    app.mainloop()
