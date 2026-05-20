import tkinter as tk
from tkinter import ttk, messagebox, filedialog, BooleanVar
from theme import Theme
from datetime import datetime
import csv
import os
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from tkcalendar import DateEntry

class AttendanceBook(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=Theme.COLORS["background"])
        self.db = controller.db
        self.tid = controller.auth.current_user["id"]
        self.user = controller.auth.current_user["username"]
        
        # header
        header = tk.Frame(self, bg="white", padx=30, pady=20)
        header.pack(fill="x", pady=(0, 25))
        tk.Label(header, text="CLASS ATTENDANCE", font=Theme.FONTS["title"], 
                 bg="white", fg=Theme.COLORS["primary"]).pack(side="left")
        
        # batch attendance
        config_area = tk.Frame(self, bg="white", padx=25, pady=25)
        config_area.pack(fill="x", pady=(0, 20))
        tk.Label(config_area, text="BATCH ATTENDANCE MODE", font=("Inter", 9, "bold"), bg="white", fg=Theme.COLORS["primary"]).grid(row=0, column=0, columnspan=5, sticky="w", pady=(0,15))
        
        tk.Label(config_area, text="1. Select Subject:", bg="white").grid(row=1, column=0, sticky="w")
        self.subject_cb = ttk.Combobox(config_area, width=25, state="readonly")
        self.subject_cb.grid(row=2, column=0, padx=(0, 20))
        self.refresh_subject_list()

        tk.Label(config_area, text="2. Select Date:", bg="white").grid(row=1, column=1, sticky="w")
        self.date_e = DateEntry(config_area, width=15, background=Theme.COLORS["primary"],
                                foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.date_e.grid(row=2, column=1, padx=(0, 20))

        tk.Button(config_area, text="📥 Load Student List", bg=Theme.COLORS["secondary"], fg="white", bd=0, padx=20, pady=8, 
                  command=self.start_batch_marking).grid(row=2, column=2, padx=(10, 0))

        # marking area
        self.batch_outer = tk.Frame(self, bg="white", padx=25, pady=20)
        self.batch_inner = None 
        
        # history list
        self.history_panel = tk.Frame(self, bg="white", padx=25, pady=25)
        self.history_panel.pack(fill="both", expand=True)
        
        # filters
        th_frame = tk.Frame(self.history_panel, bg="white")
        th_frame.pack(fill="x", pady=(0, 15))
        tk.Label(th_frame, text="LOG FILTERS:", font=("Inter", 9, "bold"), bg="white", fg=Theme.COLORS["primary"]).pack(side="left")
        
        # date filter
        tk.Label(th_frame, text="Date:", bg="white", font=("Inter", 9)).pack(side="left", padx=(15, 5))
        self.dt_f = DateEntry(th_frame, width=11, date_pattern='yyyy-mm-dd')
        self.dt_f.pack(side="left", padx=5)

        # subject filter
        tk.Label(th_frame, text="SUBJECT:", bg="white", font=("Inter", 9, "bold")).pack(side="left", padx=(15, 5))
        self.sb_f = ttk.Combobox(th_frame, width=15, state="readonly")
        self.sb_f.pack(side="left", padx=5)
        
        subs = [s[0] for s in self.db.fetch_all(f"SELECT subject_name FROM {self.db.SUBJECTS} WHERE teacher_id = %s", (self.tid,))]
        self.sb_f["values"] = ["ALL SUBJECTS"] + subs
        self.sb_f.set("ALL SUBJECTS")

        tk.Button(th_frame, text="Apply Filters", bg=Theme.COLORS["primary"], fg="white", bd=0, padx=10, pady=5, command=self.load_history).pack(side="left", padx=10)
        
        tk.Button(th_frame, text="✏️ Edit Status", bg=Theme.COLORS["secondary"], fg="white", bd=0, padx=12, pady=5, command=self.edit_record).pack(side="left", padx=5)
        tk.Button(th_frame, text="📥 Export Subject Report", bg=Theme.COLORS["success"], fg="white", bd=0, padx=12, pady=5, command=self.export).pack(side="right")

        # log table
        c = tk.Frame(self.history_panel, bg="white")
        c.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(c, columns=("ID", "SID", "Name", "Subject", "Date", "Status"), show="headings", height=12)
        
        self.tree.heading("ID", text="#", anchor="center"); self.tree.column("ID", width=50, anchor="center", stretch=False)
        self.tree.heading("SID", text="STUDENT ID", anchor="center"); self.tree.column("SID", width=120, anchor="center")
        self.tree.heading("Name", text="FULL NAME OF STUDENT", anchor="center"); self.tree.column("Name", width=250, anchor="w")
        self.tree.heading("Subject", text="SUBJECT", anchor="center"); self.tree.column("Subject", width=200, anchor="center")
        self.tree.heading("Date", text="DATE", anchor="center"); self.tree.column("Date", width=130, anchor="center")
        self.tree.heading("Status", text="STATUS", anchor="center"); self.tree.column("Status", width=120, anchor="center")
        self.tree.pack(side="left", fill="both", expand=True)
        sb = ttk.Scrollbar(c, command=self.tree.yview); sb.pack(side="right", fill="y")
        self.tree.config(yscrollcommand=sb.set)
        
        self.load_history()

    def start_batch_marking(self):
        #Batch
        # start marking session
        sub = self.subject_cb.get()
        if not sub:
            return messagebox.showwarning("Subject Required", "Please select a subject from the list to load students list.")
        
        self.history_panel.pack_forget()
        if self.batch_inner:
            self.batch_outer.destroy()
            self.batch_inner = None
        
        self.batch_outer = tk.Frame(self, bg="white", padx=25, pady=20)
        self.batch_outer.pack(fill="both", expand=True)

        for widget in self.batch_outer.winfo_children(): widget.destroy()
        
        title_bar = tk.Frame(self.batch_outer, bg="white")
        title_bar.pack(fill="x", pady=(0, 10))
        tk.Label(title_bar, text=f"STUDENT LIST: {sub.upper()}", font=("Inter", 10, "bold"), bg="white").pack(side="left")
        
        tk.Button(title_bar, text="🟢 Mark All Present", bg=Theme.COLORS["table_header_bg"], fg=Theme.COLORS["success"], 
                  font=("Inter", 8, "bold"), bd=0, padx=10, command=self.mark_all_present).pack(side="right")

        footer = tk.Frame(self.batch_outer, bg="white", pady=15, bd=1, relief="solid")
        footer.pack(side="bottom", fill="x")
        tk.Button(footer, text="🚀 SUBMIT ATTENDANCE BATCH", bg=Theme.COLORS["primary"], fg="white", 
                  font=("Inter", 10, "bold"), bd=0, padx=40, pady=12, command=self.save_batch).pack()

        canvas = tk.Canvas(self.batch_outer, bg="white", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.batch_outer, orient="vertical", command=canvas.yview)
        self.batch_inner = tk.Frame(canvas, bg="white")
        
        self.batch_inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.batch_inner, anchor="nw", width=880)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        
        # Mousewheel scroll helpers
        def _bind_mousewheel(e):
            if canvas.winfo_exists():
                canvas.bind_all("<MouseWheel>", lambda ev: canvas.yview_scroll(int(-1*(ev.delta/120)), "units") if canvas.winfo_exists() else canvas.unbind_all("<MouseWheel>"))
        def _unbind_mousewheel(e):
            try:
                canvas.unbind_all("<MouseWheel>")
            except:
                pass
            
        canvas.bind("<Enter>", _bind_mousewheel)
        canvas.bind("<Leave>", _unbind_mousewheel)

        header_row = tk.Frame(self.batch_inner, bg=Theme.COLORS["table_header_bg"], pady=8)
        header_row.pack(fill="x")
        tk.Label(header_row, text="#", width=5, font=("Inter", 9, "bold"), bg=Theme.COLORS["table_header_bg"]).pack(side="left")
        tk.Label(header_row, text="STUDENT NAME", width=35, font=("Inter", 9, "bold"), bg=Theme.COLORS["table_header_bg"], anchor="w").pack(side="left", padx=10)
        tk.Label(header_row, text="STUDENT ID", width=15, font=("Inter", 9, "bold"), bg=Theme.COLORS["table_header_bg"], anchor="w").pack(side="left")
        tk.Label(header_row, text="ATTENDANCE STATUS", font=("Inter", 9, "bold"), bg=Theme.COLORS["table_header_bg"]).pack(side="right", padx=60)

        # get student list
        students = self.db.fetch_all(f"SELECT student_id, full_name FROM {self.db.STUDENTS} WHERE teacher_id = %s ORDER BY full_name ASC", (self.tid,))
        self.batch_data = {}

        if not students:
            tk.Label(self.batch_inner, text="No students found. Please add students first.", bg="white", pady=30, font=("Inter", 10, "italic")).pack()
            return

        for i, (sid, name) in enumerate(students):
            row = tk.Frame(self.batch_inner, bg="white", pady=8, bd=0)
            row.pack(fill="x")
            if i % 2 == 0: row.config(bg=Theme.COLORS["table_row_odd"])

            row.columnconfigure(1, minsize=40)
            row.columnconfigure(2, minsize=280)
            row.columnconfigure(3, minsize=140)
            row.columnconfigure(4, weight=1)
            row.columnconfigure(5, minsize=350)

            tk.Label(row, text=f"{i+1}.", fg="gray", font=("Inter", 9), bg=row.cget("bg")).grid(row=0, column=1, sticky="w", padx=10)
            tk.Label(row, text=f"{name}", font=("Inter", 10, "bold"), bg=row.cget("bg"), anchor="w").grid(row=0, column=2, sticky="w")
            tk.Label(row, text=f"{sid}", font=("Inter", 9), bg=row.cget("bg"), fg=Theme.COLORS["icon_muted"], anchor="w").grid(row=0, column=3, sticky="w")

            status_var = tk.StringVar(value="PRESENT")
            self.batch_data[sid] = {"var": status_var, "name": name}
            
            btn_frame = tk.Frame(row, bg=row.cget("bg"))
            btn_frame.grid(row=0, column=5, sticky="e", padx=20)

            for status in ["PRESENT", "ABSENT"]:
                color = {"PRESENT": Theme.COLORS["present"], "ABSENT": Theme.COLORS["absent"]}.get(status)
                rb = tk.Radiobutton(btn_frame, text=status, variable=status_var, value=status,
                                    indicatoron=False, selectcolor=color, fg="black", activeforeground="white",
                                    bg="white", font=("Inter", 8, "bold"), width=9, bd=1, relief="flat", cursor="hand2")
                rb.pack(side="left", padx=3)

    def mark_all_present(self):
        # select all present
        for sid in self.batch_data:
            self.batch_data[sid]["var"].set("PRESENT")

    def save_batch(self):
        #Save
        # save records
        sub = self.subject_cb.get().strip()
        dt = self.date_e.get_date().strftime("%Y-%m-%d")
        if not self.batch_data: return

        json_records = []
        count = 0
        for sid, info in self.batch_data.items():
            stat = info["var"].get()
            name = info["name"]
            
            # db save
            self.db.execute_query(
                f"INSERT INTO {self.db.ATTENDANCE} (student_id, date, subject, status, teacher_id) VALUES (%s,%s,%s,%s,%s) "
                "ON DUPLICATE KEY UPDATE status=VALUES(status)",
                (sid, dt, sub, stat, self.tid)
            )
            
            # json backup list
            json_records.append({"date": dt, "subject": sub, "student_id": sid, "name": name, "status": stat})
            count += 1

        # save json
        self.db.save_attendance_batch_json(json_records)

        # db commit and logging
        self.db.log_action(self.user, f"Recorded Attendance for Subject: {sub}")
        messagebox.showinfo("Success", f"Attendance for '{sub}' has been recorded successfully.")
        
        if hasattr(self, 'batch_outer'): self.batch_outer.pack_forget()
        self.history_panel.pack(fill="both", expand=True)
        self.load_history()

    def refresh_subject_list(self):
        # reload subjects
        subs = self.db.fetch_all(f"SELECT subject_name FROM {self.db.SUBJECTS} WHERE teacher_id = %s", (self.tid,))
        self.subject_cb["values"] = [s[0] for s in subs]
        if subs: self.subject_cb.set(subs[0][0])

    def load_history(self):
        #History
        # fill history table
        self.tree.delete(*self.tree.get_children())
        date_sel = self.dt_f.get_date().strftime("%Y-%m-%d")
        sub_sel = self.sb_f.get()
        
        sql = f"SELECT a.id, a.student_id, s.full_name, a.subject, a.date, a.status FROM {self.db.ATTENDANCE} a JOIN {self.db.STUDENTS} s ON a.student_id = s.student_id AND a.teacher_id = s.teacher_id WHERE a.teacher_id = %s"
        params = [self.tid]
        
        if sub_sel != "ALL SUBJECTS":
            sql += " AND a.subject = %s"
            params.append(sub_sel)
        
        sql += " AND a.date = %s ORDER BY s.full_name ASC, a.date DESC, a.subject ASC"
        params.append(date_sel)
            
        rows = self.db.fetch_all(sql, tuple(params))
        if not rows:
            self.tree.insert("", "end", values=("0", "---", "No records found", "---", "---", "---"))
        else:
            for i, r in enumerate(rows, 1):
                tag = 'even' if i % 2 == 0 else 'odd'
                self.tree.insert("", "end", iid=r[0], values=(i,) + r[1:], tags=(tag,))
        self.tree.tag_configure('even', background=Theme.COLORS["table_row_even"])
        self.tree.tag_configure('odd', background=Theme.COLORS["table_row_odd"])

    def edit_record(self):
        #Edit
        # edit single entry
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("Selection Required", "Please select a record to edit.")
        
        record_id = sel[0]
        vals = self.tree.item(record_id)["values"]
        if vals[1] == "---": return

        top = tk.Toplevel(self)
        top.title("Attendance Correction")
        
        # center
        w, h = 350, 420
        sw, sh = top.winfo_screenwidth(), top.winfo_screenheight()
        top.geometry('%dx%d+%d+%d' % (w, h, (sw/2)-(w/2), (sh/2)-(h/2)))
        top.config(bg="white", padx=30, pady=30)
        top.grab_set()
        
        tk.Label(top, text="ATTENDANCE CORRECTION", font=("Inter", 11, "bold"), bg="white", fg=Theme.COLORS["primary"]).pack(pady=(0, 20))
        
        detail_box = tk.Frame(top, bg=Theme.COLORS["background"], padx=15, pady=15, bd=1, relief="solid")
        detail_box.pack(fill="x", pady=(0, 20))
        tk.Label(detail_box, text=f"Student: {vals[2]}", font=("Inter", 9, "bold"), bg=Theme.COLORS["background"]).pack(anchor="w")
        tk.Label(detail_box, text=f"Subject: {vals[3]}", font=("Inter", 8), bg=Theme.COLORS["background"], fg=Theme.COLORS["text_muted"]).pack(anchor="w")
        
        new_stat = tk.StringVar(value=vals[5])
        for s in ["PRESENT", "ABSENT"]:
            tk.Radiobutton(top, text=s, variable=new_stat, value=s, bg="white", font=("Inter", 9)).pack(anchor="w", pady=4)

        def update():
            if self.db.execute_query(f"UPDATE {self.db.ATTENDANCE} SET status = %s WHERE id = %s", (new_stat.get(), record_id)):
                self.db.log_action(self.user, f"Corrected attendance for {vals[2]}: {vals[5]} -> {new_stat.get()}")
                messagebox.showinfo("Success", "Attendance record updated.")
                top.destroy()
                self.load_history()

        tk.Button(top, text="✅ SAVE CHANGES", bg=Theme.COLORS["primary"], fg="white", 
                  font=("Inter", 10, "bold"), bd=0, padx=20, pady=12, command=update).pack(fill="x", side="bottom")

    def export(self):
        #Export
        # generate report
        from report_utils import ReportExporter
        sub_name = self.sb_f.get()
        date_str = self.dt_f.get_date().strftime("%Y-%m-%d")
        default_file = f"Attendance_{sub_name}_{date_str}.xlsx".replace(" ", "_")
        export_dir = os.path.join("reports", "exports")
        if not os.path.exists(export_dir): os.makedirs(export_dir)

        path = filedialog.asksaveasfilename(initialdir=export_dir, initialfile=default_file, defaultextension=".xlsx", filetypes=[("Excel files", "*.xlsx")])
        if not path: return

        try:
            stu_list = [self.tree.item(rid)["values"] for rid in self.tree.get_children() if self.tree.item(rid)["values"][1] != "---"]
            success = ReportExporter.export_attendance(db=self.db, teacher_name=self.user, sub_name=sub_name, date_str=date_str, stu_list=stu_list, path=path)
            if success is True:
                self.db.log_action(self.user, f"Exported Attendance Report for {sub_name}")
                messagebox.showinfo("Export Success", f"Attendance report exported.\n\nFile: {os.path.basename(path)}")
            else:
                messagebox.showerror("Export Error", f"Failed to export: {success}")
        except Exception as e:
            messagebox.showerror("Export Error", f"An error occurred: {e}")

class Analytics(tk.Frame):
    # attendance stats view
    def __init__(self, parent, controller):
        super().__init__(parent, bg=Theme.COLORS["background"])
        self.db = controller.db
        self.tid = controller.auth.current_user["id"]
        
        header = tk.Frame(self, bg="white", padx=30, pady=20)
        header.pack(fill="x", pady=(0, 25))
        tk.Label(header, text="PERFORMANCE ANALYTICS", font=Theme.FONTS["title"], bg="white", fg=Theme.COLORS["primary"]).pack(side="left")
        
        sf = tk.Frame(self, bg=Theme.COLORS["background"])
        sf.pack(fill="x", pady=(0, 15))
        tk.Label(sf, text="🔍 Individual Student History:", bg=Theme.COLORS["background"]).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.refresh_analytics())
        ttk.Entry(sf, textvariable=self.search_var, width=30).pack(side="left", padx=10)

        self.panel = tk.Frame(self, bg=Theme.COLORS["background"])
        self.panel.pack(fill="both", expand=True)
        self.refresh_analytics()

    def refresh_analytics(self):
        #Stats
        # reload stats
        for w in self.panel.winfo_children(): w.destroy()
        q_filter = self.search_var.get().strip()
        current_month = datetime.now().strftime("%Y-%m")

        # Top 5 Absentees
        left_f = tk.Frame(self.panel, bg="white", padx=25, pady=25)
        left_f.pack(side="left", fill="both", expand=True, padx=(0, 12))
        tk.Frame(left_f, bg=Theme.COLORS["error"], height=4).place(x=0, y=0, relwidth=1)
        tk.Label(left_f, text="TOP 5 FREQUENT ABSENTEES", font=("Inter", 9, "bold"), bg="white", fg=Theme.COLORS["error"]).pack(anchor="w", pady=(0, 15))

        sql_abs = f"""
            SELECT s.student_id, s.full_name, COUNT(DISTINCT a.date) as abs_count
            FROM {self.db.STUDENTS} s 
            JOIN {self.db.ATTENDANCE} a ON s.student_id = a.student_id AND s.teacher_id = a.teacher_id
            WHERE UPPER(a.status) = 'ABSENT' AND a.date LIKE %s AND a.teacher_id = %s
        """
        params = [f"{current_month}%", self.tid]
        if q_filter:
            sql_abs += " AND (s.full_name LIKE %s OR s.student_id LIKE %s)"
            params.extend([f"%{q_filter}%", f"%{q_filter}%"])
        sql_abs += " GROUP BY s.student_id, s.full_name ORDER BY abs_count DESC LIMIT 5"
        
        abs_results = self.db.fetch_all(sql_abs, tuple(params))
        if abs_results:
            for sid, name, count in abs_results:
                f = tk.Frame(left_f, bg="white", pady=5)
                f.pack(fill="x")
                tk.Label(f, text=name, font=("Segoe UI", 10, "bold"), bg="white").pack(side="left")
                tk.Label(f, text=f"{count} Absences", fg=Theme.COLORS["error"], font=("Segoe UI", 9), bg="white").pack(side="right")
                tk.Frame(left_f, bg=Theme.COLORS["border"], height=1).pack(fill="x")
        else:
            tk.Label(left_f, text="No Records Found.", bg="white").pack(pady=20)

        # Perfect Attendance
        right_f = tk.Frame(self.panel, bg="white", padx=25, pady=25)
        right_f.pack(side="right", fill="both", expand=True, padx=(12, 0))
        tk.Frame(right_f, bg=Theme.COLORS["success"], height=4).place(x=0, y=0, relwidth=1)
        tk.Label(right_f, text="PERFECT ATTENDANCE", font=("Inter", 9, "bold"), bg="white", fg=Theme.COLORS["success"]).pack(anchor="w", pady=(0, 15))

        perf_stus = self.db.fetch_all(f"""
            SELECT s.student_id, s.full_name 
            FROM {self.db.STUDENTS} s 
            WHERE s.student_id NOT IN (SELECT student_id FROM {self.db.ATTENDANCE} WHERE UPPER(status) = 'ABSENT' AND teacher_id = %s)
            AND s.student_id IN (SELECT student_id FROM {self.db.ATTENDANCE} WHERE teacher_id = %s)
            AND s.teacher_id = %s
        """, (self.tid, self.tid, self.tid))

        found_perf = 0
        for sid, name in perf_stus:
            if q_filter.lower() in name.lower() or q_filter in sid:
                f = tk.Frame(right_f, bg="white", pady=5)
                f.pack(fill="x")
                tk.Label(f, text=name, font=("Segoe UI", 10), bg="white").pack(side="left")
                tk.Label(f, text="100% Present", fg=Theme.COLORS["success"], font=("Segoe UI", 8), bg="white").pack(side="right")
                tk.Frame(right_f, bg=Theme.COLORS["border"], height=1).pack(fill="x")
                found_perf += 1
        
        if found_perf == 0:
            tk.Label(right_f, text="No Records Found.", bg="white").pack(pady=20)
