import tkinter as tk
from tkinter import messagebox
import sqlite3
import time
import datetime
import hashlib

class SignupPage:
    def __init__(self, on_success=None, on_login=None):
        self.on_success = on_success
        self.on_login = on_login
        self.window = tk.Toplevel()  # Use Toplevel so it can be opened from login
        self.window.title("SP - Smart Presence - Signup")
        self.window.configure(bg='#1a1a2e')

        try:
            self.window.state('zoomed')
        except Exception:
            try:
                self.window.attributes('-fullscreen', True)
            except Exception:
                self.window.geometry('1000x650')
        self.window.resizable(True, True)

        self.setup_database()
        self.create_signup_ui()

    def setup_database(self):
        try:
            self.conn = sqlite3.connect('attendance_system.db')
            self.cursor = self.conn.cursor()
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE,
                    password TEXT,
                    full_name TEXT,
                    role TEXT,
                    created_date TEXT
                )
            ''')
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to setup database: {str(e)}")

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def create_signup_ui(self):
        main_frame = tk.Frame(self.window, bg='#1a1a2e')
        main_frame.pack(fill='both', expand=True)

        left_panel = tk.Frame(main_frame, bg='#0f3460', width=450)
        left_panel.pack(side=tk.LEFT, fill='both')
        left_panel.pack_propagate(False)

        branding_container = tk.Frame(left_panel, bg='#0f3460')
        branding_container.place(relx=0.5, rely=0.5, anchor='center')

        icon_label = tk.Label(branding_container,
                             text="👤",
                             bg='#0f3460',
                             fg='#16c79a',
                             font=('Segoe UI', 120))
        icon_label.pack(pady=(0, 30))

        tk.Label(branding_container,
                text="SP",
                bg='#0f3460',
                fg='white',
                font=('Segoe UI', 38, 'bold')).pack()

        tk.Label(branding_container,
                text="Face Recognition Attendance",
                bg='#0f3460',
                fg='#16c79a',
                font=('Segoe UI', 14)).pack(pady=(5, 0))

        tk.Label(branding_container,
                text="Management System",
                bg='#0f3460',
                fg='#16c79a',
                font=('Segoe UI', 14)).pack()

        right_panel = tk.Frame(main_frame, bg='#1a1a2e')
        right_panel.pack(side=tk.RIGHT, fill='both', expand=True)

        form_container = tk.Frame(right_panel, bg='#1a1a2e')
        form_container.place(relx=0.5, rely=0.5, anchor='center')

        tk.Label(form_container,
                text="Create Account",
                bg='#1a1a2e',
                fg='white',
                font=('Segoe UI', 28, 'bold')).pack(pady=(0, 10))

        tk.Label(form_container,
                text="Please fill in the details below",
                bg='#1a1a2e',
                fg='#16c79a',
                font=('Segoe UI', 12)).pack(pady=(0, 40))

        # Remove full name input
        # Set focus to username entry after creation
        focus_username = True

        # Username
        tk.Label(form_container,
            text="Username",
            bg='#1a1a2e',
            fg='#16c79a',
            font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(0, 8))
        username_frame = tk.Frame(form_container, bg='#2d2d44', height=50)
        username_frame.pack(fill='x', pady=(0, 25))
        username_frame.pack_propagate(False)
        self.username_var = tk.StringVar()
        username_entry = tk.Entry(username_frame,
                      textvariable=self.username_var,
                      font=('Segoe UI', 12),
                      bg='#2d2d44',
                      fg='white',
                      relief=tk.FLAT,
                      insertbackground='white',
                      bd=0)
        username_entry.pack(fill='both', padx=15, pady=12)
        if 'focus_username' in locals():
            username_entry.focus_set()

        # Password
        tk.Label(form_container,
                text="Password",
                bg='#1a1a2e',
                fg='#16c79a',
                font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(0, 8))
        password_frame = tk.Frame(form_container, bg='#2d2d44', height=50)
        password_frame.pack(fill='x', pady=(0, 25))
        password_frame.pack_propagate(False)
        self.password_var = tk.StringVar()
        password_entry = tk.Entry(password_frame,
                                  textvariable=self.password_var,
                                  font=('Segoe UI', 12),
                                  bg='#2d2d44',
                                  fg='white',
                                  relief=tk.FLAT,
                                  insertbackground='white',
                                  show='●',
                                  bd=0)
        password_entry.pack(fill='both', padx=15, pady=12)

        # Confirm Password
        tk.Label(form_container,
                text="Confirm Password",
                bg='#1a1a2e',
                fg='#16c79a',
                font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(0, 8))
        confirm_frame = tk.Frame(form_container, bg='#2d2d44', height=50)
        confirm_frame.pack(fill='x', pady=(0, 35))
        confirm_frame.pack_propagate(False)
        self.confirm_var = tk.StringVar()
        confirm_entry = tk.Entry(confirm_frame,
                                 textvariable=self.confirm_var,
                                 font=('Segoe UI', 12),
                                 bg='#2d2d44',
                                 fg='white',
                                 relief=tk.FLAT,
                                 insertbackground='white',
                                 show='●',
                                 bd=0)
        confirm_entry.pack(fill='both', padx=15, pady=12)

        # Signup button
        signup_btn = tk.Button(form_container,
                             text="SIGN UP",
                             command=self.signup,
                             font=('Segoe UI', 13, 'bold'),
                             bg='#16c79a',
                             fg='white',
                             relief=tk.FLAT,
                             cursor='hand2',
                             activebackground='#11a67a',
                             activeforeground='white',
                             width=30,
                             height=2)
        signup_btn.pack(fill='x', pady=(0, 20))

        def on_enter(e):
            signup_btn.configure(bg='#11a67a')
        def on_leave(e):
            signup_btn.configure(bg='#16c79a')
        signup_btn.bind("<Enter>", on_enter)
        signup_btn.bind("<Leave>", on_leave)

        # Already have account
        info_frame = tk.Frame(form_container, bg='#16213e', relief=tk.FLAT)
        info_frame.pack(fill='x', pady=(20, 0))
        tk.Label(info_frame,
                text="Already have an account?",
                bg='#16213e',
                fg='white',
                font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=15, pady=10)
        login_link = tk.Label(info_frame,
                text="Login",
                bg='#16213e',
                fg='#16c79a',
                font=('Segoe UI', 10, 'bold'),
                cursor='hand2')
        login_link.pack(side=tk.LEFT, pady=10)
        login_link.bind("<Button-1>", lambda e: self.go_to_login())

        self.status_label = tk.Label(form_container,
                                     text="",
                                     bg='#1a1a2e',
                                     fg='#e74c3c',
                                     font=('Segoe UI', 9))
        self.status_label.pack(pady=(10, 0))

        self.window.bind('<Return>', lambda e: self.signup())

    def signup(self):
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()
        confirm = self.confirm_var.get().strip()
        if not username or not password or not confirm:
            self.status_label.config(text="Please fill all fields", fg='#e74c3c')
            return
        if password != confirm:
            self.status_label.config(text="Passwords do not match", fg='#e74c3c')
            self.password_var.set("")
            self.confirm_var.set("")
            return
        hashed_password = self.hash_password(password)
        try:
            import os
            import csv
            ts = time.time()
            date = datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M:%S')
            self.cursor.execute(
                "INSERT INTO users (username, password, full_name, role, created_date) VALUES (?, ?, ?, ?, ?)",
                (username, hashed_password, '', "user", date)
            )
            self.conn.commit()

            # Create a new CSV file for the user in StudentDetails
            student_details_dir = os.path.join(os.getcwd(), 'StudentDetails')
            if not os.path.exists(student_details_dir):
                os.makedirs(student_details_dir)
            user_csv_path = os.path.join(student_details_dir, f"{username}.csv")
            with open(user_csv_path, 'w', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(["Date", "Attendance"])

            self.status_label.config(text="Signup successful! Redirecting to login...", fg='#16c79a')
            self.window.update()
            time.sleep(0.7)
            self.window.destroy()
            # Open login page in fullscreen after signup
            try:
                from login_page import LoginPage
            except ImportError:
                import login_page
                LoginPage = login_page.LoginPage
            login_page_instance = LoginPage()
            login_page_instance.run()
        except sqlite3.IntegrityError:
            self.status_label.config(text="Username already exists", fg='#e74c3c')
        except Exception as e:
            messagebox.showerror("Error", f"Signup failed: {str(e)}")

    def go_to_login(self):
        self.window.destroy()
        if self.on_login:
            self.on_login()

    def run(self):
        self.window.mainloop()
