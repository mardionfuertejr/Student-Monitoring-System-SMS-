import mysql.connector
import os
from datetime import datetime
import json

class DatabaseManager:
    ACCOUNTS   = "user_accounts"
    STUDENTS   = "student_records"
    ATTENDANCE = "attendance_logs"
    SUBJECTS   = "course_subjects"
    HISTORY    = "activity_history"

    def __init__(self, host="localhost", user="root", password="", database="teacher_sms"):
        #Setup
        self.config = {
            "host": host,
            "user": user,
            "password": password,
            "port": 3306
        }
        self.db_name = database
        self.init_db()

    def get_connection(self, include_db=True):
        config = self.config.copy()
        if include_db:
            config["database"] = self.db_name
        return mysql.connector.connect(**config)

    def init_db(self):
        #Init
        try:
            conn = self.get_connection(include_db=False)
            cursor = conn.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.db_name}")
            conn.close()

            conn = self.get_connection()
            cursor = conn.cursor()
            
            mapping = {
                "users": self.ACCOUNTS,
                "students": self.STUDENTS,
                "attendance": self.ATTENDANCE,
                "subjects": self.SUBJECTS,
                "recent_activity_logs": self.HISTORY,
                "audit_logs": self.HISTORY
            }
            
            for old, new in mapping.items():
                try:
                    cursor.execute(f"SHOW TABLES LIKE '{old}'")
                    if cursor.fetchone():
                        cursor.execute(f"SHOW TABLES LIKE '{new}'")
                        if not cursor.fetchone():
                            cursor.execute(f"RENAME TABLE {old} TO {new}")
                except: pass

            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {self.ACCOUNTS} (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password VARCHAR(255) NOT NULL,
                    recovery_pin VARCHAR(255) NOT NULL,
                    role VARCHAR(20) DEFAULT 'Teacher'
                )
            """)

            # column migration logic
            cols_to_rename = {
                "password_hash": "password",
                "recovery_pin_hash": "recovery_pin"
            }
            for old_col, new_col in cols_to_rename.items():
                try:
                    cursor.execute(f"ALTER TABLE {self.ACCOUNTS} CHANGE {old_col} {new_col} VARCHAR(255) NOT NULL")
                except: pass


            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {self.STUDENTS} (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    student_id VARCHAR(50) NOT NULL,
                    full_name VARCHAR(100) NOT NULL,
                    address TEXT,
                    contact VARCHAR(255),
                    guardian_name VARCHAR(100),
                    teacher_id INT,
                    UNIQUE(student_id, teacher_id),
                    FOREIGN KEY (teacher_id) REFERENCES {self.ACCOUNTS}(id) ON DELETE CASCADE
                )
            """)

            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {self.ATTENDANCE} (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    student_id VARCHAR(50) NOT NULL,
                    date DATE NOT NULL,
                    subject VARCHAR(50) NOT NULL,
                    status VARCHAR(20) NOT NULL,
                    teacher_id INT,
                    UNIQUE(student_id, date, subject, teacher_id),
                    FOREIGN KEY (teacher_id) REFERENCES {self.ACCOUNTS}(id) ON DELETE CASCADE
                )
            """)

            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {self.SUBJECTS} (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    subject_name VARCHAR(100) NOT NULL,
                    teacher_id INT,
                    UNIQUE(subject_name, teacher_id),
                    FOREIGN KEY (teacher_id) REFERENCES {self.ACCOUNTS}(id) ON DELETE CASCADE
                )
            """)

            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {self.HISTORY} (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) NOT NULL,
                    action TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX(username)
                )
            """)
            # Clean up old log formats in existing database records
            cursor.execute(f"UPDATE {self.HISTORY} SET action = 'System Archive & Reset' WHERE action = 'System Archive & Reset: Personal'")
            cursor.execute(f"UPDATE {self.HISTORY} SET action = SUBSTRING_INDEX(action, ' | Date:', 1) WHERE action LIKE 'Recorded Attendance for Subject:% | Date:%'")
            cursor.execute(f"UPDATE {self.HISTORY} SET action = 'Exported Student List' WHERE action LIKE 'Exported Student list to:%'")
            cursor.execute(f"UPDATE {self.HISTORY} SET action = SUBSTRING_INDEX(action, ' (', 1) WHERE action LIKE 'Exported Attendance Report for%' AND action LIKE '% to:%'")
            conn.commit()

            conn.close()
        except Exception as e:
            raise Exception(f"Database Error: {e}")

    def execute_query(self, query, params=None, user=None, action=None):
        #Write
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params or ())
            conn.commit()
            if user and action:
                self.log_action(user, action)
            return True
        except Exception as e:
            print(f"Database Query Error: {e}")
            return False
        finally:
            if conn:
                try:
                    conn.close()
                except:
                    pass

    def fetch_all(self, query, params=None):
        #Read
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params or ())
            res = cursor.fetchall()
            return res
        except Exception as e:
            print(f"Database Fetch All Error: {e}")
            return []
        finally:
            if conn:
                try:
                    conn.close()
                except:
                    pass

    def fetch_one(self, query, params=None):
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params or ())
            res = cursor.fetchone()
            return res
        except Exception as e:
            print(f"Database Fetch One Error: {e}")
            return None
        finally:
            if conn:
                try:
                    conn.close()
                except:
                    pass

    def log_action(self, username, action):
        #Audit
        self.execute_query(f"INSERT INTO {self.HISTORY} (username, action) VALUES (%s, %s)", (username, action))

    def load_attendance_json(self):
        file_path = os.path.join("backup", "attendance_data.json")
        if not os.path.exists(file_path): return []
        try:
            with open(file_path, "r") as f: return json.load(f)
        except: return []

    def save_attendance_json(self, data):
        if not os.path.exists("backup"): os.makedirs("backup")
        file_path = os.path.join("backup", "attendance_data.json")
        current_data = self.load_attendance_json()
        current_data.append(data)
        with open(file_path, "w") as f:
            json.dump(current_data, f, indent=4)

    def save_attendance_batch_json(self, records_list):
        if not records_list: return
        if not os.path.exists("backup"): os.makedirs("backup")
        file_path = os.path.join("backup", "attendance_data.json")
        
        current_data = self.load_attendance_json()
        current_data.extend(records_list)
        
        with open(file_path, "w") as f:
            json.dump(current_data, f, indent=4)

    def archive_now(self, teacher_id=None):
        #Archive
        # semester end archiving logic
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            prefix = f"teacher_{teacher_id}_" if teacher_id else "full_system_"
            archive_name = f"{prefix}semester_backup_{timestamp}.json"
            archive_dir = os.path.join("reports", "archives")
            if not os.path.exists(archive_dir): os.makedirs(archive_dir)
            archive_path = os.path.join(archive_dir, archive_name)
            
            if teacher_id:
                att = self.fetch_all(f"SELECT * FROM {self.ATTENDANCE} WHERE teacher_id = %s", (teacher_id,))
                logs = self.fetch_all(f"SELECT * FROM {self.HISTORY} WHERE username IN (SELECT username FROM {self.ACCOUNTS} WHERE id = %s)", (teacher_id,))
                students = self.fetch_all(f"SELECT * FROM {self.STUDENTS} WHERE teacher_id = %s", (teacher_id,))
                subjects = self.fetch_all(f"SELECT * FROM {self.SUBJECTS} WHERE teacher_id = %s", (teacher_id,))
            else:
                att = self.fetch_all(f"SELECT * FROM {self.ATTENDANCE}")
                logs = self.fetch_all(f"SELECT * FROM {self.HISTORY}")
                students = self.fetch_all(f"SELECT * FROM {self.STUDENTS}")
                subjects = self.fetch_all(f"SELECT * FROM {self.SUBJECTS}")

            data = {"attendance": att, "activity_logs": logs, "students": students, "subjects": subjects}
            with open(archive_path, "w") as f:
                json.dump(data, f, indent=4, default=str)
            
            if teacher_id:
                self.execute_query(f"DELETE FROM {self.ATTENDANCE} WHERE teacher_id = %s", (teacher_id,))
                self.execute_query(f"DELETE FROM {self.STUDENTS} WHERE teacher_id = %s", (teacher_id,))
                self.execute_query(f"DELETE FROM {self.SUBJECTS} WHERE teacher_id = %s", (teacher_id,))
            else:
                self.execute_query(f"TRUNCATE TABLE {self.ATTENDANCE}")
                self.execute_query(f"TRUNCATE TABLE {self.STUDENTS}")
                self.execute_query(f"TRUNCATE TABLE {self.SUBJECTS}")
                
            return True, archive_path
        except:
            return False, "Archive failed"
