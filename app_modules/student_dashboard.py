import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from theme import Theme
from datetime import datetime
import csv
import os
from PIL import Image, ImageTk
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill

import threading

class Dashboard(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=Theme.COLORS["background"])
        self.db = controller.db
        self.tid = controller.auth.current_user["id"]
        self.user = controller.auth.current_user["username"]
        
        # banner section
        hero_container = tk.Frame(self, bg=Theme.COLORS["background"], padx=20, pady=5)
        hero_container.pack(fill="x")
        
        banner = tk.Frame(hero_container, bg=Theme.COLORS["sidebar_bg"], padx=40, pady=10)
        banner.pack(fill="x")
        banner.grid_columnconfigure(0, weight=1)

        text_frame = tk.Frame(banner, bg=Theme.COLORS["sidebar_bg"])
        text_frame.grid(row=0, column=0, sticky="w")

        hour = datetime.now().hour
        if 5 <= hour < 12: g = "Good Morning"
        elif 12 <= hour < 18: g = "Good Afternoon"
        else: g = "Good Evening"

        tk.Label(text_frame, text=f"{g}, Teacher {self.user.title()}!", 
                 font=Theme.FONTS["hero"], bg=Theme.COLORS["sidebar_bg"], fg="white").pack(anchor="w", pady=(0, 0))

        self.clock_lbl = tk.Label(text_frame, text="", 
                                  font=("Inter", 10, "bold"), bg=Theme.COLORS["sidebar_bg"], fg=Theme.COLORS["stat_clock"])
        self.clock_lbl.pack(anchor="w")
        self.update_clock()

        try:
            img_path = os.path.join("assets", "teacher_banner_illustration.png")
            if os.path.exists(img_path):
                from PIL import ImageDraw, ImageFilter
                img = Image.open(img_path).convert("RGBA")
                
                img.thumbnail((320, 120), Image.Resampling.LANCZOS)
                
                radius = 15
                mask = Image.new('L', img.size, 0)
                draw = ImageDraw.Draw(mask)
                draw.rounded_rectangle((0, 0, img.size[0], img.size[1]), radius=radius, fill=255)
                
                rounded_img = Image.new("RGBA", img.size, (0, 0, 0, 0))
                rounded_img.paste(img, (0, 0), mask=mask)
                
                shadow_color = (0, 0, 0, 60)
                shadow_size = (rounded_img.size[0] + 6, rounded_img.size[1] + 6)
                shadow = Image.new("RGBA", shadow_size, (0,0,0,0))
                shadow_draw = ImageDraw.Draw(shadow)
                shadow_draw.rounded_rectangle((2, 2, rounded_img.size[0] + 2, rounded_img.size[1] + 2), radius=radius, fill=shadow_color)
                shadow = shadow.filter(ImageFilter.GaussianBlur(3))
                
                bg_color = Theme.COLORS["sidebar_bg"]
                rgb_bg = tuple(int(bg_color[i:i+2], 16) for i in (1, 3, 5)) + (255,)
                final_canvas = Image.new("RGBA", shadow.size, rgb_bg)
                final_canvas.paste(shadow, (0,0), shadow)
                final_canvas.paste(rounded_img, (0,0), rounded_img)

                self.banner_img = ImageTk.PhotoImage(final_canvas)
                img_lbl = tk.Label(banner, image=self.banner_img, bg=Theme.COLORS["sidebar_bg"], bd=0)
                img_lbl.grid(row=0, column=1, padx=(10, 0), sticky="e")
        except: pass

        stats_outer = tk.Frame(self, bg=Theme.COLORS["background"], padx=20, pady=15)
        stats_outer.pack(fill="x")
        
        for i in range(4): stats_outer.columnconfigure(i, weight=1)
        
        # dashboard_cards
        self.cards = {}
        self.cards["st"] = self.create_modern_card(stats_outer, "ENROLLED STUDENTS", "...", "👥", Theme.COLORS["stat_blue"], 0)
        self.cards["sb"] = self.create_modern_card(stats_outer, "SUBJECTS", "...", "📚", Theme.COLORS["stat_green"], 1)
        self.cards["pr"] = self.create_modern_card(stats_outer, "PRESENT TODAY", "...", "✅", Theme.COLORS["stat_amber"], 2)
        self.cards["rt"] = self.create_modern_card(stats_outer, "ATTENDANCE RATE", "...", "📈", Theme.COLORS["stat_pink"], 3)

        content = tk.Frame(self, bg=Theme.COLORS["background"], padx=20)
        content.pack(fill="both", expand=True)

        # Mousewheel scroll helpers
        def _bind_mousewheel(canvas):
            if canvas.winfo_exists():
                canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units") if canvas.winfo_exists() else canvas.unbind_all("<MouseWheel>"))
        def _unbind_mousewheel(canvas):
            try:
                canvas.unbind_all("<MouseWheel>")
            except:
                pass

        # RECENT ACTIVITY PANEL (LEFT)
        self.activity_panel = tk.Frame(content, bg="white", padx=25, pady=25, bd=0, highlightthickness=1, highlightbackground=Theme.COLORS["border"])
        self.activity_panel.pack(side="left", fill="both", expand=True, padx=(0, 12))
        
        # accent top bar
        act_accent = tk.Frame(self.activity_panel, bg=Theme.COLORS["primary"], height=4)
        act_accent.place(relx=0, rely=0, relwidth=1)
        
        tk.Label(self.activity_panel, text="🕒  RECENT ACTIVITY LOG", font=("Inter", 10, "bold"), bg="white", fg=Theme.COLORS["text_dark"]).pack(anchor="w", pady=(10, 15))
        
        # Scrollable area for Activity
        act_container = tk.Frame(self.activity_panel, bg="white")
        act_container.pack(fill="both", expand=True)
        
        self.act_canvas = tk.Canvas(act_container, bg="white", highlightthickness=0)
        self.act_scrollbar = ttk.Scrollbar(act_container, orient="vertical", command=self.act_canvas.yview)
        self.activity_list_frame = tk.Frame(self.act_canvas, bg="white")
        
        # Configure scroll behavior
        self.activity_list_frame.bind(
            "<Configure>", 
            lambda e: self.act_canvas.configure(scrollregion=self.act_canvas.bbox("all"))
        )
        self.act_canvas_window = self.act_canvas.create_window((0, 0), window=self.activity_list_frame, anchor="nw")
        
        # Keep inner frame fitting canvas width
        def _on_act_canvas_configure(e):
            self.act_canvas.itemconfig(self.act_canvas_window, width=e.width)
        self.act_canvas.bind('<Configure>', _on_act_canvas_configure)
        
        self.act_canvas.pack(side="left", fill="both", expand=True)
        
        self.act_canvas.bind("<Enter>", lambda e: _bind_mousewheel(self.act_canvas))
        self.act_canvas.bind("<Leave>", lambda e: _unbind_mousewheel(self.act_canvas))

        tk.Label(self.activity_list_frame, text="Loading activity...", font=("Inter", 10, "italic"), bg="white", fg=Theme.COLORS["icon_muted"]).pack(pady=20)

        # ABSENT TODAY PANEL (RIGHT)
        self.abs_panel = tk.Frame(content, bg="white", padx=25, pady=25, bd=0, highlightthickness=1, highlightbackground=Theme.COLORS["border"], width=400)
        self.abs_panel.pack(side="left", fill="y")
        self.abs_panel.pack_propagate(False)
        
        # accent top bar (red)
        abs_accent = tk.Frame(self.abs_panel, bg=Theme.COLORS["error"], height=4)
        abs_accent.place(relx=0, rely=0, relwidth=1)

        tk.Label(self.abs_panel, text="🔴  ABSENT TODAY", font=("Inter", 10, "bold"), bg="white", fg=Theme.COLORS["error"]).pack(anchor="w", pady=(10, 15))
        
        # Scrollable area for Absent list
        abs_container = tk.Frame(self.abs_panel, bg="white")
        abs_container.pack(fill="both", expand=True)
        
        self.abs_canvas = tk.Canvas(abs_container, bg="white", highlightthickness=0)
        self.abs_scrollbar = ttk.Scrollbar(abs_container, orient="vertical", command=self.abs_canvas.yview)
        self.abs_list_frame = tk.Frame(self.abs_canvas, bg="white")
        
        # Configure scroll behavior
        self.abs_list_frame.bind(
            "<Configure>", 
            lambda e: self.abs_canvas.configure(scrollregion=self.abs_canvas.bbox("all"))
        )
        self.abs_canvas_window = self.abs_canvas.create_window((0, 0), window=self.abs_list_frame, anchor="nw")
        
        # Keep inner frame fitting canvas width
        def _on_abs_canvas_configure(e):
            self.abs_canvas.itemconfig(self.abs_canvas_window, width=e.width)
        self.abs_canvas.bind('<Configure>', _on_abs_canvas_configure)
        
        self.abs_canvas.pack(side="left", fill="both", expand=True)
        
        self.abs_canvas.bind("<Enter>", lambda e: _bind_mousewheel(self.abs_canvas))
        self.abs_canvas.bind("<Leave>", lambda e: _unbind_mousewheel(self.abs_canvas))

        tk.Label(self.abs_list_frame, text="Checking absences...", font=("Inter", 10, "italic"), bg="white", fg=Theme.COLORS["icon_muted"]).pack(pady=20)

        threading.Thread(target=self._load_dashboard_data, daemon=True).start()

    def update_clock(self):
        try:
            cur_time = datetime.now().strftime("%A, %B %d, %Y | %I:%M:%S %p")
            self.clock_lbl.config(text=f"📅 {cur_time}")
            self.after(1000, self.update_clock)
        except: pass

    def _load_dashboard_data(self):
        #Load
        try:
            today_iso = datetime.now().strftime("%Y-%m-%d")
            
            st = (self.db.fetch_one(f"SELECT COUNT(DISTINCT student_id) FROM {self.db.STUDENTS} WHERE teacher_id = %s", (self.tid,)) or (0,))[0]
            sb = (self.db.fetch_one(f"SELECT COUNT(*) FROM {self.db.SUBJECTS} WHERE teacher_id = %s", (self.tid,)) or (0,))[0]
            
            p_count = 0
            rate = "0%"
            try:
                p_data = self.db.fetch_one(f"""
                    SELECT COUNT(DISTINCT student_id) 
                    FROM {self.db.ATTENDANCE} 
                    WHERE date = %s AND teacher_id = %s AND UPPER(status) = 'PRESENT'
                """, (today_iso, self.tid))
                p_count = p_data[0] if p_data else 0
                rate = f"{(p_count / st * 100):.1f}%" if st > 0 else "0%"
            except: pass

            logs = self.db.fetch_all(f"SELECT action, timestamp FROM {self.db.HISTORY} WHERE username = %s ORDER BY timestamp DESC LIMIT 5", (self.user,))
            
            abs_today = self.db.fetch_all(f"""
                SELECT s.full_name FROM {self.db.STUDENTS} s 
                JOIN {self.db.ATTENDANCE} a ON s.student_id = a.student_id AND s.teacher_id = a.teacher_id
                WHERE a.date = %s AND a.teacher_id = %s
                GROUP BY s.student_id, s.full_name
                HAVING SUM(CASE WHEN UPPER(a.status) = 'PRESENT' THEN 1 ELSE 0 END) = 0
                AND SUM(CASE WHEN UPPER(a.status) = 'ABSENT' THEN 1 ELSE 0 END) > 0
                LIMIT 10
            """, (today_iso, self.tid))
            
            att_exists = (self.db.fetch_one(f"SELECT COUNT(*) FROM {self.db.ATTENDANCE} WHERE date = %s AND teacher_id = %s", (today_iso, self.tid)) or (0,))[0] > 0

            self.after(0, lambda: self._update_ui(st, sb, p_count, rate, logs, abs_today, att_exists))
        except Exception as e:
            print(f"Dashboard Load Error: {e}")

    def _update_ui(self, st, sb, p_count, rate, logs, abs_today, att_exists):
        self.cards["st"]["val"].config(text=st)
        self.cards["sb"]["val"].config(text=sb)
        self.cards["pr"]["val"].config(text=p_count)
        self.cards["rt"]["val"].config(text=rate)

        for w in self.activity_list_frame.winfo_children(): w.destroy()
        if logs:
            for act, ts in logs:
                log_item = tk.Frame(self.activity_list_frame, bg="white", pady=10)
                log_item.pack(fill="x")
                
                # small decorative circle bullet
                bullet = tk.Frame(log_item, bg=Theme.COLORS["primary"], width=6, height=6)
                bullet.pack(side="left", padx=(5, 12))
                
                # action text
                tk.Label(log_item, text=act, font=("Inter", 10), bg="white", fg=Theme.COLORS["text_dark"], anchor="w").pack(side="left", fill="x", expand=True)
                
                # time text
                time_str = ts.strftime("%I:%M %p") if isinstance(ts, datetime) else str(ts)[11:16]
                tk.Label(log_item, text=time_str, font=("Inter", 9), bg="white", fg=Theme.COLORS["icon_muted"]).pack(side="right", padx=5)
                
                # separator line
                sep = tk.Frame(self.activity_list_frame, bg=Theme.COLORS["border"], height=1)
                sep.pack(fill="x")
        else:
            tk.Label(self.activity_list_frame, text="No recent activity logged.", font=("Inter", 10, "italic"), bg="white", fg=Theme.COLORS["icon_muted"]).pack(pady=20)

        for w in self.abs_list_frame.winfo_children(): w.destroy()
        if abs_today:
            for (name,) in abs_today:
                # Beautiful item card frame
                item = tk.Frame(self.abs_list_frame, bg="#FFF5F5", highlightthickness=1, highlightbackground="#FFE3E3", bd=0)
                item.pack(fill="x", pady=6)
                
                # Red left indicator bar
                indicator = tk.Frame(item, bg=Theme.COLORS["error"], width=4)
                indicator.pack(side="left", fill="y")
                
                # Padding wrapper inside item card
                inner_content = tk.Frame(item, bg="#FFF5F5", padx=12, pady=10)
                inner_content.pack(side="left", fill="both", expand=True)
                
                # Emoji + Name layout
                tk.Label(inner_content, text="⚠️", font=("Segoe UI", 10), bg="#FFF5F5", fg=Theme.COLORS["error"]).pack(side="left", padx=(0, 8))
                
                txt_container = tk.Frame(inner_content, bg="#FFF5F5")
                txt_container.pack(side="left", fill="y")
                
                tk.Label(txt_container, text=name, font=("Inter", 10, "bold"), bg="#FFF5F5", fg=Theme.COLORS["text_dark"]).pack(anchor="w")
                tk.Label(txt_container, text="Marked Absent today", font=("Inter", 8), bg="#FFF5F5", fg="gray").pack(anchor="w", pady=(2, 0))
        else:
            msg = "No total absences today!"
            if st == 0: msg = "No students enrolled yet."
            elif not att_exists: msg = "No attendance recorded today."
            
            # Beautiful status state card
            card_empty = tk.Frame(self.abs_list_frame, bg="#F4FAF7", highlightthickness=1, highlightbackground="#D1F0E1", bd=0, pady=25)
            card_empty.pack(fill="x", pady=10)
            
            tk.Label(card_empty, text="⭐", font=("Segoe UI", 18), bg="#F4FAF7", fg=Theme.COLORS["success"]).pack()
            tk.Label(card_empty, text=msg, font=("Inter", 10, "bold"), bg="#F4FAF7", fg=Theme.COLORS["success"], wraplength=280, justify="center").pack(pady=(10, 0))

    def create_modern_card(self, parent, title, value, icon, accent, col):
        card = tk.Frame(parent, bg="white", padx=20, pady=25, bd=0, highlightthickness=1, 
                        highlightbackground=Theme.COLORS["border"])
        card.grid(row=0, column=col, padx=10, sticky="nsew")
        
        accent_bar = tk.Frame(card, bg=accent, height=4)
        accent_bar.place(relx=0, rely=0, relwidth=1)
        
        tk.Label(card, text=icon, font=("Segoe UI", 20), bg="white", fg=accent).pack(pady=(10, 5))
        
        val_lbl = tk.Label(card, text=value, font=("Inter", 26, "bold"), bg="white", fg=Theme.COLORS["text_dark"])
        val_lbl.pack(pady=2)
        tk.Label(card, text=title, font=("Inter", 8, "bold"), bg="white", fg=Theme.COLORS["text_muted"]).pack(pady=(5, 10))

        return {"frame": card, "val": val_lbl}

class StudentList(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=Theme.COLORS["background"])
        self.db = controller.db
        self.tid = controller.auth.current_user["id"]
        self.user = controller.auth.current_user["username"]
        
        header = tk.Frame(self, bg="white", padx=30, pady=20)
        header.pack(fill="x", pady=(0, 25))
        tk.Label(header, text="STUDENT RECORDS", font=Theme.FONTS["title"], 
                 bg="white", fg=Theme.COLORS["primary"]).pack(side="left")
        tk.Label(header, text="", font=("Inter", 9), 
                 bg="white", fg="gray").pack(side="left", padx=15, pady=(5, 0))
        
        self.create_form()
        self.create_table()
        self.load_data()

    def create_form(self):
        f = tk.Frame(self, bg="white", padx=25, pady=25)
        f.pack(fill="x", pady=(0, 20))
        tk.Label(f, text="REGISTRATION & UPDATES", font=("Inter", 9, "bold"), bg="white", fg=Theme.COLORS["primary"]).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0,15))
        
        self.vars = {k: tk.StringVar() for k in ["sid", "name", "addr", "cont", "guard"]}
        
        grid_config = [
            ("Student ID*", "sid", 1, 0),
            ("Full Name*", "name", 1, 1),
            ("Contact*", "cont", 1, 2),
            ("Address", "addr", 3, 0),
            ("Guardian", "guard", 3, 1)
        ]
        
        for label, key, r, c in grid_config:
            tk.Label(f, text=label, bg="white").grid(row=r, column=c, sticky="w", padx=5)
            e_width = 22 if c == 2 or c == 0 else 35
            ent = ttk.Entry(f, textvariable=self.vars[key], width=e_width)
            ent.grid(row=r+1, column=c, sticky="we", padx=5, pady=(2, 10))
            if key == "sid": self.sid_ent = ent

        btn_panel = tk.Frame(f, bg="white")
        btn_panel.grid(row=4, column=2, sticky="e", pady=10)
        
        tk.Button(btn_panel, text="💾 Save Record", bg=Theme.COLORS["primary"], fg="white", bd=0, padx=15, pady=6, command=self.save).pack(side="left", padx=5)
        tk.Button(btn_panel, text="🧹 Clear", bg=Theme.COLORS["text_muted"], fg="white", bd=0, padx=15, pady=6, command=self.clear).pack(side="left", padx=5)
        self.del_btn = tk.Button(btn_panel, text="🗑 Delete", bg=Theme.COLORS["error"], fg="white", bd=0, padx=15, pady=6, command=self.delete, state="disabled")
        self.del_btn.pack(side="left", padx=5)

        tk.Frame(self, bg=Theme.COLORS["background"], height=10).pack()
        sf = tk.Frame(self, bg=Theme.COLORS["background"])
        sf.pack(fill="x", pady=(10, 5))
        tk.Label(sf, text="🔍 Search Student:", bg=Theme.COLORS["background"], font=("Segoe UI", 9, "bold")).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.load_data())
        ttk.Entry(sf, textvariable=self.search_var, width=40).pack(side="left", padx=10)
        
        # Integration Actions
        act_frame = tk.Frame(sf, bg=Theme.COLORS["background"])
        act_frame.pack(side="right")

        tk.Button(act_frame, text="📥 Batch Import", bg=Theme.COLORS["primary"], fg="white", bd=0, padx=15, pady=5, command=self.import_students).pack(side="left", padx=5)
        tk.Button(act_frame, text="📑 Export List", bg=Theme.COLORS["success"], fg="white", bd=0, padx=15, pady=5, command=self.export_masterlist).pack(side="left", padx=5)
        tk.Button(act_frame, text="🛡️ Activity Logs", bg=Theme.COLORS["sidebar_bg"], fg="white", bd=0, padx=15, pady=5, command=self.generate_audit).pack(side="left", padx=5)
        
        tk.Button(sf, text="Get Template", font=("Inter", 8, "underline"), bg=Theme.COLORS["background"], fg=Theme.COLORS["primary"], bd=0, cursor="hand2", command=self.download_template).pack(side="right", padx=10)

    def create_table(self):
        container = tk.Frame(self, bg="white", padx=25, pady=25)
        container.pack(fill="both", expand=True, pady=(10, 0))

        cols = ("ID", "SID", "Name", "Addr", "Contact", "Guardian")
        self.tree = ttk.Treeview(container, columns=cols, show="headings")
        
        self.tree.heading("ID", text="#", anchor="center"); self.tree.column("ID", width=50, anchor="center", stretch=False)
        self.tree.heading("SID", text="STUDENT ID", anchor="center"); self.tree.column("SID", width=130, anchor="center")
        self.tree.heading("Name", text="FULL NAME OF STUDENT", anchor="center"); self.tree.column("Name", width=250, anchor="w")
        self.tree.heading("Addr", text="ADDRESS", anchor="center"); self.tree.column("Addr", width=280, anchor="w")
        self.tree.heading("Contact", text="CONTACT", anchor="center"); self.tree.column("Contact", width=140, anchor="center")
        self.tree.heading("Guardian", text="PARENT / GUARDIAN", anchor="center"); self.tree.column("Guardian", width=200, anchor="w")
        
        self.tree.pack(side="left", fill="both", expand=True)
        sb = ttk.Scrollbar(container, command=self.tree.yview); sb.pack(side="right", fill="y")
        self.tree.config(yscrollcommand=sb.set)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    def save(self):
        #Save
        d = {k: v.get().strip() for k, v in self.vars.items()}
        if not d["sid"] or not d["name"] or not d["cont"]:
            return messagebox.showerror("Required Fields", "Please provide the Student ID, Full Name, and Contact.")
        
        if any(char.isdigit() for char in d["name"]):
            return messagebox.showerror("Validation Error", "Full Name should only contain letters and spaces.")
            
        clean_cont = d["cont"].replace("+", "").replace("-", "").replace(" ", "")
        if not clean_cont.isdigit():
            return messagebox.showerror("Validation Error", "Contact number must contain only digits.")
        
        existing = self.db.fetch_one(f"SELECT id FROM {self.db.STUDENTS} WHERE student_id = %s AND teacher_id = %s", (d["sid"], self.tid))
        
        if str(self.sid_ent.cget("state")) == "normal" and existing:
            return messagebox.showerror("Duplicate Record", f"Student ID '{d['sid']}' is already registered in your class.")

        sql = f"""
            INSERT INTO {self.db.STUDENTS} (student_id, full_name, address, contact, guardian_name, teacher_id) 
            VALUES (%s,%s,%s,%s,%s,%s) 
            ON DUPLICATE KEY UPDATE 
            full_name=VALUES(full_name), address=VALUES(address), contact=VALUES(contact), guardian_name=VALUES(guardian_name)
        """
        success = self.db.execute_query(sql, (d["sid"], d["name"].title(), d["addr"], d["cont"], d["guard"], self.tid),
                                       user=self.user, action=f"Saved student {d['sid']}")
        
        if success:
            messagebox.showinfo("Success", "The student record has been saved successfully.")
            self.load_data(); self.clear()
        else:
            messagebox.showerror("Error", "A database error occurred.")

    def delete(self):
        #Delete
        sel = self.tree.selection()
        if not sel: return
        sid = self.tree.item(sel[0])["values"][1]
        if sid == "---":
            return
        if messagebox.askyesno("Confirm Deletion", f"Are you sure you want to permanently remove student {sid} from the student list?\n\nThis action cannot be undone."):
            if self.db.execute_query(f"DELETE FROM {self.db.STUDENTS} WHERE student_id = %s AND teacher_id = %s", (sid, self.tid), user=self.user, action=f"Deleted student {sid}"):
                messagebox.showinfo("Success", "The student record has been removed.")
                self.load_data(); self.clear()

    def load_data(self):
        #Read
        self.tree.delete(*self.tree.get_children())
        search_q = self.search_var.get().strip()
        
        if search_q:
            q = f"SELECT * FROM {self.db.STUDENTS} WHERE (full_name LIKE %s OR student_id LIKE %s) AND teacher_id = %s"
            params = (f"%{search_q}%", f"%{search_q}%", self.tid)
        else:
            q = f"SELECT * FROM {self.db.STUDENTS} WHERE teacher_id = %s"
            params = (self.tid,)
            
        rows = self.db.fetch_all(q, params)
        if not rows:
            self.tree.insert("", "end", values=("0", "---", "No student records found", "---", "---", "---"))
        else:
            for i, r in enumerate(rows, 1):
                tag = 'even' if i % 2 == 0 else 'odd'
                self.tree.insert("", "end", values=(i,) + r[1:], tags=(tag,))
        self.tree.tag_configure('even', background=Theme.COLORS["table_row_even"])
        self.tree.tag_configure('odd', background=Theme.COLORS["table_row_odd"])

    def on_select(self, e):
        sel = self.tree.selection()
        if not sel: return
        v = self.tree.item(sel[0])["values"]
        if v[1] == "---":
            self.clear()
            return
        for k, idx in zip(["sid", "name", "addr", "cont", "guard"], range(1, 6)):
            self.vars[k].set(v[idx] if v[idx] else "")
        self.sid_ent.config(state="disabled")
        self.del_btn.config(state="normal")

    def clear(self):
        for v in self.vars.values(): v.set("")
        self.sid_ent.config(state="normal")
        self.del_btn.config(state="disabled")

    def export_masterlist(self):
        #Export
        from report_utils import ReportExporter
        curr_year = datetime.now().year
        filename = f"Official_Student_List_{curr_year}.xlsx"
        export_dir = os.path.join("reports", "exports")
        if not os.path.exists(export_dir): os.makedirs(export_dir)

        path = filedialog.asksaveasfilename(
            initialdir=export_dir, initialfile=filename, defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")]
        )
        if not path: return

        try:
            success = ReportExporter.export_masterlist(
                db=self.db, teacher_id=self.tid, teacher_name=self.user, path=path
            )
            if success is True:
                self.db.log_action(self.user, "Exported Student List")
                messagebox.showinfo("Export Success", f"Exported successfully.\n\nFile: {os.path.basename(path)}")
            else:
                messagebox.showerror("Export Error", f"Failed to export: {success}")
        except Exception as e:
            messagebox.showerror("Export Error", f"An error occurred: {e}")

    def download_template(self):
        from report_utils import DataIntegrationManager
        path = filedialog.asksaveasfilename(defaultextension=".xlsx", initialfile="Student_Import_Template.xlsx", filetypes=[("Excel files", "*.xlsx")])
        if path:
            res = DataIntegrationManager.get_import_template(path)
            if res is True: messagebox.showinfo("Success", "Template downloaded! Please fill it out following the instructions.")
            else: messagebox.showerror("Error", res)

    def import_students(self):
        #Import
        from report_utils import DataIntegrationManager
        path = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx")])
        if not path: return
        
        if messagebox.askyesno("Confirm Import", "This will integrate external data into the system. Proceed?"):
            res = DataIntegrationManager.import_students_from_excel(self.db, self.tid, path)
            if res["success"]:
                msg = f"Integration Successful!\n\nImported: {res['imported']}\nSkipped (Duplicates): {res['skipped']}"
                if res["errors"]: msg += f"\n\nErrors encountered in {len(res['errors'])} records."
                messagebox.showinfo("System Integration", msg)
                self.load_data()
                self.db.log_action(self.user, f"Batch Integrated {res['imported']} students from Excel")
            else:
                messagebox.showerror("Integration Failed", res["message"])

    def generate_audit(self):
        from report_utils import DataIntegrationManager
        export_dir = os.path.join("reports", "audit")
        if not os.path.exists(export_dir): os.makedirs(export_dir)
        path = os.path.join(export_dir, f"Activity_Log_{self.user}_{datetime.now().strftime('%Y%m%d')}.xlsx")
        
        result = DataIntegrationManager.generate_integration_audit_log(self.db, self.tid, path)
        if result is True:
            messagebox.showinfo("Logging Complete", f"User Activity Logs generated successfully.\n\nFile: {os.path.basename(path)}")
            os.startfile(os.path.dirname(path))
        else:
            messagebox.showerror("Integration Error", str(result))
