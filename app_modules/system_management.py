import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from theme import Theme
import csv
from datetime import datetime
import os

class ActivityHistory(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=Theme.COLORS["background"])
        self.db = controller.db
        self.tid = controller.auth.current_user["id"]
        self.user = controller.auth.current_user["username"]
        self.role = controller.auth.current_user["role"]
        
        header = tk.Frame(self, bg="white", padx=30, pady=20)
        header.pack(fill="x", pady=(0, 25))
        tk.Label(header, text="USER ACTIVITY LOGS", font=Theme.FONTS["title"], bg="white", fg=Theme.COLORS["primary"]).pack(side="left")
        
        sf = tk.Frame(self, bg=Theme.COLORS["background"])
        sf.pack(fill="x", pady=(0, 10))
        tk.Label(sf, text="Search Action:", bg=Theme.COLORS["background"]).pack(side="left")
        self.search_ent = ttk.Entry(sf, width=40); self.search_ent.pack(side="left", padx=10)
        tk.Button(sf, text="🔍 Filter Logs", command=self.load).pack(side="left")
        
        c = tk.Frame(self, bg="white", bd=1, relief="solid")
        c.pack(fill="both", expand=True)
        
        # Inner frame for tree and scrollbars
        tree_container = tk.Frame(c, bg="white")
        tree_container.pack(fill="both", expand=True)

        if self.role == "System Admin":
            self.tree = ttk.Treeview(tree_container, columns=("ID", "User", "Action", "Time"), show="headings")
            self.tree.heading("ID", text="#", anchor="center"); self.tree.column("ID", width=50, anchor="center", stretch=False)
            self.tree.heading("User", text="USER", anchor="center"); self.tree.column("User", width=120, anchor="center", stretch=False)
            self.tree.heading("Action", text="ACTIVITY RECORDED", anchor="center"); self.tree.column("Action", width=600, minwidth=400)
            self.tree.heading("Time", text="TIMESTAMP", anchor="center"); self.tree.column("Time", width=180, anchor="center", stretch=False)
        else:
            self.tree = ttk.Treeview(tree_container, columns=("ID", "Action", "Time"), show="headings")
            self.tree.heading("ID", text="#", anchor="center"); self.tree.column("ID", width=50, anchor="center", stretch=False)
            self.tree.heading("Action", text="ACTIVITY RECORDED", anchor="center"); self.tree.column("Action", width=700, minwidth=500)
            self.tree.heading("Time", text="TIMESTAMP", anchor="center"); self.tree.column("Time", width=180, anchor="center", stretch=False)
            
        v_sb = ttk.Scrollbar(tree_container, command=self.tree.yview)
        h_sb = ttk.Scrollbar(c, orient="horizontal", command=self.tree.xview)
        self.tree.config(yscrollcommand=v_sb.set, xscrollcommand=h_sb.set)
        
        v_sb.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)
        h_sb.pack(fill="x")
        self.load()

    def _mask_text(self, text):
        if not text: return ""
        if ": " in text:
            parts = text.split(": ", 1)
            val = parts[1]
            if len(val) > 2:
                masked_val = f"{val[0]}{'*' * (len(val)-2)}{val[-1]}"
            else:
                masked_val = "*" * len(val)
            return f"{parts[0]}: {masked_val}"
        
        import re
        # mask numbers but keep some structure
        return re.sub(r'\d+', lambda m: f"{m.group(0)[0]}{'*' * (len(m.group(0))-2)}{m.group(0)[-1]}" if len(m.group(0)) > 2 else "*" * len(m.group(0)), text)

    def _mask_user(self, user):
        if len(user) <= 2: return "**"
        return f"{user[0]}{'*' * (len(user)-2)}{user[-1]}"

    def load(self):
        #Audit
        self.tree.delete(*self.tree.get_children())
        q = self.search_ent.get().lower().strip()
        if self.role == "System Admin":
            # Admin sees all main logs, but hide redundant teacher awareness logs
            sql = f"SELECT * FROM {self.db.HISTORY} WHERE NOT (username != %s AND action LIKE 'Password reset successfully%%') ORDER BY timestamp DESC"
            params = [self.user]
            if q:
                sql = f"SELECT * FROM {self.db.HISTORY} WHERE NOT (username != %s AND action LIKE 'Password reset successfully%%') AND (lower(action) LIKE %s OR lower(username) LIKE %s) ORDER BY timestamp DESC"
                params = [self.user, f"%{q}%", f"%{q}%"]
        else:
            sql = f"SELECT * FROM {self.db.HISTORY} WHERE username = %s ORDER BY timestamp DESC"
            params = [self.user]
            if q:
                sql = f"SELECT * FROM {self.db.HISTORY} WHERE username = %s AND lower(action) LIKE %s ORDER BY timestamp DESC"
                params = [self.user, f"%{q}%"]
            
        rows = self.db.fetch_all(sql, tuple(params))
        if rows:
            for i, r in enumerate(rows, 1):
                tag = 'even' if i % 2 == 0 else 'odd'
                
                if self.role == "System Admin":
                    # Show clear User for Admin, mask only the Action
                    m_action = self._mask_text(r[2])
                    self.tree.insert("", "end", values=(i, r[1], m_action, r[3]), tags=(tag,))
                else:
                    # Full details for Teacher view
                    self.tree.insert("", "end", values=(i, r[2], r[3]), tags=(tag,))
        self.tree.tag_configure('even', background=Theme.COLORS["table_row_even"]); self.tree.tag_configure('odd', background=Theme.COLORS["table_row_odd"])

class SubjectList(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=Theme.COLORS["background"])
        self.db = controller.db
        self.tid = controller.auth.current_user["id"]
        self.user = controller.auth.current_user["username"]
        
        header = tk.Frame(self, bg="white", padx=30, pady=20)
        header.pack(fill="x", pady=(0, 25))
        tk.Label(header, text="SUBJECT MANAGEMENT", font=Theme.FONTS["title"], bg="white", fg=Theme.COLORS["primary"]).pack(side="left")
        
        f = tk.LabelFrame(self, text="SUBJECT DETAILS", bg="white", padx=20, pady=15)
        f.pack(fill="x", pady=(0, 20))
        tk.Label(f, text="Subject Name:", bg="white").pack(side="left")
        self.entry_var = tk.StringVar()
        ttk.Entry(f, textvariable=self.entry_var, width=40).pack(side="left", padx=10)
        
        self.add_btn = tk.Button(f, text="➕ Create New", bg=Theme.COLORS["primary"], fg="white", bd=0, padx=15, pady=6, command=self.create_subject)
        self.add_btn.pack(side="left", padx=5)
        self.edit_btn = tk.Button(f, text="✏️ Update", bg=Theme.COLORS["secondary"], fg="white", bd=0, padx=15, pady=6, command=self.update_subject, state="disabled")
        self.edit_btn.pack(side="left", padx=5)
        self.del_btn = tk.Button(f, text="🗑 Delete", bg=Theme.COLORS["error"], fg="white", bd=0, padx=15, pady=6, command=self.remove_subject, state="disabled")
        self.del_btn.pack(side="left", padx=5)

        table_box = tk.Frame(self, bg="white", padx=20, pady=20)
        table_box.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(table_box, columns=("ID", "Name"), show="headings", height=10)
        self.tree.heading("ID", text="#", anchor="center"); self.tree.column("ID", width=60, anchor="center", stretch=False)
        self.tree.heading("Name", text="Subject Description", anchor="center"); self.tree.column("Name", width=600, anchor="center")
        self.tree.pack(side="left", fill="both", expand=True)
        sb = ttk.Scrollbar(table_box, command=self.tree.yview); sb.pack(side="right", fill="y")
        self.tree.config(yscrollcommand=sb.set); self.tree.bind("<<TreeviewSelect>>", self.on_selection_change)
        self.load_table_data()

    def on_selection_change(self, e):
        sel = self.tree.selection()
        if sel:
            item = self.tree.item(sel[0])["values"]
            self.entry_var.set(item[1])
            self.edit_btn.config(state="normal"); self.del_btn.config(state="normal")

    def create_subject(self):
        #Save
        val = self.entry_var.get().strip()
        if not val or len(val) < 2: return messagebox.showerror("Error", "Invalid subject name.")
        if self.db.execute_query(f"INSERT INTO {self.db.SUBJECTS} (subject_name, teacher_id) VALUES (%s, %s)", (val, self.tid), user=self.user, action=f"Created subject: {val}"):
            messagebox.showinfo("Success", "Subject added."); self.entry_var.set(""); self.load_table_data()
        else: messagebox.showerror("Error", "Subject already exists.")

    def update_subject(self):
        #Edit
        sel = self.tree.selection()
        if not sel: return
        sid, val = sel[0], self.entry_var.get().strip()
        if not val or len(val) < 2: return messagebox.showerror("Error", "Invalid subject name.")
        if self.db.execute_query(f"UPDATE {self.db.SUBJECTS} SET subject_name=%s WHERE id=%s AND teacher_id=%s", (val, sid, self.tid), user=self.user, action=f"Updated subject to {val}"):
            messagebox.showinfo("Success", "Subject updated."); self.entry_var.set(""); self.load_table_data()

    def remove_subject(self):
        #Delete
        sel = self.tree.selection()
        if not sel: return
        sid = sel[0]
        if messagebox.askyesno("Confirm", "Delete subject and all its attendance records?"):
            if self.db.execute_query(f"DELETE FROM {self.db.SUBJECTS} WHERE id=%s AND teacher_id=%s", (sid, self.tid), user=self.user, action=f"Deleted subject ID {sid}"):
                messagebox.showinfo("Success", "Subject removed."); self.entry_var.set(""); self.load_table_data()

    def load_table_data(self):
        #Read
        # fill table
        self.tree.delete(*self.tree.get_children())
        rows = self.db.fetch_all(f"SELECT id, subject_name FROM {self.db.SUBJECTS} WHERE teacher_id = %s ORDER BY id ASC", (self.tid,))
        for i, r in enumerate(rows, 1):
            tag = 'even' if i % 2 == 0 else 'odd'
            self.tree.insert("", "end", iid=r[0], values=(i, r[1]), tags=(tag,))
        self.tree.tag_configure('even', background=Theme.COLORS["table_row_even"]); self.tree.tag_configure('odd', background=Theme.COLORS["table_row_odd"])

class AdminPanel(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=Theme.COLORS["background"])
        self.db, self.auth, self.controller = controller.db, controller.auth, controller
        self.user = self.auth.current_user["username"]
        
        header = tk.Frame(self, bg=Theme.COLORS["sidebar_bg"], padx=40, pady=25)
        header.pack(fill="x")
        tk.Label(header, text="GLOBAL SYSTEM ADMINISTRATION", font=("Inter", 20, "bold"), bg=Theme.COLORS["sidebar_bg"], fg="white").pack(anchor="w")
        
        footer = tk.Frame(self, bg=Theme.COLORS["sidebar_bg"], padx=40, pady=25)
        footer.pack(fill="x", side="bottom")
        tk.Button(footer, text="📦 Archive & Reset", bg=Theme.COLORS["sidebar_hover_bg"], fg="white", bd=0, padx=25, pady=10, command=self.controller.archive_database).pack(side="left")
        tk.Button(footer, text="🚪 Logout System", bg=Theme.COLORS["error"], fg="white", bd=0, padx=25, pady=10, command=self.controller.logout_action).pack(side="right")

        stats_outer = tk.Frame(self, bg=Theme.COLORS["background"], padx=30, pady=30)
        stats_outer.pack(fill="x")
        stats_outer.columnconfigure(0, weight=1); stats_outer.columnconfigure(1, weight=1)
        self.u_lbl = self.create_admin_stat(stats_outer, "TEACHER ACCOUNTS", "👤", 0)
        self.s_lbl = self.create_admin_stat(stats_outer, "TOTAL STUDENTS", "🎓", 1)

        main_content = tk.Frame(self, bg=Theme.COLORS["background"], padx=30)
        main_content.pack(fill="both", expand=True)

        left_pan = tk.Frame(main_content, bg="white", padx=25, pady=25, bd=1, relief="solid")
        left_pan.pack(side="left", fill="both", expand=True, padx=(0, 15))
        
        btn_f = tk.Frame(left_pan, bg="white")
        btn_f.pack(side="bottom", fill="x", pady=(15, 0))
        self.reset_btn = tk.Button(btn_f, text="🔑 Reset Credentials", bg=Theme.COLORS["primary"], fg="white", bd=0, pady=10, state="disabled", command=self.admin_reset_password)
        self.reset_btn.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.delete_btn = tk.Button(btn_f, text="🗑️ Remove Account", bg=Theme.COLORS["error"], fg="white", bd=0, pady=10, state="disabled", command=self.remove_user_action)
        self.delete_btn.pack(side="left", fill="x", expand=True)

        self.user_tree = ttk.Treeview(left_pan, columns=("ID", "Username", "Role"), show="headings", height=8)
        self.user_tree.heading("ID", text="#"); self.user_tree.column("ID", width=50, anchor="center")
        self.user_tree.heading("Username", text="USERNAME"); self.user_tree.column("Username", width=200)
        self.user_tree.heading("Role", text="ROLE"); self.user_tree.column("Role", width=140, anchor="center")
        self.user_tree.pack(side="top", fill="both", expand=True)

        right_pan = tk.Frame(main_content, bg="white", padx=25, pady=25, bd=1, relief="solid")
        right_pan.pack(side="left", fill="both", expand=True)
        
        # Table Container for scrollbars
        tree_frame = tk.Frame(right_pan, bg="white")
        tree_frame.pack(fill="both", expand=True)

        self.log_tree = ttk.Treeview(tree_frame, columns=("ID", "User", "Action", "Time"), show="headings", height=10)
        
        h_sb = ttk.Scrollbar(right_pan, orient="horizontal", command=self.log_tree.xview)
        v_sb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.log_tree.yview)
        self.log_tree.configure(xscrollcommand=h_sb.set, yscrollcommand=v_sb.set)

        self.log_tree.heading("ID", text="#"); self.log_tree.column("ID", width=40, anchor="center", stretch=False)
        self.log_tree.heading("User", text="USER"); self.log_tree.column("User", width=100, stretch=False)
        self.log_tree.heading("Action", text="ACTION"); self.log_tree.column("Action", width=400, minwidth=300)
        self.log_tree.heading("Time", text="TIME"); self.log_tree.column("Time", width=120, stretch=False)
        
        v_sb.pack(side="right", fill="y")
        self.log_tree.pack(side="left", fill="both", expand=True)
        h_sb.pack(fill="x")

        self.user_tree.bind("<<TreeviewSelect>>", self.on_user_select)
        self.load_dashboard_data()

    def create_admin_stat(self, parent, title, icon, col):
        card = tk.Frame(parent, bg="white", padx=25, pady=30, bd=1, relief="solid")
        card.grid(row=0, column=col, padx=15, sticky="nsew")
        
        inner = tk.Frame(card, bg="white")
        inner.pack(expand=True)
        
        tk.Label(inner, text=icon, font=("Segoe UI", 26), bg="white").pack(side="left", padx=(0, 15))
        
        text_f = tk.Frame(inner, bg="white")
        text_f.pack(side="left")
        
        lbl = tk.Label(text_f, text="0", font=("Inter", 32, "bold"), bg="white", fg=Theme.COLORS["text_dark"])
        lbl.pack(anchor="w")
        tk.Label(text_f, text=title, font=("Inter", 9, "bold"), bg="white", fg=Theme.COLORS["text_muted"]).pack(anchor="w")
        return lbl

    def on_user_select(self, e):
        sel = self.user_tree.selection()
        if sel:
            role = self.user_tree.item(sel[0])["values"][2]
            state = "disabled" if role == "System Admin" else "normal"
            self.reset_btn.config(state=state); self.delete_btn.config(state=state)

    def load_dashboard_data(self):
        #Load
        # reload tables and stats
        u_count = (self.db.fetch_one(f"SELECT COUNT(*) FROM {self.db.ACCOUNTS} WHERE role != 'System Admin'") or (0,))[0]
        s_count = (self.db.fetch_one(f"SELECT COUNT(DISTINCT student_id) FROM {self.db.STUDENTS}") or (0,))[0]
        self.u_lbl.config(text=u_count); self.s_lbl.config(text=s_count)

        self.user_tree.delete(*self.user_tree.get_children())
        users = self.db.fetch_all(f"SELECT id, username, role FROM {self.db.ACCOUNTS}")
        for i, (uid, un, role) in enumerate(users, 1):
            tag = 'sysadmin' if role == 'System Admin' else ('even' if i % 2 == 0 else 'odd')
            self.user_tree.insert("", "end", iid=uid, values=(i, un, role), tags=(tag,))
        
        self.log_tree.delete(*self.log_tree.get_children())
        # Filter out teacher awareness logs from admin dashboard to prevent "double" entries
        logs = self.db.fetch_all(f"""
            SELECT username, action, timestamp FROM {self.db.HISTORY} 
            WHERE NOT (username != %s AND action LIKE 'Password reset successfully (via Force Reset)%')
            ORDER BY timestamp DESC LIMIT 20
        """, (self.user,))
        
        import re
        for i, (un, act, ts) in enumerate(logs, 1):
            tag = 'even' if i % 2 == 0 else 'odd'
            time_str = ts.strftime("%I:%M %p") if isinstance(ts, datetime) else str(ts)[11:16]
            
            # clear username for admin view in dashboard
            if ": " in act:
                prefix, val = act.split(': ', 1)
                if len(val) > 2:
                    m_action = f"{prefix}: {val[0]}{'*' * (len(val)-2)}{val[-1]}"
                else:
                    m_action = f"{prefix}: {'*' * len(val)}"
            else:
                m_action = re.sub(r'\d+', lambda m: f"{m.group(0)[0]}{'*' * (len(m.group(0))-2)}{m.group(0)[-1]}" if len(m.group(0)) > 2 else "*" * len(m.group(0)), act)
                
            self.log_tree.insert("", "end", values=(i, un, m_action, time_str), tags=(tag,))
            
        self.user_tree.tag_configure('sysadmin', background=Theme.COLORS["table_header_bg"])
        for t in [self.user_tree, self.log_tree]:
            t.tag_configure('even', background=Theme.COLORS["table_row_even"]); t.tag_configure('odd', background=Theme.COLORS["table_row_odd"])

    def remove_user_action(self):
        #Delete
        sel = self.user_tree.selection()
        if not sel: return
        uid = sel[0]; username = self.user_tree.item(uid)["values"][1]
        if messagebox.askyesno("Confirm", f"Remove account for '{username}'?"):
            if self.db.execute_query(f"DELETE FROM {self.db.ACCOUNTS} WHERE id = %s", (uid,), user=self.user, action=f"Removed Teacher Account: {username}"):
                messagebox.showinfo("Success", f"Account '{username}' removed."); self.load_dashboard_data()

    def admin_reset_password(self):
        #Reset
        sel = self.user_tree.selection()
        if not sel: return
        uid = sel[0]; username = self.user_tree.item(uid)["values"][1]
        
        top = tk.Toplevel(self)
        top.title("Reset Credentials")
        
        # center window
        w, h = 400, 480
        sw = top.winfo_screenwidth()
        sh = top.winfo_screenheight()
        x = (sw/2) - (w/2)
        y = (sh/2) - (h/2)
        top.geometry('%dx%d+%d+%d' % (w, h, x, y))
        top.config(bg="white")
        
        top.transient(self.winfo_toplevel())
        top.grab_set()

        banner = tk.Frame(top, bg=Theme.COLORS["sidebar_bg"], height=80)
        banner.pack(fill="x")
        banner.pack_propagate(False)
        tk.Label(banner, text="🔒 RESET CREDENTIALS", font=("Inter", 14, "bold"), bg=Theme.COLORS["sidebar_bg"], fg="white").pack(side="left", padx=25)
        
        content = tk.Frame(top, bg="white", padx=40, pady=30)
        content.pack(fill="both", expand=True)

        tk.Label(content, text=f"Target Account: {username}", font=("Inter", 11, "bold"), bg="white", fg=Theme.COLORS["text_dark"]).pack(anchor="w", pady=(0, 25))
        
        def create_modern_entry(parent, label_text, is_password=True):
            tk.Label(parent, text=label_text, font=("Inter", 9, "bold"), bg="white", fg=Theme.COLORS["text_muted"]).pack(anchor="w", pady=(0, 5))
            wrapper = tk.Frame(parent, bg="white", bd=0, highlightthickness=1, highlightbackground=Theme.COLORS["border"], highlightcolor=Theme.COLORS["primary"])
            wrapper.pack(fill="x", pady=(0, 20))
            ent = tk.Entry(wrapper, font=("Inter", 11), bg="white", bd=0, insertbackground="black", show="*")
            ent.pack(side="left", fill="x", expand=True, padx=12, pady=12)
            
            eye_btn = tk.Label(wrapper, text="👁️", font=("Segoe UI", 11), bg="white", cursor="hand2", fg=Theme.COLORS["icon_muted"], padx=10)
            eye_btn.pack(side="right")
            
            def toggle(e=None):
                if ent.cget("show") == "*":
                    ent.config(show="")
                    eye_btn.config(text="🙈", fg=Theme.COLORS["secondary"])
                else:
                    ent.config(show="*")
                    eye_btn.config(text="👁️", fg=Theme.COLORS["icon_muted"])
            
            eye_btn.bind("<Button-1>", toggle)
            return ent

        p_ent = create_modern_entry(content, "NEW SECURE PASSWORD")
        pin_ent = create_modern_entry(content, "NEW RECOVERY PIN (OTP)")
        
        def confirm():
            p, pin = p_ent.get().strip(), pin_ent.get().strip()
            if not p or not pin:
                messagebox.showwarning("Incomplete", "Both fields are required to override credentials.", parent=top)
                return
            if self.db.execute_query(f"UPDATE {self.db.ACCOUNTS} SET password=%s, recovery_pin=%s WHERE id=%s", (self.auth._hash(p), self.auth._hash(pin), uid)):
                self.db.log_action(self.user, f"Password reset successfully (via Force Reset) for account: {username}")
                self.db.log_action(username, "Password reset successfully (via Force Reset)")
                messagebox.showinfo("System Alert", f"Credentials for '{username}' successfully replaced.", parent=top)
                top.destroy()
                self.load_dashboard_data()
                
        tk.Button(content, text="APPLY CHANGES", bg=Theme.COLORS["primary"], fg="white", font=("Inter", 10, "bold"), bd=0, pady=12, cursor="hand2", command=confirm).pack(fill="x", pady=(10, 0))
