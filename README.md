# Student Monitoring System (SMS) - Setup & Installation Guide

Welcome to the Student Monitoring System (SMS). This application is a fully integrated student profile and daily attendance tracker designed with a Python desktop GUI and powered by a local MySQL database.

---

## 1. System Requirements
Before running the application, make sure your computer meets the following requirements:
*   Operating System: Windows, macOS, or Linux
*   Python Version: Python 3.8 or higher
*   Database Server: MySQL Server (included in XAMPP, WAMP, or standalone MySQL installation)

---

## 2. Database Configuration

### Step 1: Start your MySQL Server
*   If you are using XAMPP, open the XAMPP Control Panel and click the "Start" button next to MySQL (and Apache if needed).
*   Ensure that the server is running on the default port 3306.

### Step 2: Set up Database Credentials
The application is pre-configured to connect to your local MySQL server using standard default settings:
*   Host: localhost
*   Username: root
*   Password: "" (Empty password by default in XAMPP/WAMP)

(Note: The application has built-in smart initialization. On startup, it will automatically create the database "teacher_sms" and all required tables if they do not exist.)

---

## 3. Setup & Installation Steps

### Step 1: Extract the Source Code
Make sure you have all application files in your working directory. You should see the following folders and files:

*   main_app.py               (Main application launcher)
*   app_modules/              (Core modules: Auth, DB, Dashboard, Reports)
*   assets/                   (Banners and visual illustration files)
*   requirements.txt          (File containing system dependencies)
*   schema.sql                (Manual database script if needed)
*   .env.example              (Typical environment settings template)
*   README.md                 (This instruction guide)

### Step 2: Open Terminal / Command Prompt
Open your terminal (PowerShell, Command Prompt, or terminal emulator) and navigate to the directory where the source code is located:
```powershell
cd "path/to/Student Monitoring System"
```

### Step 3: Create a Virtual Environment (Recommended)
Creating an isolated environment is highly recommended to avoid dependency conflicts:
```powershell
python -m venv .venv
```

Activate the virtual environment:
*   Windows (PowerShell):
    ```powershell
    .venv\Scripts\Activate.ps1
    ```
*   Windows (Command Prompt):
    ```cmd
    .venv\Scripts\activate.bat
    ```
*   macOS / Linux:
    ```bash
    source .venv/bin/activate
    ```

### Step 4: Install Dependencies
Run the pip install command to download and install all necessary packages listed in requirements.txt:
```powershell
pip install -r requirements.txt
```

The dependencies include:
*   mysql-connector-python - For connecting to the MySQL database
*   tkcalendar - Interactive calendar widget for selecting attendance dates
*   openpyxl - For processing Excel file imports and exports
*   Pillow - Advanced image manipulation library for UI banners

---

## 4. Running the Application
Once the dependencies are installed and MySQL is running, start the application by running:
```powershell
python main_app.py
```

---

## 5. Default Test Credentials
Use the following pre-seeded credentials to explore the system:

### A. System Administrator Account
The Admin portal allows resetting user accounts, viewing audit trails, and clearing logs.
*   Username: admin
*   Password: admin
*   Recovery PIN: ADMIN-PIN

### B. Standard Teacher Account
The Teacher portal handles student profiles, daily attendance entries, and Excel report generation.
*   Username: teacher
*   Password: admin123
*   Recovery PIN: SMS-2026

(Note: You can also register a brand-new teacher account using the "Register" button on the login screen.)
