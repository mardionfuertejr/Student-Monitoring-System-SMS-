import tkinter as tk
import os
import sys
import threading
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk

# ensure app_modules is in path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app_modules'))

from theme import Theme

class MonitorApp(tk.Tk):
    def __init__(self):
        #Start
        super().__init__()
        
        # app state
        self.init_status = "Initializing system..."
        self.init_complete = False
        self.init_error = None
        
        # window config
        self.attributes("-alpha", 0.0)
        self.config(bg=Theme.COLORS["sidebar_bg"]) 
        self.title("SMS | Student Monitoring System")
        self.state('zoomed') 
        
        self.active_page = None
        self.active_page_name = None

        self.render_splash()
        
        try:
            self.update_idletasks()
        except tk.TclError:
            pass
        self.after(100, lambda: self.attributes("-alpha", 1.0))
        
        # background loader
        threading.Thread(target=self._background_init, daemon=True).start()

    def _background_init(self):
        #Database
        try:
            self.init_status = "Connecting to database..."
            from database_manager import DatabaseManager
            from auth_manager import AuthManager
            
            self.db = DatabaseManager()
            self.auth = AuthManager(self.db)
            
            self.init_status = "Loading system modules..."
            # Lazy load heavy modules
            global Dashboard, StudentList, AttendanceBook, Analytics, ActivityHistory, SubjectList, AdminPanel, SemesterReportGenerator
            from student_dashboard import Dashboard, StudentList
            from attendance_records import AttendanceBook, Analytics
            from system_management import ActivityHistory, SubjectList, AdminPanel
            from report_utils import SemesterReportGenerator
            
            self.init_status = "Ready"
            self.init_complete = True
        except Exception as e:
            import traceback
            print(traceback.format_exc())
            self.init_error = str(e)
    
    def create_input_field(self, parent, label_text, placeholder="", is_password=False, icon=""):
        #Placeholder
        frame = tk.Frame(parent, bg="white")
        frame.pack(fill="x", pady=(0, 15))
        
        if label_text:
            tk.Label(frame, text=label_text, font=("Inter", 9, "bold"), bg="white", fg=Theme.COLORS["text_muted"]).pack(anchor="w", pady=(0, 5))
        
        wrapper = tk.Frame(frame, bg="white", bd=0, highlightthickness=1, highlightbackground=Theme.COLORS["border"], highlightcolor=Theme.COLORS["primary"])
        wrapper.pack(fill="x")
        
        if icon:
            icon_lbl = tk.Label(wrapper, text=icon, font=("Segoe UI", 11), bg="white", fg=Theme.COLORS["icon_muted"], padx=10)
            icon_lbl.pack(side="left")
            
        ent = tk.Entry(wrapper, font=("Inter", 11), bg="white", bd=0, insertbackground="black", fg=Theme.COLORS["text_dark"])
        ent.pack(side="left", fill="x", expand=True, padx=(0 if icon else 10, 10), pady=12)
        
        if placeholder:
            ent.insert(0, placeholder)
            ent.config(fg=Theme.COLORS["icon_muted"])
            
            def on_focus_in(e):
                if ent.get() == placeholder:
                    ent.delete(0, tk.END)
                    ent.config(fg=Theme.COLORS["text_dark"])
                    if is_password: ent.config(show="*")
            
            def on_focus_out(e):
                if not ent.get():
                    ent.insert(0, placeholder)
                    ent.config(fg=Theme.COLORS["icon_muted"])
                    if is_password: ent.config(show="")
            
            ent.bind("<FocusIn>", on_focus_in)
            ent.bind("<FocusOut>", on_focus_out)
        
        if is_password:
            if not placeholder: ent.config(show="*")
            eye_btn = tk.Label(wrapper, text="👁️", font=("Segoe UI", 11), bg="white", cursor="hand2", fg=Theme.COLORS["icon_muted"], padx=10)
            eye_btn.pack(side="right")
            
            def toggle(e=None):
                if ent.cget("show") == "*" or (ent.get() != placeholder and ent.cget("show") == "*"):
                    ent.config(show="")
                    eye_btn.config(text="🙈", fg=Theme.COLORS["accent"])
                else:
                    if ent.get() != placeholder:
                        ent.config(show="*")
                        eye_btn.config(text="👁️", fg=Theme.COLORS["icon_muted"])
            
            eye_btn.bind("<Button-1>", toggle)
        return ent

    def _render_page_container(self, title, subtitle):
        #Layout
        self.config(bg=Theme.COLORS["background_page"])
        for widget in self.winfo_children(): widget.destroy()
        
        outer = tk.Frame(self, bg=Theme.COLORS["background_page"])
        outer.pack(fill="both", expand=True)
        
        card = tk.Frame(outer, bg="white", width=1000, height=650)
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)
        
        bg_pane = Theme.COLORS['sidebar_bg']
        left_pane = tk.Frame(card, bg=bg_pane, width=480)
        left_pane.pack(side="left", fill="both")
        left_pane.pack_propagate(False)
        
        center_frame = tk.Frame(left_pane, bg=bg_pane)
        center_frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(center_frame, text="🎓", font=("Segoe UI", 36), bg=bg_pane, fg="white").pack()

        tk.Label(center_frame, text="STUDENT MONITORING SYSTEM", 
                 font=("Inter", 18, "bold"), bg=bg_pane, fg="white").pack(pady=(20, 0))
        tk.Label(center_frame, text="Efficiently tracking student progress", 
                 font=("Inter", 10), bg=bg_pane, fg=Theme.COLORS["icon_muted"]).pack(pady=(5, 0))

        right_pane = tk.Frame(card, bg="white")
        right_pane.pack(side="left", fill="both", expand=True)
        
        form_container = tk.Frame(right_pane, bg="white", padx=80)
        form_container.place(relx=0.5, rely=0.5, anchor="center", relwidth=1.0)
        
        tk.Label(form_container, text=title, font=("Inter", 32, "bold"), bg="white", fg=Theme.COLORS["primary"]).pack()
        tk.Label(form_container, text=subtitle, font=("Inter", 10), bg="white", fg=Theme.COLORS["text_muted"]).pack(pady=(8, 35))
        
        return form_container

    def _fade_transition(self, target_func):
        #Fade
        target_func()
        self.attributes("-alpha", 1.0)

    def render_splash(self):
        #Splash
        for widget in self.winfo_children(): widget.destroy()
        
        splash = tk.Frame(self, bg=Theme.COLORS["sidebar_bg"])
        splash.pack(fill="both", expand=True)
        
        content = tk.Frame(splash, bg=Theme.COLORS["sidebar_bg"])
        content.place(relx=0.5, rely=0.5, anchor="center")
        
        tk.Label(content, text="🎓", font=("Segoe UI", 36), bg=Theme.COLORS["sidebar_bg"], fg="white").pack(pady=(0, 20))
        tk.Label(content, text="STUDENT MONITORING SYSTEM", font=("Inter", 24, "bold"), bg=Theme.COLORS["sidebar_bg"], fg="white").pack()
        tk.Label(content, text="SMS PORTAL", font=("Inter", 11), bg=Theme.COLORS["sidebar_bg"], fg=Theme.COLORS["icon_muted"]).pack(pady=(5, 30))
        
        style = ttk.Style()
        style.configure("Splash.Horizontal.TProgressbar", 
                        thickness=10, 
                        troughcolor=Theme.COLORS["sidebar_hover_bg"], 
                        background=Theme.COLORS["primary"], 
                        borderwidth=0)
        self.splash_progress = ttk.Progressbar(content, style="Splash.Horizontal.TProgressbar", length=400, mode="determinate")
        self.splash_progress.pack(pady=20)
        
        loading_lbl = tk.Label(content, text="Initializing system components...", font=("Inter", 9), bg=Theme.COLORS["sidebar_bg"], fg=Theme.COLORS["text_muted"])
        loading_lbl.pack()

        def start_loading(step=0):
            if self.init_error:
                messagebox.showerror("Initialization Error", f"Startup failure: {self.init_error}")
                self.destroy()
                sys.exit(1)

            # dynamic messages for loading steps
            if step < 20: msg = "Syncing class records..."
            elif step < 40: msg = "Preparing attendance sheets..."
            elif step < 60: msg = "Verifying teacher database..."
            elif step < 80: msg = "Loading subject modules..."
            elif step < 95: msg = "Finalizing faculty environment..."
            else: msg = "Ready to start session!"
            
            loading_lbl.config(text=msg)

            if not self.init_complete:
                next_step = min(step + 1, 95)
                self.splash_progress['value'] = next_step
                self.after(25, lambda: start_loading(next_step))
            elif step < 100:
                next_step = step + 1
                self.splash_progress['value'] = next_step
                self.after(15, lambda: start_loading(next_step))
            else:
                try:
                    Theme.apply_styles()
                    # fast entry to login
                    self.after(200, lambda: self._fade_transition(self.render_login))
                except:
                    self.destroy()

        self.after(500, start_loading)

    def render_login(self):
        #Login
        form = self._render_page_container("SMS Portal Login", "Enter credentials to access your account")

        u_ent = self.create_input_field(form, "", "Enter your username", icon="👤")
        p_ent = self.create_input_field(form, "", "Enter your password", is_password=True, icon="🔒")

        def do_login():
            user = u_ent.get().strip()
            pw = p_ent.get()
            if user == "Enter your username" or pw == "Enter your password":
                messagebox.showwarning("Required", "Please enter your credentials.")
                return
                
            if self.auth.login(user, pw):
                self._fade_transition(self.initialize_dashboard)
            else:
                messagebox.showerror("Login Failed", "Invalid username or password.")

        tk.Button(form, text="Login", bg=Theme.COLORS["primary"], fg="white", 
                  font=("Inter", 11, "bold"), bd=0, pady=16, cursor="hand2", command=do_login,
                  activebackground=Theme.COLORS["secondary"], activeforeground="white").pack(fill="x", pady=(10, 25))
        
        p_ent.bind("<Return>", lambda e: do_login())

        links_frame = tk.Frame(form, bg="white")
        links_frame.pack()
        
        tk.Button(links_frame, text="Register Now", bg="white", fg=Theme.COLORS["primary"],
                  font=("Inter", 10, "bold"), bd=0, cursor="hand2", command=lambda: self._fade_transition(self.render_registration)).pack(side="left")

        tk.Label(links_frame, text="•", bg="white", fg=Theme.COLORS["border"], font=("Inter", 12)).pack(side="left", padx=12)

        tk.Button(links_frame, text="Forgot Password?", bg="white", fg=Theme.COLORS["text_muted"],
                  font=("Inter", 10), bd=0, cursor="hand2", 
                  command=lambda: self._fade_transition(self.render_forgot_password)).pack(side="left")

    def render_forgot_password(self):
        #Recovery
        form = self._render_page_container("Reset Password", "Verify identity to recover your account")

        u_ent = self.create_input_field(form, "", "Enter your username", icon="👤")
        pin_ent = self.create_input_field(form, "", "Enter your secret PIN", is_password=True, icon="🔑")
        p_ent = self.create_input_field(form, "", "Enter new password", is_password=True, icon="🔒")

        def do_reset():
            u, pin, p = u_ent.get().strip(), pin_ent.get().strip(), p_ent.get()
            if u == "Enter your username" or pin == "Enter your secret PIN":
                messagebox.showwarning("Incomplete", "All fields are required.")
                return
            
            success, msg = self.auth.reset_password(u, pin, p)
            if success:
                messagebox.showinfo("Success", "Password reset successful!")
                self._fade_transition(self.render_login)
            else:
                messagebox.showerror("Error", msg)

        tk.Button(form, text="Update Password", bg=Theme.COLORS["primary"], fg="white", 
                  font=("Inter", 11, "bold"), bd=0, pady=16, cursor="hand2", command=do_reset,
                  activebackground=Theme.COLORS["secondary"], activeforeground="white").pack(fill="x", pady=(15, 20))

        tk.Button(form, text="← Back to Login", bg="white", fg=Theme.COLORS["primary"],
                  font=("Inter", 10, "bold"), bd=0, cursor="hand2", command=self.render_login).pack()

    def render_registration(self):
        #Register
        form = self._render_page_container("Create Account", "Sign up for a new teacher account")

        u_ent = self.create_input_field(form, "", "Choose a username", icon="👤")
        p_ent = self.create_input_field(form, "", "Create a password", is_password=True, icon="🔒")
        cp_ent = self.create_input_field(form, "", "Repeat your password", is_password=True, icon="🔒")
        pin_ent = self.create_input_field(form, "", "Create a recovery PIN", icon="🔑")

        def do_signup():
            u, p, cp, rpin = u_ent.get().strip(), p_ent.get(), cp_ent.get(), pin_ent.get().strip()
            if u == "Choose a username" or p == "Create a password":
                messagebox.showwarning("Incomplete", "All fields are required.")
                return
                
            if p != cp: return messagebox.showerror("Error", "Passwords do not match.")
            
            success, msg = self.auth.register(u, p, rpin)
            if success:
                messagebox.showinfo("Success", "Account registered successfully!")
                self._fade_transition(self.render_login)
            else:
                messagebox.showerror("Error", msg)

        tk.Button(form, text="Create Account", bg=Theme.COLORS["primary"], fg="white", 
                  font=("Inter", 11, "bold"), bd=0, pady=16, cursor="hand2", command=do_signup,
                  activebackground=Theme.COLORS["secondary"], activeforeground="white").pack(fill="x", pady=(15, 20))

        tk.Button(form, text="← Back to Login", bg="white", fg=Theme.COLORS["primary"],
                  font=("Inter", 10, "bold"), bd=0, cursor="hand2", command=self.render_login).pack()

    def initialize_dashboard(self):
        #Portal
        for widget in self.winfo_children(): widget.destroy()
        
        self.nav_buttons = {}
        self.active_page_name = None
        user_role = self.auth.current_user["role"]

        if user_role == "System Admin":
            self.content_area = tk.Frame(self, bg=Theme.COLORS["background_page"])
            self.content_area.pack(side="top", fill="both", expand=True)
            self.navigate_to("Admin Home", AdminPanel)
            return

        #Sidebar
        self.sidebar = tk.Frame(self, bg=Theme.COLORS["sidebar_bg"], width=240)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(self.sidebar, text="SMS Portal", font=("Inter", 18, "bold"), 
                 bg=Theme.COLORS["sidebar_bg"], fg="white", pady=40).pack()
        
        tk.Frame(self.sidebar, bg=Theme.COLORS["sidebar_hover_bg"], height=1).pack(fill="x", padx=20, pady=(0, 20))

        #Navigation
        nav_items = [
            ("🏠", "Dashboard", Dashboard),
            ("🎓", "Student Records", StudentList),
            ("📚", "Subject Management", SubjectList),
            ("📝", "Class Attendance", AttendanceBook),
            ("📊", "Performance Analytics", Analytics),
            ("🛡️", "User Activity Logs", ActivityHistory)
        ]

        for icon, name, cls in nav_items:
            item_frame = tk.Frame(self.sidebar, bg=Theme.COLORS["sidebar_bg"], cursor="hand2")
            item_frame.pack(fill="x", padx=15, pady=2)
            
            content = tk.Frame(item_frame, bg=Theme.COLORS["sidebar_bg"], padx=10, pady=12)
            content.pack(side="left", fill="both", expand=True)

            icon_lbl = tk.Label(content, text=icon, font=("Segoe UI", 11), bg=Theme.COLORS["sidebar_bg"], fg=Theme.COLORS["icon_muted"], width=3, anchor="w")
            icon_lbl.pack(side="left")

            text_lbl = tk.Label(content, text=name, font=("Inter", 10), bg=Theme.COLORS["sidebar_bg"], fg=Theme.COLORS["icon_muted"], anchor="w")
            text_lbl.pack(side="left", padx=(5, 0))
            self.nav_buttons[name] = {"frame": item_frame, "icon": icon_lbl, "text": text_lbl, "content": content}
            
            for part in [item_frame, content, icon_lbl, text_lbl]:
                part.bind("<Button-1>", lambda e, n=name, c=cls: self.navigate_to(n, c))
                part.bind("<Enter>", lambda e, n=name: self._on_nav_enter(n))
                part.bind("<Leave>", lambda e, n=name: self._on_nav_leave(n))

        tk.Button(self.sidebar, text="📦 Archive & Reset", bg=Theme.COLORS["sidebar_hover_bg"], fg=Theme.COLORS["border"],
                  font=("Inter", 9), bd=0, pady=12, cursor="hand2", command=self.archive_database).pack(side="bottom", fill="x", padx=20, pady=15)

        tk.Button(self.sidebar, text="🚪 Sign Out", bg=Theme.COLORS["error"], fg="white", 
                  font=("Inter", 9, "bold"), bd=0, pady=15, cursor="hand2", command=self.logout_action).pack(side="bottom", fill="x")

        self.content_area = tk.Frame(self, bg=Theme.COLORS["background"])
        self.content_area.pack(side="top", fill="both", expand=True)
        self.navigate_to("Dashboard", Dashboard)

    def archive_database(self):
        #Archive
        role = self.auth.current_user["role"]
        is_admin = (role == "System Admin")
        user_id = self.auth.current_user["id"]

        if is_admin:
            st_count = (self.db.fetch_one(f"SELECT COUNT(*) FROM {self.db.STUDENTS}") or (0,))[0]
            at_count = (self.db.fetch_one(f"SELECT COUNT(*) FROM {self.db.ATTENDANCE}") or (0,))[0]
        else:
            st_count = (self.db.fetch_one(f"SELECT COUNT(*) FROM {self.db.STUDENTS} WHERE teacher_id = %s", (user_id,)) or (0,))[0]
            at_count = (self.db.fetch_one(f"SELECT COUNT(*) FROM {self.db.ATTENDANCE} WHERE teacher_id = %s", (user_id,)) or (0,))[0]

        if st_count == 0 and at_count == 0:
            if not messagebox.askyesno("System Reset", "No data records found. Do you still wish to proceed with the system reset?"): return
        else:
            scope = "all system records" if is_admin else "your personal class data"
            if not messagebox.askyesno("Confirm Archiving", f"Are you sure you want to archive and permanently clear {scope}?\n\nThis action cannot be undone."): return

        reporter = SemesterReportGenerator(self.db)
        rep_ok, rep_out = reporter.generate(None if is_admin else user_id, self.auth.current_user["username"])
        db_ok, db_out = self.db.archive_now(None if is_admin else user_id)

        if db_ok:
            self.db.log_action(self.auth.current_user["username"], "System Archive & Reset: Full" if is_admin else "System Archive & Reset")
            messagebox.showinfo("Done", "Archive complete. Report generated.")
            self.navigate_to("Admin Home" if is_admin else "Dashboard", AdminPanel if is_admin else Dashboard)
        else:
            messagebox.showerror("Error", f"Archive failed: {db_out}")

    def navigate_to(self, name, page_class):
        #Router
        self.active_page_name = name
        
        if hasattr(self, 'nav_buttons') and self.nav_buttons:
            for b in self.nav_buttons.values():
                c = Theme.COLORS["sidebar_bg"]
                for part in ["frame", "content", "icon", "text"]: b[part].config(bg=c)
                b["icon"].config(fg=Theme.COLORS["icon_muted"])
                b["text"].config(fg=Theme.COLORS["icon_muted"])

        if name in self.nav_buttons:
            b = self.nav_buttons[name]
            bg = Theme.COLORS["error"] if name == "Admin Override" else Theme.COLORS["sidebar_active_bg"]
            for p in ["frame", "content", "icon", "text"]: b[p].config(bg=bg)
            b["icon"].config(fg="white")
            b["text"].config(fg="white")
            
        if hasattr(self, 'active_frame'): self.active_frame.destroy()
        self.active_frame = page_class(self.content_area, self)
        
        p = 0 if self.auth.current_user["role"] == "System Admin" else 25
        self.active_frame.pack(fill="both", expand=True, padx=p, pady=p)

    def _on_nav_enter(self, name):
        if name != self.active_page_name:
            b = self.nav_buttons[name]
            for p in ["frame", "content", "icon", "text"]: b[p].config(bg=Theme.COLORS["sidebar_hover_bg"])
            b["text"].config(fg="white"); b["icon"].config(fg="white")

    def _on_nav_leave(self, name):
        b = self.nav_buttons[name]
        is_active = (name == self.active_page_name)
        bg = Theme.COLORS["sidebar_active_bg"] if is_active else Theme.COLORS["sidebar_bg"]
        fg = "white" if is_active else Theme.COLORS["icon_muted"]
        for p in ["frame", "content", "icon", "text"]: b[p].config(bg=bg)
        b["text"].config(fg=fg); b["icon"].config(fg=fg)

    def logout_action(self):
        #Logout
        if messagebox.askyesno("Sign Out", "Are you sure you want to sign out and end your current session?"):
            self.auth.logout()
            self._fade_transition(self.render_login)

if __name__ == "__main__":
    try:
        app = MonitorApp()
        app.mainloop()
    except Exception as e:
        print(f"Critical failure: {e}")
        sys.exit(1)
