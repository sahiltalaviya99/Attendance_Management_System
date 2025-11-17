import tkinter as tk
from tkinter import messagebox
import sqlite3
import time
import datetime
import hashlib


class LoginPage:
    def __init__(self, on_success=None):
        self.on_success = on_success
        self.window = tk.Tk()
        self.window.title("Smart Presence - Login")
        self.window.configure(bg='#1a1a2e')

        # Try to open maximized on Windows; fallback to fullscreen or default size
        try:
            # Preferred on Windows
            self.window.state('zoomed')
        except Exception:
            try:
                # Fallback for other platforms
                self.window.attributes('-fullscreen', True)
            except Exception:
                # Final fallback: set a reasonable default size
                self.window.geometry('1000x650')

        # Allow resizing when maximized so users can restore/adjust
        self.window.resizable(True, True)

        self.setup_database()
        self.create_login_ui()

    def setup_database(self):
        """Initialize database and create default admin if not exists"""
        try:
            self.conn = sqlite3.connect('attendance_system.db')
            self.cursor = self.conn.cursor()

            # Create users table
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

            # Create default admin account if not exists
            default_admin = "admin"
            default_password = self.hash_password("admin123")

            self.cursor.execute("SELECT * FROM users WHERE username = ?", (default_admin,))
            if not self.cursor.fetchone():
                ts = time.time()
                date = datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M:%S')
                self.cursor.execute(
                    "INSERT INTO users (username, password, full_name, role, created_date) VALUES (?, ?, ?, ?, ?)",
                    (default_admin, default_password, "Administrator", "admin", date)
                )
                self.conn.commit()

        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to setup database: {str(e)}")

    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()

    def create_login_ui(self):
        # Main container
        main_frame = tk.Frame(self.window, bg='#1a1a2e')
        main_frame.pack(fill='both', expand=True)

        # Left panel - Branding
        left_panel = tk.Frame(main_frame, bg='#0f3460', width=450)
        left_panel.pack(side=tk.LEFT, fill='both')
        left_panel.pack_propagate(False)

        branding_container = tk.Frame(left_panel, bg='#0f3460')
        branding_container.place(relx=0.5, rely=0.5, anchor='center')

        # Large icon
        icon_label = tk.Label(branding_container,
                             text="👤",
                             bg='#0f3460',
                             fg='#16c79a',
                             font=('Segoe UI', 120))
        icon_label.pack(pady=(0, 30))

        # App title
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

        # Right panel - Login form
        right_panel = tk.Frame(main_frame, bg='#1a1a2e')
        right_panel.pack(side=tk.RIGHT, fill='both', expand=True)

        # Login form container
        form_container = tk.Frame(right_panel, bg='#1a1a2e')
        form_container.place(relx=0.5, rely=0.5, anchor='center')

        # Welcome text
        tk.Label(form_container,
                text="Welcome Back!",
                bg='#1a1a2e',
                fg='white',
                font=('Segoe UI', 28, 'bold')).pack(pady=(0, 10))

        tk.Label(form_container,
                text="Please login to your account",
                bg='#1a1a2e',
                fg='#16c79a',
                font=('Segoe UI', 12)).pack(pady=(0, 40))

        # Username field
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
        username_entry.focus_set()

        # Password field
        tk.Label(form_container,
                text="Password",
                bg='#1a1a2e',
                fg='#16c79a',
                font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(0, 8))

        password_frame = tk.Frame(form_container, bg='#2d2d44', height=50)
        password_frame.pack(fill='x', pady=(0, 35))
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

        # Login button
        login_btn = tk.Button(form_container,
                             text="LOGIN",
                             command=self.login,
                             font=('Segoe UI', 13, 'bold'),
                             bg='#16c79a',
                             fg='white',
                             relief=tk.FLAT,
                             cursor='hand2',
                             activebackground='#11a67a',
                             activeforeground='white',
                             width=30,
                             height=2)
        login_btn.pack(fill='x', pady=(0, 20))

        # Hover effect
        def on_enter(e):
            login_btn.configure(bg='#11a67a')

        def on_leave(e):
            login_btn.configure(bg='#16c79a')

        login_btn.bind("<Enter>", on_enter)
        login_btn.bind("<Leave>", on_leave)

        # Default credentials info
        info_frame = tk.Frame(form_container, bg='#16213e', relief=tk.FLAT)
        info_frame.pack(fill='x', pady=(20, 0))

        tk.Label(info_frame,
                text="ℹ️  Default Credentials",
                bg='#16213e',
                fg='#16c79a',
                font=('Segoe UI', 10, 'bold')).pack(pady=(10, 5), padx=15, anchor='w')

        tk.Label(info_frame,
                text="Username: admin  |  Password: admin123",
                bg='#16213e',
                fg='white',
                font=('Segoe UI', 9)).pack(pady=(0, 10), padx=15, anchor='w')


        # Sign Up link
        signup_frame = tk.Frame(form_container, bg='#1a1a2e')
        signup_frame.pack(fill='x', pady=(10, 0))
        tk.Label(signup_frame,
            text="Don't have an account?",
            bg='#1a1a2e',
            fg='white',
            font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=5)
        signup_link = tk.Label(signup_frame,
            text="Sign Up",
            bg='#1a1a2e',
            fg='#16c79a',
            font=('Segoe UI', 10, 'bold'),
            cursor='hand2')
        signup_link.pack(side=tk.LEFT)
        signup_link.bind("<Button-1>", lambda e: self.open_signup())

        # Bind Enter key to login
        self.window.bind('<Return>', lambda e: self.login())

        # Status label
        self.status_label = tk.Label(form_container,
                         text="",
                         bg='#1a1a2e',
                         fg='#e74c3c',
                         font=('Segoe UI', 9))
        self.status_label.pack(pady=(10, 0))
    def open_signup(self):
        self.window.withdraw()
        try:
            from signup_page import SignupPage
        except ImportError:
            import signup_page
            SignupPage = signup_page.SignupPage
        def show_login_again():
            self.username_var.set("")
            self.password_var.set("")
            self.status_label.config(text="")
            self.window.deiconify()
        SignupPage(on_login=show_login_again)


    def login(self):
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()

        # Debug print to check what is being read from the fields
        print(f"[DEBUG] Username entered: '{username}'")
        print(f"[DEBUG] Password entered: '{password}'")

        if not username or not password:
            self.status_label.config(text="Please enter both username and password", fg='#e74c3c')
            return

        # Hash the entered password
        hashed_password = self.hash_password(password)

        # Check credentials
        try:
            self.cursor.execute(
                "SELECT * FROM users WHERE username = ? AND password = ?",
                (username, hashed_password)
            )
            user = self.cursor.fetchone()

            if user:
                self.status_label.config(text="Login successful! Loading...", fg='#16c79a')
                self.window.update()
                time.sleep(0.5)

                # Close login window and open main system
                if self.on_success:
                    self.window.destroy()
                    self.on_success(username)
                else:
                    try:
                        import AMS_Run as ams
                        self.window.destroy()
                        app = ams.AttendanceSystem(username)
                        app.run()
                    except Exception:
                        messagebox.showinfo("Info", "Login successful. Implement on_success to start main app.")
            else:
                self.status_label.config(text="Invalid username or password", fg='#e74c3c')
                self.password_var.set("")

        except Exception as e:
            messagebox.showerror("Error", f"Login failed: {str(e)}")

    def run(self):
        self.window.mainloop()
