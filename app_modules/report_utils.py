import os
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from tkinter import messagebox

class ReportExporter:
    BORDER_THIN = Border(
        left=Side(style='thin'), right=Side(style='thin'),
        top=Side(style='thin'), bottom=Side(style='thin')
    )
    TITLE_FILL  = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    INFO_FILL   = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    HEADER_FILL = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid") 
    ZEBRA_FILL  = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid") 
    WHITE_FILL  = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    PERFECT_FILL= PatternFill(start_color="DCFCE7", end_color="DCFCE7", fill_type="solid")
    PRESENT_FILL= PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid") 
    ABSENT_FILL = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid") 

    @staticmethod
    def _apply_header_style(cell):
        cell.font      = Font(name='Arial', size=10, bold=True, color="000000")
        cell.fill      = ReportExporter.HEADER_FILL
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border    = ReportExporter.BORDER_THIN

    @staticmethod
    def _apply_title_row(ws, total_cols, title_text, info_text):
        display_cols = total_cols
        last_col = ws.cell(row=1, column=display_cols).column_letter
        
        ws.row_dimensions[1].height = 25
        merge_range = f'A1:{last_col}1'
        ws.merge_cells(merge_range)
        title_cell = ws['A1']
        title_cell.value     = title_text.upper()
        title_cell.font      = Font(name='Arial', size=14, bold=True, color="000000")
        title_cell.alignment = Alignment(horizontal='center', vertical='center')
        ReportExporter._style_range(ws, merge_range, border=ReportExporter.BORDER_THIN, fill=ReportExporter.TITLE_FILL)

        ws.row_dimensions[2].height = 18
        info_range = f'A2:{last_col}2'
        ws.merge_cells(info_range)
        info_cell = ws['A2']
        info_cell.value      = info_text
        info_cell.font       = Font(name='Arial', size=10, bold=True, color="000000")
        info_cell.alignment  = Alignment(horizontal='center', vertical='center')
        ReportExporter._style_range(ws, info_range, border=ReportExporter.BORDER_THIN, fill=ReportExporter.INFO_FILL)

    @staticmethod
    def _style_range(ws, range_str, border=None, fill=None):
        # helper to fix merged cell borders
        from openpyxl.utils import get_column_interval
        start_cell, end_cell = range_str.split(':')
        start_col = start_cell[0]
        start_row = int(start_cell[1:])
        end_col = end_cell[0]
        end_row = int(end_cell[1:])

        cols = get_column_interval(start_col, end_col)
        for r in range(start_row, end_row + 1):
            for c in cols:
                cell = ws[f"{c}{r}"]
                if border: cell.border = border
                if fill: cell.fill = fill

    @staticmethod
    def _apply_footer(ws, start_row, total_cols, title="CERTIFIED CORRECT BY:"):
        display_cols = total_cols
        
        ws.merge_cells(start_row=start_row, start_column=1, end_row=start_row, end_column=display_cols)
        label = ws.cell(row=start_row, column=1, value=title)
        label.font      = Font(name='Arial', size=10, bold=True)
        label.alignment = Alignment(horizontal='center')
        
        ws.merge_cells(start_row=start_row+2, start_column=1, end_row=start_row+2, end_column=display_cols)
        line = ws.cell(row=start_row+2, column=1, value="________________________________________________")
        line.alignment = Alignment(horizontal='center')

        ws.merge_cells(start_row=start_row+3, start_column=1, end_row=start_row+3, end_column=display_cols)
        sub = ws.cell(row=start_row+3, column=1, value="Teacher / Administrator Signature")
        sub.font      = Font(name='Arial', size=9)
        sub.alignment = Alignment(horizontal='center')

    @staticmethod
    def export_masterlist(db, teacher_id, teacher_name, path):
        #Export
        try:
            stu_data = db.fetch_all(
                f"SELECT student_id, full_name, address, contact, guardian_name "
                f"FROM {db.STUDENTS} WHERE teacher_id = %s ORDER BY full_name ASC",
                (teacher_id,)
            )
            stu_count = len(stu_data)
            wb = Workbook()
            ws = wb.active
            ws.title = "Masterlist"

            total_cols = 6
            curr_year = datetime.now().year
            info_str = f"School Year: {curr_year}-{curr_year+1} | Date: {datetime.now().strftime('%Y-%m-%d')}"
            
            ReportExporter._apply_title_row(ws, total_cols, "OFFICIAL STUDENT LIST REPORT", info_str)
            
            headers = ["Seq", "Student ID", "Full Name", "Address", "Contact", "Parent / Guardian"]
            ws.append([]) 
            ws.append(headers) 
            ws.row_dimensions[4].height = 22
            for cell in ws[4]:
                ReportExporter._apply_header_style(cell)

            fill_rows = max(40, stu_count)
            for i in range(1, fill_rows + 1):
                row_num = 4 + i
                ws.row_dimensions[row_num].height = 18
                fill = ReportExporter.ZEBRA_FILL if i % 2 == 0 else ReportExporter.WHITE_FILL
                
                if i <= stu_count:
                    sid, name, addr, contact, guardian = stu_data[i-1]
                    vals = [i, str(sid), name, addr or "", contact or "", guardian or ""]
                else:
                    vals = [i, "", "", "", "", ""]
                
                ws.append(vals)
                for col_idx in range(1, total_cols + 1):
                    cell = ws.cell(row=row_num, column=col_idx)
                    cell.border = ReportExporter.BORDER_THIN
                    cell.fill   = fill
                    if cell.column_letter == 'B': cell.number_format = '@'
                    if col_idx == 3:
                        cell.alignment = Alignment(horizontal='left', vertical='center', indent=1)
                        cell.font = Font(name='Arial', size=9, bold=(i <= stu_count))
                    elif col_idx in (4, 6):
                        cell.alignment = Alignment(horizontal='left', vertical='center', indent=1, wrap_text=True)
                    else:
                        cell.alignment = Alignment(horizontal='center', vertical='center')

            stop_row = 4 + fill_rows + 2
            ws.merge_cells(start_row=stop_row, start_column=1, end_row=stop_row, end_column=total_cols)
            sum_c = ws.cell(row=stop_row, column=1, value=f"Total Enrolled Students: {stu_count}")
            sum_c.font = Font(name='Arial', bold=True)
            
            ReportExporter._apply_footer(ws, stop_row+3, total_cols)
            
            ws.column_dimensions['A'].width = 6
            ws.column_dimensions['B'].width = 18
            ws.column_dimensions['C'].width = 30
            ws.column_dimensions['D'].width = 30
            ws.column_dimensions['E'].width = 18
            ws.column_dimensions['F'].width = 25

            ReportExporter._setup_print_settings(ws, landscape=False)

            wb.save(path)
            return True
        except Exception as e:
            return str(e)

    @staticmethod
    def _setup_print_settings(ws, landscape=False):
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE if landscape else ws.ORIENTATION_PORTRAIT
        ws.page_setup.paperSize   = ws.PAPERSIZE_A4
        ws.page_setup.fitToWidth  = 1
        ws.page_setup.fitToHeight = 0 
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        
        from openpyxl.worksheet.page import PageMargins
        ws.page_margins = PageMargins(left=0.5, right=0.5, top=0.5, bottom=0.5, header=0.3, footer=0.3)

    @staticmethod
    def export_attendance(db, teacher_name, sub_name, date_str, stu_list, path):
        #Export
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "Attendance"
            
            is_all = (sub_name == "ALL SUBJECTS")
            total_cols = 5 if is_all else 4
            headers = ["#", "Student ID", "Full Name", "Subject", "Status"] if is_all else ["#", "Student ID", "Full Name", "Status"]
            
            curr_year = datetime.now().year
            info_str = f"School Year: {curr_year}-{curr_year+1} | Date: {date_str}"
            ReportExporter._apply_title_row(ws, total_cols, f"OFFICIAL DAILY ATTENDANCE REPORT: {sub_name}", info_str)
            
            ws.append([]) 
            ws.append(headers) 
            ws.row_dimensions[4].height = 22
            for cell in ws[4]:
                if cell.column <= total_cols: ReportExporter._apply_header_style(cell)

            t_present = t_absent = 0
            rows_count = len(stu_list)
            fill_rows = max(40, rows_count)
            
            for i in range(1, fill_rows + 1):
                row_num = 4 + i
                ws.row_dimensions[row_num].height = 18
                
                if i <= rows_count:
                    vals = stu_list[i-1]
                    status = str(vals[5]).upper()
                    if status == "PRESENT": t_present += 1
                    elif status == "ABSENT": t_absent += 1
                    
                    row_data = [i, str(vals[1]), vals[2], vals[3], status] if is_all else [i, str(vals[1]), vals[2], status]
                    fill = ReportExporter.PRESENT_FILL if status == "PRESENT" else ReportExporter.ABSENT_FILL
                else:
                    row_data = [i, "", "", "", ""] if is_all else [i, "", "", ""]
                    fill = ReportExporter.ZEBRA_FILL if i % 2 == 0 else ReportExporter.WHITE_FILL
                
                ws.append(row_data)
                for col_idx in range(1, total_cols + 1):
                    cell = ws.cell(row=row_num, column=col_idx)
                    cell.border = ReportExporter.BORDER_THIN
                    cell.fill   = fill
                    if cell.column_letter == 'B': cell.number_format = '@'
                    if col_idx == 3:
                        cell.alignment = Alignment(horizontal='left', vertical='center', indent=1)
                        cell.font = Font(name='Arial', size=9, bold=(i <= rows_count))
                    elif col_idx == total_cols and i <= rows_count:
                        status_color = "166534" if status == "PRESENT" else "991B1B"
                        cell.font = Font(name='Arial', size=9, bold=True, color=status_color)
                        cell.alignment = Alignment(horizontal='center', vertical='center')
                    else:
                        cell.alignment = Alignment(horizontal='center', vertical='center')

            sum_row = 4 + fill_rows + 2
            ws.merge_cells(start_row=sum_row, start_column=1, end_row=sum_row, end_column=total_cols)
            sum_text = f"SUMMARY:   Total={rows_count}   |   Present={t_present}   |   Absent={t_absent}"
            if rows_count > 0: sum_text += f"   |   Rate={(t_present/rows_count*100):.1f}%"
            c = ws.cell(row=sum_row, column=1, value=sum_text)
            c.font = Font(name='Arial', size=10, bold=True)
            c.alignment = Alignment(horizontal='center')
            
            ReportExporter._apply_footer(ws, sum_row+3, total_cols)
            
            ws.column_dimensions['A'].width = 8
            ws.column_dimensions['B'].width = 22
            if is_all:
                ws.column_dimensions['C'].width = 35
                ws.column_dimensions['D'].width = 22
                ws.column_dimensions['E'].width = 18
            else:
                ws.column_dimensions['C'].width = 45
                ws.column_dimensions['D'].width = 22

            ReportExporter._setup_print_settings(ws, landscape=False)

            wb.save(path)
            return True
        except Exception as e:
            return str(e)


class SemesterReportGenerator:
    def __init__(self, db):
        self.db = db

    def generate(self, teacher_id=None, teacher_name="SYSTEM"):
        #Archive
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            export_dir = os.path.join("reports", "exports")
            if not os.path.exists(export_dir): os.makedirs(export_dir)

            suffix = f"_{teacher_name}" if teacher_id else "_GLOBAL"
            filename = f"Semester_End_Report{suffix}_{timestamp}.xlsx".replace(" ", "_")
            path = os.path.join(export_dir, filename)

            wb = Workbook()
            ws = wb.active
            ws.title = "Semester Summary"

            if teacher_id:
                students = self.db.fetch_all(f"SELECT student_id, full_name, teacher_id FROM {self.db.STUDENTS} WHERE teacher_id = %s ORDER BY full_name ASC", (teacher_id,))
                subjects = self.db.fetch_all(f"SELECT subject_name FROM {self.db.SUBJECTS} WHERE teacher_id = %s ORDER BY subject_name ASC", (teacher_id,))
            else:
                students = self.db.fetch_all(f"SELECT student_id, full_name, teacher_id FROM {self.db.STUDENTS} ORDER BY full_name ASC")
                subjects = self.db.fetch_all(f"SELECT DISTINCT subject_name FROM {self.db.SUBJECTS} ORDER BY subject_name ASC")

            actual_data_cols = 3 + len(subjects) + 1
            total_cols = max(4, actual_data_cols)
            display_cols = total_cols 
            
            curr_year = datetime.now().year
            title = "OFFICIAL COMPREHENSIVE SEMESTER REPORT" if teacher_id else "OFFICIAL GLOBAL SYSTEM SEMESTER REPORT"
            info = f"School Year: {curr_year}-{curr_year+1} | Date: {datetime.now().strftime('%Y-%m-%d')}"
            
            ReportExporter._apply_title_row(ws, total_cols, title, info)

            if not students:
                ws.merge_cells(start_row=4, start_column=1, end_row=4, end_column=total_cols)
                c = ws.cell(row=4, column=1, value="⚠ No records found in the system for this report.")
                c.alignment = Alignment(horizontal='center', vertical='center')
                c.font = Font(name='Arial', size=11, italic=True)
                
                ws.column_dimensions['A'].width = 5
                ws.column_dimensions['B'].width = 16
                ws.column_dimensions['C'].width = 28
                for col in ['D', 'E', 'F', 'G', 'H']:
                    ws.column_dimensions[col].width = 14
                
                wb.save(path)
                return True, path

            headers = ["#", "Student ID", "Full Name"]
            for sub in subjects: headers.append(sub[0])
            headers.append("Overall Rate")
            
            ws.append([]) 
            ws.append(headers) 
            ws.row_dimensions[4].height = 22
            for cell in ws[4]:
                if cell.column <= total_cols: ReportExporter._apply_header_style(cell)

            stu_count = len(students)
            fill_rows = max(40, stu_count)
            for r_idx in range(1, fill_rows + 1):
                row_num = 4 + r_idx
                ws.row_dimensions[row_num].height = 18
                fill = ReportExporter.ZEBRA_FILL if r_idx % 2 == 0 else ReportExporter.WHITE_FILL

                if r_idx <= stu_count:
                    sid, name, t_id = students[r_idx-1]
                    row_data = [r_idx, str(sid), name]
                    tp = tl = 0
                    for sub in subjects:
                        sql = f"SELECT status FROM {self.db.ATTENDANCE} WHERE student_id=%s AND subject=%s AND teacher_id=%s"
                        p = (sid, sub[0], t_id)
                        att_logs = self.db.fetch_all(sql, p)
                        pr = sum(1 for a in att_logs if a[0].upper() == 'PRESENT')
                        ab = sum(1 for a in att_logs if a[0].upper() == 'ABSENT')
                        row_data.append(f"{pr}P / {ab}A")
                        tp += pr; tl += (pr+ab)
                    
                    perc = (tp/tl*100) if tl > 0 else 0.0
                    row_data.append(f"{perc:.1f}%")
                    perf = (tl > 0 and perc == 100.0)
                else:
                    row_data = [r_idx, "", ""] + [""] * len(subjects) + [""]
                    perf = False

                ws.append(row_data)
                for col_idx in range(1, total_cols + 1):
                    cell = ws.cell(row=row_num, column=col_idx)
                    cell.border = ReportExporter.BORDER_THIN
                    cell.fill = ReportExporter.PERFECT_FILL if (col_idx == 3 and perf) else fill
                    if cell.column_letter == 'B': cell.number_format = '@'
                    if col_idx == 3:
                        cell.alignment = Alignment(horizontal='left', vertical='center', indent=1)
                        cell.font = Font(name='Arial', size=9, bold=perf or (r_idx <= stu_count))
                    elif col_idx == total_cols and r_idx <= stu_count:
                        color = "166534" if perc >= 90 else ("991B1B" if perc < 75 else "0F172A")
                        cell.font = Font(name='Arial', size=9, bold=True, color=color)
                        cell.alignment = Alignment(horizontal='center', vertical='center')
                    else:
                        cell.alignment = Alignment(horizontal='center', vertical='center')

            sum_row = 4 + fill_rows + 2
            ReportExporter._apply_footer(ws, sum_row+2, total_cols)
            
            ws.column_dimensions['A'].width = 6
            ws.column_dimensions['B'].width = 18
            ws.column_dimensions['C'].width = 28
            for col_idx in range(4, total_cols + 1):
                col_letter = ws.cell(row=4, column=col_idx).column_letter
                ws.column_dimensions[col_letter].width = 16

            ReportExporter._setup_print_settings(ws, landscape=True)

            wb.save(path)
            
            # --- NEW: ADD SUMMARY ANALYTICS SHEET ---
            summary_ws = wb.create_sheet("Analytics Summary")
            summary_ws.append(["STUDENT ATTENDANCE ANALYTICS SUMMARY"])
            summary_ws['A1'].font = Font(bold=True, size=14)
            summary_ws.append([f"Report for: {teacher_name} | Date: {datetime.now().strftime('%Y-%m-%d')}"])
            summary_ws.append([])
            
            # High Risk Students (Below 75%)
            summary_ws.append(["HIGH-RISK STUDENTS (Attendance < 75%)"])
            summary_ws['A4'].font = Font(bold=True, color="991B1B")
            
            headers = ["Student ID", "Full Name", "Attendance Rate", "Status"]
            summary_ws.append(headers)
            for cell in summary_ws[5]:
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill(start_color="991B1B", end_color="991B1B", fill_type="solid")
            
            risk_count = 0
            for sid, name, t_id in students:
                sql = f"SELECT status FROM {self.db.ATTENDANCE} WHERE student_id=%s AND teacher_id=%s"
                p = (sid, t_id)
                att_logs = self.db.fetch_all(sql, p)
                tp = sum(1 for a in att_logs if a[0].upper() == 'PRESENT')
                tl = len(att_logs)
                perc = (tp/tl*100) if tl > 0 else 100.0
                
                if tl > 0 and perc < 75:
                    summary_ws.append([str(sid), name, f"{perc:.1f}%", "CRITICAL"])
                    risk_count += 1
            
            if risk_count == 0:
                summary_ws.append(["No high-risk students detected. Great job!"])
                
            summary_ws.column_dimensions['B'].width = 30
            summary_ws.column_dimensions['C'].width = 20
            # ----------------------------------------
            
            wb.save(path)
            return True, path
        except Exception as e:
            return False, f"Generation failed: {e}"

class DataIntegrationManager:
    """Handles bi-directional integration between the System and External Excel Files"""
    
    @staticmethod
    def get_import_template(path):
        #Export
        """Generates a standardized template for batch student imports with professional formatting"""
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "Student Import Template"
            
            total_cols = 5
            curr_year = datetime.now().year
            info_str = f"School Year: {curr_year}-{curr_year+1} | Data Formatting: Standard"
            
            # Use established professional styling
            ReportExporter._apply_title_row(ws, total_cols, "STUDENT BATCH IMPORT TEMPLATE", info_str)
            
            # Instructions section (merged)
            ws.merge_cells('A3:E3')
            instr = ws['A3']
            instr.value = "INSTRUCTIONS: Fill out the table below starting from Row 6. Do not modify headers or Student ID format."
            instr.font = Font(name='Arial', size=9, italic=True, color="4338CA")
            instr.alignment = Alignment(horizontal='center')
            
            headers = ["Student ID", "Full Name", "Address", "Contact Number", "Parent/Guardian"]
            ws.append([]) # Row 4 empty
            ws.append(headers) # Row 5 headers
            
            ws.row_dimensions[5].height = 22
            for cell in ws[5]:
                ReportExporter._apply_header_style(cell)

            # Sample data row
            sample = ["2024-0001", "Fuerte, Mardion", "Brgy. Busay Barugo, Leyte", "09123456789", "Joselyn Fuerte"]
            ws.append(sample)

            # Style the data rows
            for i in range(6, 46): # 40 rows of template
                if i > 6: ws.append(["", "", "", "", ""])
                ws.row_dimensions[i].height = 18
                fill = ReportExporter.ZEBRA_FILL if i % 2 == 0 else ReportExporter.WHITE_FILL
                for col in range(1, total_cols + 1):
                    cell = ws.cell(row=i, column=col)
                    cell.border = ReportExporter.BORDER_THIN
                    cell.fill = fill
                    cell.alignment = Alignment(horizontal='center', vertical='center')
                    if col in (2, 3, 5): cell.alignment = Alignment(horizontal='left', vertical='center', indent=1)

            # Set column widths to match Masterlist
            ws.column_dimensions['A'].width = 15
            ws.column_dimensions['B'].width = 30
            ws.column_dimensions['C'].width = 30
            ws.column_dimensions['D'].width = 20
            ws.column_dimensions['E'].width = 25

            ReportExporter._setup_print_settings(ws)
            wb.save(path)
            return True
        except Exception as e:
            return str(e)

    @staticmethod
    def import_students_from_excel(db, teacher_id, file_path):
        #Import
        """Integrates external Excel data into the MySQL Database"""
        from openpyxl import load_workbook
        try:
            wb = load_workbook(file_path, data_only=True)
            ws = wb.active
            
            # Detect start row (Row 6 if following professional template)
            start_row = 6
            imported_count = 0
            skipped_count = 0
            errors = []

            for row in ws.iter_rows(min_row=start_row, values_only=True):
                if not row[0] or not row[1]: continue # skip empty rows
                
                sid, name, addr, contact, guardian = row[0:5]
                
                # Format float numbers representing integers (avoid .0 suffixes)
                if isinstance(sid, float) and sid.is_integer():
                    sid = int(sid)
                if isinstance(contact, float) and contact.is_integer():
                    contact = int(contact)
                
                sid = str(sid).strip()
                name = str(name).strip()
                addr = str(addr).strip() if addr is not None else ""
                contact = str(contact).strip() if contact is not None else ""
                guardian = str(guardian).strip() if guardian is not None else ""
                
                # Check for existing student to maintain data integrity
                existing = db.fetch_one(f"SELECT id FROM {db.STUDENTS} WHERE student_id = %s AND teacher_id = %s", (sid, teacher_id))
                
                if existing:
                    skipped_count += 1
                    continue
                
                # Insert into DB
                success = db.execute_query(
                    f"INSERT INTO {db.STUDENTS} (student_id, full_name, address, contact, guardian_name, teacher_id) "
                    f"VALUES (%s, %s, %s, %s, %s, %s)",
                    (sid, name.title(), addr, contact, guardian, teacher_id)
                )
                
                if success:
                    imported_count += 1
                else:
                    errors.append(f"Failed to import {name} ({sid})")

            return {
                "success": True,
                "imported": imported_count,
                "skipped": skipped_count,
                "errors": errors
            }
        except Exception as e:
            return {"success": False, "message": str(e)}

    @staticmethod
    def generate_integration_audit_log(db, teacher_id, path):
        #Audit
        """Generates a technical log of all system activities with professional formatting"""
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "System Integration Audit"
            
            # Use constant for database safety
            user_res = db.fetch_one(f"SELECT username FROM {db.ACCOUNTS} WHERE id = %s", (teacher_id,))
            if not user_res: return "Error: Current session user not found in database."
            username = user_res[0]
            
            logs = db.fetch_all(f"SELECT action, timestamp FROM {db.HISTORY} WHERE username = %s ORDER BY timestamp DESC", (username,))
            
            total_cols = 4
            info_str = f"Admin User: {username.upper()} | Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            
            # Apply Master styling
            ReportExporter._apply_title_row(ws, total_cols, "OFFICIAL USER ACTIVITY LOGS", info_str)
            
            headers = ["#", "ACTIVITY DESCRIPTION / PORTAL EVENT", "TIMESTAMP", "STATUS"]
            ws.append([]) # Row 3
            ws.append(headers) # Row 4
            
            ws.row_dimensions[4].height = 22
            for cell in ws[4]:
                ReportExporter._apply_header_style(cell)
            
            for i, (action, ts) in enumerate(logs, 1):
                row_num = 4 + i
                ws.row_dimensions[row_num].height = 18
                fill = ReportExporter.ZEBRA_FILL if i % 2 == 0 else ReportExporter.WHITE_FILL
                
                ts_str = ts.strftime("%Y-%m-%d %H:%M:%S") if isinstance(ts, datetime) else str(ts)
                ws.append([i, action, ts_str, "SUCCESS"])
                
                for col in range(1, total_cols + 1):
                    cell = ws.cell(row=row_num, column=col)
                    cell.border = ReportExporter.BORDER_THIN
                    cell.fill = fill
                    cell.alignment = Alignment(horizontal='center', vertical='center')
                    if col == 2: cell.alignment = Alignment(horizontal='left', vertical='center', indent=1)
                    if col == 4: cell.font = Font(name='Arial', size=9, bold=True, color="166534")

            ws.column_dimensions['A'].width = 6
            ws.column_dimensions['B'].width = 48
            ws.column_dimensions['C'].width = 20
            ws.column_dimensions['D'].width = 12
            
            ReportExporter._apply_footer(ws, 4 + len(logs) + 3, total_cols, title="TECHNICAL AUDIT VERIFIED BY:")
            
            ReportExporter._setup_print_settings(ws, landscape=False)
            wb.save(path)
            return True
        except PermissionError:
            return "Error: File is currently open. Please close Excel and try again."
        except Exception as e:
            return f"Error: {str(e)}"
