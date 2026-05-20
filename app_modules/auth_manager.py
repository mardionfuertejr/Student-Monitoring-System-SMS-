import os
import hashlib

class AuthManager:
    def _hash(self, text):
        return hashlib.sha256(text.encode()).hexdigest()

    def __init__(self, db):
        self.db = db
        self.current_user = None
        self._seed_teacher()

    def _seed_teacher(self):
        # add default accounts if empty
        if not self.db.fetch_one(f"SELECT id FROM {self.db.ACCOUNTS} WHERE username = 'teacher'"):
            self.db.execute_query(
                f"INSERT INTO {self.db.ACCOUNTS} (username, password, recovery_pin, role) VALUES (%s, %s, %s, %s)",
                ("teacher", self._hash("admin123"), self._hash("SMS-2026"), "Teacher")
            )
            
        if not self.db.fetch_one(f"SELECT id FROM {self.db.ACCOUNTS} WHERE username = 'admin'"):
            self.db.execute_query(
                f"INSERT INTO {self.db.ACCOUNTS} (username, password, recovery_pin, role) VALUES (%s, %s, %s, %s)",
                ("admin", self._hash("admin"), self._hash("ADMIN-PIN"), "System Admin")
            )

    def login(self, username, password):
        hashed_pw = self._hash(password)
        user = self.db.fetch_one(
            f"SELECT id, username, role FROM {self.db.ACCOUNTS} WHERE BINARY username = %s AND BINARY password = %s",
            (username, hashed_pw)
        )
        
        if user and user[1] == username.strip():
            self.current_user = {"id": user[0], "username": user[1], "role": user[2]}
            role = user[2]
            if role == "System Admin":
                self.db.log_action(username, "Logged in to the System Administration Portal")
            else:
                self.db.log_action(username, "Logged in to the Teacher Portal")
            return True
        return False

    def register(self, username, password, recovery_pin):
        username = username.strip()
        if not username or not password or not recovery_pin:
            return False, "Username, password and recovery PIN are required"
        
        # reserved names
        RESERVED_USERNAMES = {"superadmin", "admin", "system admin", "root"}
        if username.lower() in RESERVED_USERNAMES:
            return False, "That username is reserved and cannot be registered."

        existing = self.db.fetch_one(f"SELECT id FROM {self.db.ACCOUNTS} WHERE LOWER(username) = LOWER(%s)", (username,))
        if existing:
            return False, f"Username '{username}' already exists."
            
        res = self.db.execute_query(
            f"INSERT INTO {self.db.ACCOUNTS} (username, password, recovery_pin, role) VALUES (%s, %s, %s, %s)",
            (username, self._hash(password), self._hash(recovery_pin), "Teacher")
        )
        if res:
            self.db.log_action(username, "Self-registered as a Teacher")
            return True, "Success"
        return False, "Registration failed."

    def logout(self):
        if self.current_user:
            self.db.log_action(self.current_user["username"], "Logged out")
        self.current_user = None

    def reset_password(self, username, pin, new_password):
        # recovery logic
        hashed_pin = self._hash(pin)
        user_data = self.db.fetch_one(f"SELECT id, recovery_pin, role FROM {self.db.ACCOUNTS} WHERE BINARY username = %s", (username,))
        
        if not user_data:
            return False, "Username not found."

        if user_data[2] == "System Admin":
            return False, "Privileged system accounts cannot be reset via the portal."
            
        if user_data[1] != hashed_pin:
            return False, "Invalid Recovery PIN for this account."
            
        res = self.db.execute_query(
            f"UPDATE {self.db.ACCOUNTS} SET password = %s WHERE username = %s",
            (self._hash(new_password), username)
        )
        if res:
            self.db.log_action(username, "Password reset successfully (via Recovery)")
            return True, "Your password has been reset successfully."
        return False, "Failed to update password."

