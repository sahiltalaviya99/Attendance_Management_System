import tkinter as tk
from tkinter import ttk, messagebox
import cv2
import csv
import os
import numpy as np
from PIL import Image, ImageTk
import pandas as pd
import datetime
import time
import sqlite3
from collections import defaultdict
import calendar

# Import the extracted LoginPage
from login_page import LoginPage


class AttendanceSystem:
    def __init__(self, username=None):
        self.username = username
        self.window = tk.Tk()
        self.setup_main_window()
        self.setup_styles()
        self.setup_database()
        self.create_dashboard()
        
    def setup_database(self):
        """Initialize SQLite database"""
        try:
            self.conn = sqlite3.connect('attendance_system.db')
            self.cursor = self.conn.cursor()
            
            # Create tables if they don't exist
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    enrollment TEXT,
                    name TEXT,
                    registration_date TEXT,
                    registration_time TEXT,
                    username TEXT
                )
            ''')
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS attendance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    enrollment TEXT,
                    name TEXT,
                    subject TEXT,
                    date TEXT,
                    time TEXT,
                    type TEXT,
                    username TEXT
                )
            ''')
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS subjects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    username TEXT
                )
            ''')
            
            self.conn.commit()
        except Exception as e:
            print(f"Database setup error: {e}")
    
    def setup_main_window(self):
        self.window.title("SP - Smart Presence")
        self.window.configure(background='#f0f2f5')

        # Try to open maximized on Windows; fallback to fullscreen or default size
        try:
            self.window.state('zoomed')
        except Exception:
            try:
                self.window.attributes('-fullscreen', True)
            except Exception:
                self.window.geometry('1600x900')

        self.window.resizable(True, True)
        
    def setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Custom styles
        self.style.configure('Sidebar.TFrame', background='#2c3e50')
        self.style.configure('Card.TFrame', background='white', relief='flat')
    
    def create_dashboard(self):
        """Create main dashboard interface"""
        # Main container
        main_container = tk.Frame(self.window, bg='#f0f2f5')
        main_container.pack(fill='both', expand=True)
        main_container.columnconfigure(1, weight=1)
        main_container.rowconfigure(0, weight=1)

        # Sidebar
        self.create_sidebar(main_container)

        # Main content area
        self.content_area = tk.Frame(main_container, bg='#f0f2f5')
        self.content_area.grid(row=0, column=1, sticky='nsew')

        # Show dashboard by default
        self.show_dashboard_content()
    
    def create_sidebar(self, parent):
        """Create sidebar navigation"""
        sidebar = tk.Frame(parent, bg='#2c3e50', width=250)
        sidebar.grid(row=0, column=0, sticky='ns')
        sidebar.pack_propagate(False)
        
        # Logo section
        logo_frame = tk.Frame(sidebar, bg='#34495e', height=100)
        logo_frame.pack(fill='x')
        logo_frame.pack_propagate(False)
        
        tk.Label(logo_frame, 
                text="👤 SP",
                bg='#34495e',
                fg='white',
                font=('Segoe UI', 24, 'bold')).pack(pady=30)
        
        # Navigation items
        nav_items = [
            ("📊 Dashboard", self.show_dashboard_content),
            ("➕ Add Student", self.show_registration_form),
            ("🤖 Train Model", self.train_model),
            ("✅ Take Attendance", self.show_attendance_options),
            ("📋 View Attendance", self.show_attendance_viewer),
            ("👥 Students", self.view_students),
            ("📚 Subjects", self.view_subjects),
            ("📈 Reports", self.show_reports),
            ("⚙️ Settings", self.show_settings),
            ("🔓 Logout", self.logout)
        ]
        
        self.nav_buttons = {}
        for text, command in nav_items:
            btn = tk.Button(sidebar,
                          text=text,
                          command=command,
                          font=('Segoe UI', 11),
                          bg='#2c3e50',
                          fg='white',
                          relief=tk.FLAT,
                          anchor='w',
                          padx=30,
                          pady=15,
                          cursor='hand2',
                          activebackground='#34495e',
                          activeforeground='white')
            btn.pack(fill='x')
            self.nav_buttons[text] = btn
            
            # Hover effects
            btn.bind('<Enter>', lambda e, b=btn: b.configure(bg='#34495e'))
            btn.bind('<Leave>', lambda e, b=btn: b.configure(bg='#2c3e50'))
        
        # Exit button at bottom
        exit_btn = tk.Button(sidebar,
                            text="🚪 Exit",
                            command=self.safe_exit,
                            font=('Segoe UI', 11, 'bold'),
                            bg='#e74c3c',
                            fg='white',
                            relief=tk.FLAT,
                            pady=15,
                            cursor='hand2')
        exit_btn.pack(side=tk.BOTTOM, fill='x', pady=20, padx=20)
    
    def clear_content_area(self):
        """Clear the content area"""
        for widget in self.content_area.winfo_children():
            widget.destroy()
    
    def show_dashboard_content(self):
        """Display main dashboard with statistics and charts"""
        self.clear_content_area()

        # Header
        header = tk.Frame(self.content_area, bg='#f0f2f5')
        header.pack(fill='x', padx=30, pady=20)

        tk.Label(header,
            text="Dashboard",
            bg='#f0f2f5',
            fg='#2c3e50',
            font=('Segoe UI', 28, 'bold')).pack(side=tk.LEFT)

        # Right-side controls: live time, refresh
        right_controls = tk.Frame(header, bg='#f0f2f5')
        right_controls.pack(side=tk.RIGHT)

        self.time_label = tk.Label(right_controls,
                       text=datetime.datetime.now().strftime('%B %d, %Y  %I:%M %p'),
                       bg='#f0f2f5',
                       fg='#7f8c8d',
                       font=('Segoe UI', 11))
        self.time_label.pack(side=tk.RIGHT, padx=(10, 0))

        refresh_btn = tk.Button(right_controls,
                    text="🔄 Refresh",
                    command=self.show_dashboard_content,
                    font=('Segoe UI', 10),
                    bg='#3498db',
                    fg='white',
                    relief=tk.FLAT,
                    cursor='hand2')
        refresh_btn.pack(side=tk.RIGHT, padx=(0, 10))

        # Start clock updater
        if not hasattr(self, '_clock_updater') or not self._clock_updater:
            self._clock_updater = True
            self.update_clock()

        # Statistics cards
        stats_frame = tk.Frame(self.content_area, bg='#f0f2f5')
        stats_frame.pack(fill='x', padx=30, pady=(0, 20))

        # Get statistics
        stats = self.get_statistics()

        # Create stat cards
        cards_data = [
            ("Total Students", stats['total_students'], "#3498db", "👥"),
            ("Total Subjects", stats['total_subjects'], "#e74c3c", "📚"),
            ("Today's Attendance", stats['today_attendance'], "#2ecc71", "✅"),
            ("This Month", stats['month_attendance'], "#f39c12", "📅")
        ]

        for i, (title, value, color, icon) in enumerate(cards_data):
            # attach handlers: students -> view_students, subjects -> view_subjects, others -> attendance viewer
            cmd = None
            if title == 'Total Students':
                cmd = self.view_students
            elif title == 'Total Subjects':
                cmd = self.view_subjects
            else:
                cmd = self.show_attendance_viewer

            self.create_stat_card(stats_frame, title, value, color, icon, i, command=cmd)

        # Charts section
        charts_frame = tk.Frame(self.content_area, bg='#f0f2f5')
        charts_frame.pack(fill='both', expand=True, padx=30, pady=(0, 30))
        charts_frame.columnconfigure(0, weight=3)
        charts_frame.columnconfigure(1, weight=1)
        charts_frame.rowconfigure(0, weight=1)

        # Left side - Attendance chart
        left_chart = tk.Frame(charts_frame, bg='white', relief=tk.FLAT)
        left_chart.grid(row=0, column=0, sticky='nsew', padx=(0, 15))
        self.create_attendance_chart(left_chart)

        # Right side - Calendar and recent activity
        right_panel = tk.Frame(charts_frame, bg='white', relief=tk.FLAT, width=400)
        right_panel.grid(row=0, column=1, sticky='nsew')
        right_panel.pack_propagate(False)
        self.create_calendar_panel(right_panel)
    
    def get_statistics(self):
        """Get user-specific statistics from CSV"""
        import os
        import csv
        stats = {
            'total_students': 1,  # Each user is counted as 1
            'total_subjects': 0,  # Not tracked in user CSV
            'today_attendance': 0,
            'month_attendance': 0
        }
        user_csv = os.path.join(os.getcwd(), 'StudentDetails', f'{self.username}.csv')
        today = datetime.datetime.now().strftime('%Y-%m-%d')
        month = datetime.datetime.now().strftime('%Y-%m')
        if os.path.exists(user_csv):
            with open(user_csv, 'r', newline='') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    date = row.get('Date', '')
                    if date == today:
                        stats['today_attendance'] += 1
                    if date.startswith(month):
                        stats['month_attendance'] += 1
        return stats
    
    def create_stat_card(self, parent, title, value, color, icon, position, command=None):
        """Create a statistics card"""
        card = tk.Frame(parent, bg='white', relief=tk.FLAT, bd=0)
        card.pack(side=tk.LEFT, fill='both', expand=True, padx=(0, 15 if position < 3 else 0))
        
        # Add shadow effect
        card.configure(highlightbackground='#ecf0f1', highlightthickness=1)
        
        content = tk.Frame(card, bg='white')
        content.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Icon
        icon_label = tk.Label(content,
                            text=icon,
                            bg='white',
                            font=('Segoe UI', 32))
        icon_label.pack(anchor='w')
        
        # Value
        value_label = tk.Label(content,
                             text=str(value),
                             bg='white',
                             fg=color,
                             font=('Segoe UI', 32, 'bold'))
        value_label.pack(anchor='w', pady=(5, 0))
        
        # Title
        title_label = tk.Label(content,
                             text=title,
                             bg='white',
                             fg='#7f8c8d',
                             font=('Segoe UI', 11))
        title_label.pack(anchor='w')

        # Make card clickable if a callback was provided
        if command:
            def _on_click(e=None, fn=command):
                try:
                    fn()
                except Exception:
                    pass

            # bind click and change cursor
            for w in (card, content, icon_label, value_label, title_label):
                try:
                    w.bind('<Button-1>', _on_click)
                    w.configure(cursor='hand2')
                except Exception:
                    pass
            # hover effect
            def _enter(e):
                card.configure(highlightbackground='#d0d7de')
            def _leave(e):
                card.configure(highlightbackground='#ecf0f1')
            card.bind('<Enter>', _enter)
            card.bind('<Leave>', _leave)

        # return card for potential further use
        return card

    def update_clock(self):
        """Update dashboard clock label every second"""
        try:
            if hasattr(self, 'time_label'):
                self.time_label.config(text=datetime.datetime.now().strftime('%B %d, %Y  %I:%M %p'))
            if getattr(self, '_clock_updater', False):
                self.window.after(1000, self.update_clock)
        except Exception:
            pass
    
    def create_attendance_chart(self, parent):
        """Create attendance chart"""
        # Header
        header = tk.Frame(parent, bg='white')
        header.pack(fill='x', padx=20, pady=20)
        
        tk.Label(header,
                text="📊 Attendance Statistics",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 14, 'bold')).pack(side=tk.LEFT)
        
        # Get last 7 days attendance data
        chart_data = self.get_weekly_attendance()
        
        # Simple bar chart
        chart_frame = tk.Frame(parent, bg='white')
        chart_frame.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        if chart_data:
            max_count = max(chart_data.values()) if chart_data.values() else 1
            
            for date, count in chart_data.items():
                day_frame = tk.Frame(chart_frame, bg='white')
                day_frame.pack(side=tk.LEFT, fill='both', expand=True, padx=5)
                
                # Bar
                bar_height = int((count / max_count) * 200) if max_count > 0 else 0
                spacer = tk.Frame(day_frame, bg='white', height=200-bar_height)
                spacer.pack()
                
                bar = tk.Frame(day_frame, bg='#3498db', width=40, height=bar_height)
                bar.pack()
                
                # Count label
                tk.Label(day_frame,
                        text=str(count),
                        bg='white',
                        fg='#2c3e50',
                        font=('Segoe UI', 10, 'bold')).pack(pady=5)
                
                # Date label
                tk.Label(day_frame,
                        text=date.split('-')[2],
                        bg='white',
                        fg='#7f8c8d',
                        font=('Segoe UI', 9)).pack()
    
    def get_weekly_attendance(self):
        """Get attendance data for last 7 days"""
        data = {}
        try:
            for i in range(6, -1, -1):
                date = (datetime.datetime.now() - datetime.timedelta(days=i)).strftime('%Y-%m-%d')
                self.cursor.execute("SELECT COUNT(DISTINCT enrollment) FROM attendance WHERE date = ?", (date,))
                count = self.cursor.fetchone()[0]
                data[date] = count
        except Exception as e:
            print(f"Error getting weekly attendance: {e}")
        return data
    
    def create_calendar_panel(self, parent):
        """Create calendar and recent activity panel"""
        # Header
        tk.Label(parent,
                text="📅 Calendar",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 14, 'bold')).pack(padx=20, pady=20, anchor='w')
        
        # Simple calendar display
        cal_frame = tk.Frame(parent, bg='white')
        cal_frame.pack(fill='x', padx=20)
        
        now = datetime.datetime.now()
        
        # Month/Year header
        tk.Label(cal_frame,
                text=now.strftime('%B %Y'),
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 12, 'bold')).pack(pady=10)
        
        # Day names
        days_frame = tk.Frame(cal_frame, bg='white')
        days_frame.pack()
        
        for day in ['M', 'T', 'W', 'T', 'F', 'S', 'S']:
            tk.Label(days_frame,
                    text=day,
                    bg='white',
                    fg='#7f8c8d',
                    font=('Segoe UI', 9, 'bold'),
                    width=4).pack(side=tk.LEFT, padx=2)
        
        # Calendar grid (simplified)
        grid_frame = tk.Frame(cal_frame, bg='white')
        grid_frame.pack(pady=10)
        
        # Get attendance dates for highlighting
        month_start = now.replace(day=1).strftime('%Y-%m-%d')
        self.cursor.execute("SELECT DISTINCT date FROM attendance WHERE date >= ? AND date < ?",
                          (month_start, now.strftime('%Y-%m-%d')))
        attendance_dates = {row[0].split('-')[2] for row in self.cursor.fetchall()}
        
        # Create simplified calendar grid
        cal = calendar.monthcalendar(now.year, now.month)
        for week in cal:
            week_frame = tk.Frame(grid_frame, bg='white')
            week_frame.pack()
            for day in week:
                if day == 0:
                    tk.Label(week_frame, text='', bg='white', width=4).pack(side=tk.LEFT, padx=2, pady=2)
                else:
                    day_str = str(day).zfill(2)
                    bg_color = '#3498db' if day_str in attendance_dates else 'white'
                    fg_color = 'white' if day_str in attendance_dates else '#2c3e50'
                    
                    if day == now.day:
                        bg_color = '#2ecc71'
                        fg_color = 'white'
                    
                    tk.Label(week_frame,
                            text=str(day),
                            bg=bg_color,
                            fg=fg_color,
                            font=('Segoe UI', 9),
                            width=4,
                            relief=tk.FLAT).pack(side=tk.LEFT, padx=2, pady=2)
        
        # Recent activity
        tk.Label(parent,
                text="Recent Activity",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 12, 'bold')).pack(padx=20, pady=(20, 10), anchor='w')
        
        activity_frame = tk.Frame(parent, bg='white')
        activity_frame.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        # Get recent attendance
        self.cursor.execute("SELECT name, subject, time FROM attendance ORDER BY date DESC, time DESC LIMIT 5")
        recent = self.cursor.fetchall()
        
        for name, subject, time in recent:
            item = tk.Frame(activity_frame, bg='#ecf0f1')
            item.pack(fill='x', pady=2)
            
            tk.Label(item,
                    text=f"✓ {name}",
                    bg='#ecf0f1',
                    fg='#2c3e50',
                    font=('Segoe UI', 9, 'bold'),
                    anchor='w').pack(fill='x', padx=10, pady=2)
            
            tk.Label(item,
                    text=f"{subject} • {time}",
                    bg='#ecf0f1',
                    fg='#7f8c8d',
                    font=('Segoe UI', 8),
                    anchor='w').pack(fill='x', padx=10, pady=(0, 5))
    
    def show_registration_form(self):
        """Show student registration form"""
        self.clear_content_area()
        
        # Header
        header = tk.Frame(self.content_area, bg='#f0f2f5')
        header.pack(fill='x', padx=30, pady=20)
        
        tk.Label(header,
                text="Add New Student",
                bg='#f0f2f5',
                fg='#2c3e50',
                font=('Segoe UI', 28, 'bold')).pack(side=tk.LEFT)
        
        # Form container
        form_container = tk.Frame(self.content_area, bg='white', relief=tk.FLAT)
        form_container.pack(fill='both', expand=True, padx=30, pady=(0, 30))
        
        form = tk.Frame(form_container, bg='white')
        form.pack(padx=50, pady=50)
        
        # Enrollment Number
        tk.Label(form,
                text="Enrollment Number",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 12, 'bold')).grid(row=0, column=0, sticky='w', pady=(0, 5))
        
        self.enrollment_var = tk.StringVar()
        enrollment_entry = tk.Entry(form,
                                   textvariable=self.enrollment_var,
                                   font=('Segoe UI', 12),
                                   bg='#ecf0f1',
                                   fg='#2c3e50',
                                   relief=tk.FLAT,
                                   bd=0,
                                   width=40)
        enrollment_entry.grid(row=1, column=0, pady=(0, 20), ipady=10, ipadx=10)
        
        # Student Name
        tk.Label(form,
                text="Student Name",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 12, 'bold')).grid(row=2, column=0, sticky='w', pady=(0, 5))
        
        self.name_var = tk.StringVar()
        name_entry = tk.Entry(form,
                            textvariable=self.name_var,
                            font=('Segoe UI', 12),
                            bg='#ecf0f1',
                            fg='#2c3e50',
                            relief=tk.FLAT,
                            bd=0,
                            width=40)
        name_entry.grid(row=3, column=0, pady=(0, 30), ipady=10, ipadx=10)
        
        # Buttons
        btn_frame = tk.Frame(form, bg='white')
        btn_frame.grid(row=4, column=0, pady=20)
        
        clear_btn = tk.Button(btn_frame,
                             text="Clear",
                             command=self.clear_fields,
                             font=('Segoe UI', 11, 'bold'),
                             bg='#95a5a6',
                             fg='white',
                             relief=tk.FLAT,
                             cursor='hand2',
                             width=15,
                             pady=10)
        clear_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        capture_btn = tk.Button(btn_frame,
                               text="📸 Capture Images",
                               command=self.take_images,
                               font=('Segoe UI', 11, 'bold'),
                               bg='#3498db',
                               fg='white',
                               relief=tk.FLAT,
                               cursor='hand2',
                               width=20,
                               pady=10)
        capture_btn.pack(side=tk.LEFT)
    
    def show_attendance_options(self):
        """Show attendance taking options"""
        self.clear_content_area()
        
        # Header
        header = tk.Frame(self.content_area, bg='#f0f2f5')
        header.pack(fill='x', padx=30, pady=20)
        
        tk.Label(header,
                text="Take Attendance",
                bg='#f0f2f5',
                fg='#2c3e50',
                font=('Segoe UI', 28, 'bold')).pack(side=tk.LEFT)
        
        # Options
        options_frame = tk.Frame(self.content_area, bg='#f0f2f5')
        options_frame.pack(expand=True)
        
        # Automatic Attendance
        auto_card = tk.Frame(options_frame, bg='white', relief=tk.FLAT)
        auto_card.pack(side=tk.LEFT, padx=20)
        
        content1 = tk.Frame(auto_card, bg='white')
        content1.pack(padx=40, pady=40)
        
        tk.Label(content1,
                text="📷",
                bg='white',
                font=('Segoe UI', 48)).pack(pady=10)
        
        tk.Label(content1,
                text="Automatic Attendance",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 16, 'bold')).pack(pady=10)
        
        tk.Label(content1,
                text="Use face recognition to\nautomatically mark attendance",
                bg='white',
                fg='#7f8c8d',
                font=('Segoe UI', 10),
                justify=tk.CENTER).pack(pady=10)
        
        tk.Button(content1,
                 text="Start",
                 command=self.take_attendance,
                 font=('Segoe UI', 12, 'bold'),
                 bg='#3498db',
                 fg='white',
                 relief=tk.FLAT,
                 cursor='hand2',
                 width=15,
                 pady=10).pack(pady=20)
        
        # Manual Attendance
        manual_card = tk.Frame(options_frame, bg='white', relief=tk.FLAT)
        manual_card.pack(side=tk.LEFT, padx=20)
        
        content2 = tk.Frame(manual_card, bg='white')
        content2.pack(padx=40, pady=40)
        
        tk.Label(content2,
                text="✏️",
                bg='white',
                font=('Segoe UI', 48)).pack(pady=10)
        
        tk.Label(content2,
                text="Manual Attendance",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 16, 'bold')).pack(pady=10)
        
        tk.Label(content2,
                text="Manually enter student\nattendance records",
                bg='white',
                fg='#7f8c8d',
                font=('Segoe UI', 10),
                justify=tk.CENTER).pack(pady=10)
        
        tk.Button(content2,
                 text="Start",
                 command=self.manual_attendance,
                 font=('Segoe UI', 12, 'bold'),
                 bg='#2ecc71',
                 fg='white',
                 relief=tk.FLAT,
                 cursor='hand2',
                 width=15,
                 pady=10).pack(pady=20)
    
    def show_attendance_viewer(self):
        """Show attendance records viewer"""
        self.clear_content_area()
        
        # Header
        header = tk.Frame(self.content_area, bg='#f0f2f5')
        header.pack(fill='x', padx=30, pady=20)
        
        tk.Label(header,
                text="Attendance Records",
                bg='#f0f2f5',
                fg='#2c3e50',
                font=('Segoe UI', 28, 'bold')).pack(side=tk.LEFT)
        
        # Filters
        filter_frame = tk.Frame(self.content_area, bg='white')
        filter_frame.pack(fill='x', padx=30, pady=(0, 10))
        
        filter_content = tk.Frame(filter_frame, bg='white')
        filter_content.pack(padx=20, pady=15)
        
        tk.Label(filter_content,
                text="Filter by Subject:",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=(0, 10))
        
        # Get subjects
        self.cursor.execute("SELECT name FROM subjects")
        subjects = ['All'] + [row[0] for row in self.cursor.fetchall()]
        
        self.filter_var = tk.StringVar(value='All')
        filter_combo = ttk.Combobox(filter_content,
                                   textvariable=self.filter_var,
                                   values=subjects,
                                   state='readonly',
                                   width=20)
        filter_combo.pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(filter_content,
                 text="Apply Filter",
                 command=lambda: self.load_attendance_table(self.filter_var.get()),
                 font=('Segoe UI', 10, 'bold'),
                 bg='#3498db',
                 fg='white',
                 relief=tk.FLAT,
                 cursor='hand2',
                 padx=20,
                 pady=5).pack(side=tk.LEFT)
        
        # Table
        self.table_frame = tk.Frame(self.content_area, bg='white')
        self.table_frame.pack(fill='both', expand=True, padx=30, pady=(0, 30))
        
        self.load_attendance_table('All')
    
    def load_attendance_table(self, subject_filter):
        """Load attendance data from user CSV into table"""
        import os
        import csv
        for widget in self.table_frame.winfo_children():
            widget.destroy()
        # Create treeview
        style = ttk.Style()
        style.configure("Modern.Treeview",
                       background="white",
                       foreground="#2c3e50",
                       fieldbackground="white",
                       rowheight=30)
        style.configure("Modern.Treeview.Heading",
                       background="#34495e",
                       foreground="white",
                       font=('Segoe UI', 10, 'bold'))
        tree = ttk.Treeview(self.table_frame,
               columns=('Date', 'Time', 'Name', 'Subject'),
               show='headings',
               style="Modern.Treeview")
        tree.heading('Date', text='Date')
        tree.heading('Time', text='Time')
        tree.heading('Name', text='Name')
        tree.heading('Subject', text='Subject')
        tree.column('Date', width=120, anchor='center')
        tree.column('Time', width=100, anchor='center')
        tree.column('Name', width=150, anchor='center')
        tree.column('Subject', width=120, anchor='center')
        scrollbar = ttk.Scrollbar(self.table_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        # Load data from user CSV
        attendance_dir = os.path.join(os.getcwd(), 'Attendance')
        import glob
        csv_files = glob.glob(os.path.join(attendance_dir, '*.csv'))
        for csv_file in csv_files:
            with open(csv_file, 'r', newline='') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    date_val = row.get('Date', row.get('date', ''))
                    time_val = row.get('Time', row.get('time', ''))
                    name_val = row.get('Name', row.get('name', ''))
                    subject_val = row.get('Subject', row.get('subject', ''))
                    # Skip header rows that may appear as data
                    if (date_val and date_val.lower() == 'date') or (name_val and name_val.lower() == 'name') or (subject_val and subject_val.lower() == 'subject') or (time_val and time_val.lower() == 'time'):
                        continue
                    if not date_val and 'Time' in row:
                        date_val = row.get('Time', '')
                    if not name_val and 'Enrollment' in row:
                        name_val = row.get('Enrollment', '')
                    # Apply subject filter
                    if subject_filter != 'All' and subject_val != subject_filter:
                        continue
                    tree.insert('', 'end', values=(date_val, time_val, name_val, subject_val))
        tree.pack(side=tk.LEFT, fill='both', expand=True, padx=20, pady=20)
        scrollbar.pack(side=tk.RIGHT, fill='y', pady=20)
    
    def show_reports(self):
        """Show reports and analytics"""
        self.clear_content_area()
        
        # Header
        header = tk.Frame(self.content_area, bg='#f0f2f5')
        header.pack(fill='x', padx=30, pady=20)
        
        tk.Label(header,
                text="Reports & Analytics",
                bg='#f0f2f5',
                fg='#2c3e50',
                font=('Segoe UI', 28, 'bold')).pack(side=tk.LEFT)
        
        # Report options
        options_frame = tk.Frame(self.content_area, bg='#f0f2f5')
        options_frame.pack(fill='both', expand=True, padx=30)
        
        # Student-wise report
        report1 = tk.Frame(options_frame, bg='white')
        report1.grid(row=0, column=0, padx=10, pady=10, sticky='nsew')
        
        tk.Label(report1,
                text="📊 Student-wise Report",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 14, 'bold')).pack(padx=20, pady=20)
        
        tk.Label(report1,
                text="View attendance statistics\nfor each student",
                bg='white',
                fg='#7f8c8d',
                font=('Segoe UI', 10),
                justify=tk.CENTER).pack(padx=20, pady=10)
        
        tk.Button(report1,
                 text="Generate",
                 command=self.generate_student_report,
                 font=('Segoe UI', 11, 'bold'),
                 bg='#3498db',
                 fg='white',
                 relief=tk.FLAT,
                 cursor='hand2',
                 width=15,
                 pady=8).pack(padx=20, pady=20)
        
        # Subject-wise report
        report2 = tk.Frame(options_frame, bg='white')
        report2.grid(row=0, column=1, padx=10, pady=10, sticky='nsew')
        
        tk.Label(report2,
                text="📚 Subject-wise Report",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 14, 'bold')).pack(padx=20, pady=20)
        
        tk.Label(report2,
                text="View attendance statistics\nfor each subject",
                bg='white',
                fg='#7f8c8d',
                font=('Segoe UI', 10),
                justify=tk.CENTER).pack(padx=20, pady=10)
        
        tk.Button(report2,
                 text="Generate",
                 command=self.generate_subject_report,
                 font=('Segoe UI', 11, 'bold'),
                 bg='#2ecc71',
                 fg='white',
                 relief=tk.FLAT,
                 cursor='hand2',
                 width=15,
                 pady=8).pack(padx=20, pady=20)
        
        # Monthly report
        report3 = tk.Frame(options_frame, bg='white')
        report3.grid(row=1, column=0, padx=10, pady=10, sticky='nsew')
        
        tk.Label(report3,
                text="📅 Monthly Report",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 14, 'bold')).pack(padx=20, pady=20)
        
        tk.Label(report3,
                text="View monthly attendance\nstatistics and trends",
                bg='white',
                fg='#7f8c8d',
                font=('Segoe UI', 10),
                justify=tk.CENTER).pack(padx=20, pady=10)
        
        tk.Button(report3,
                 text="Generate",
                 command=self.generate_monthly_report,
                 font=('Segoe UI', 11, 'bold'),
                 bg='#e67e22',
                 fg='white',
                 relief=tk.FLAT,
                 cursor='hand2',
                 width=15,
                 pady=8).pack(padx=20, pady=20)
        
        # Export report
        report4 = tk.Frame(options_frame, bg='white')
        report4.grid(row=1, column=1, padx=10, pady=10, sticky='nsew')
        
        tk.Label(report4,
                text="💾 Export Data",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 14, 'bold')).pack(padx=20, pady=20)
        
        tk.Label(report4,
                text="Export attendance data\nto CSV format",
                bg='white',
                fg='#7f8c8d',
                font=('Segoe UI', 10),
                justify=tk.CENTER).pack(padx=20, pady=10)
        
        tk.Button(report4,
                 text="Export",
                 command=self.export_data,
                 font=('Segoe UI', 11, 'bold'),
                 bg='#9b59b6',
                 fg='white',
                 relief=tk.FLAT,
                 cursor='hand2',
                 width=15,
                 pady=8).pack(padx=20, pady=20)
        
        options_frame.columnconfigure(0, weight=1)
        options_frame.columnconfigure(1, weight=1)
    
    def generate_student_report(self):
        """Generate student-wise attendance report"""
        report_window = tk.Toplevel(self.window)
        report_window.title("Student-wise Report")
        report_window.geometry('900x600')
        report_window.configure(bg='white')
        
        # Header
        tk.Label(report_window,
                text="📊 Student-wise Attendance Report",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 18, 'bold')).pack(pady=20)
        
        # Get data
        self.cursor.execute("""
            SELECT s.enrollment, s.name, 
                   COUNT(DISTINCT a.date) as days_present
            FROM students s
            LEFT JOIN attendance a ON s.enrollment = a.enrollment
            GROUP BY s.enrollment, s.name
            ORDER BY s.name
        """)
        
        data = self.cursor.fetchall()
        
        # Create treeview
        tree_frame = tk.Frame(report_window, bg='white')
        tree_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        tree = ttk.Treeview(tree_frame,
                           columns=('Enrollment', 'Name', 'Days Present', 'Percentage'),
                           show='headings')
        
        tree.heading('Enrollment', text='Enrollment')
        tree.heading('Name', text='Name')
        tree.heading('Days Present', text='Days Present')
        tree.heading('Percentage', text='Attendance %')
        
        tree.column('Enrollment', width=120, anchor='center')
        tree.column('Name', width=250, anchor='w')
        tree.column('Days Present', width=150, anchor='center')
        tree.column('Percentage', width=150, anchor='center')
        
        # Calculate total days
        self.cursor.execute("SELECT COUNT(DISTINCT date) FROM attendance")
        total_days = self.cursor.fetchone()[0] or 1
        
        for enrollment, name, days_present in data:
            percentage = (days_present / total_days * 100) if total_days > 0 else 0
            tree.insert('', 'end', values=(enrollment, name, days_present, f"{percentage:.1f}%"))
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill='both', expand=True)
        scrollbar.pack(side=tk.RIGHT, fill='y')
    
    def generate_subject_report(self):
        """Generate subject-wise attendance report"""
        report_window = tk.Toplevel(self.window)
        report_window.title("Subject-wise Report")
        report_window.geometry('800x500')
        report_window.configure(bg='white')
        
        # Header
        tk.Label(report_window,
                text="📚 Subject-wise Attendance Report",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 18, 'bold')).pack(pady=20)
        
        # Get data
        self.cursor.execute("""
            SELECT subject, 
                   COUNT(DISTINCT enrollment) as unique_students,
                   COUNT(*) as total_records
            FROM attendance
            GROUP BY subject
            ORDER BY subject
        """)
        
        data = self.cursor.fetchall()
        
        # Create treeview
        tree_frame = tk.Frame(report_window, bg='white')
        tree_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        tree = ttk.Treeview(tree_frame,
                           columns=('Subject', 'Unique Students', 'Total Records'),
                           show='headings')
        
        tree.heading('Subject', text='Subject')
        tree.heading('Unique Students', text='Unique Students')
        tree.heading('Total Records', text='Total Records')
        
        tree.column('Subject', width=300, anchor='w')
        tree.column('Unique Students', width=200, anchor='center')
        tree.column('Total Records', width=200, anchor='center')
        
        for row in data:
            tree.insert('', 'end', values=row)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill='both', expand=True)
        scrollbar.pack(side=tk.RIGHT, fill='y')
    
    def generate_monthly_report(self):
        """Generate monthly attendance report"""
        report_window = tk.Toplevel(self.window)
        report_window.title("Monthly Report")
        report_window.geometry('800x500')
        report_window.configure(bg='white')
        
        # Header
        tk.Label(report_window,
                text="📅 Monthly Attendance Report",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 18, 'bold')).pack(pady=20)
        
        # Get data for last 6 months
        months_data = []
        for i in range(5, -1, -1):
            date = datetime.datetime.now() - datetime.timedelta(days=i*30)
            month_str = date.strftime('%Y-%m')
            
            self.cursor.execute("""
                SELECT COUNT(DISTINCT enrollment) 
                FROM attendance 
                WHERE date LIKE ?
            """, (f"{month_str}%",))
            
            count = self.cursor.fetchone()[0]
            months_data.append((date.strftime('%B %Y'), count))
        
        # Create treeview
        tree_frame = tk.Frame(report_window, bg='white')
        tree_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        tree = ttk.Treeview(tree_frame,
                           columns=('Month', 'Unique Students'),
                           show='headings')
        
        tree.heading('Month', text='Month')
        tree.heading('Unique Students', text='Unique Students Attended')
        
        tree.column('Month', width=400, anchor='w')
        tree.column('Unique Students', width=300, anchor='center')
        
        for month, count in months_data:
            tree.insert('', 'end', values=(month, count))
        
        tree.pack(fill='both', expand=True)
    
    def export_data(self):
        """Export attendance data to CSV"""
        try:
            timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"Attendance_Export_{timestamp}.csv"
            
            self.cursor.execute("SELECT * FROM attendance ORDER BY date DESC, time DESC")
            data = self.cursor.fetchall()
            
            with open(filename, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['ID', 'Enrollment', 'Name', 'Subject', 'Date', 'Time', 'Type'])
                writer.writerows(data)
            
            messagebox.showinfo("Success", f"Data exported successfully to {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export data: {str(e)}")
    
    def show_settings(self):
        """Show settings panel"""
        self.clear_content_area()
        
        # Header
        header = tk.Frame(self.content_area, bg='#f0f2f5')
        header.pack(fill='x', padx=30, pady=20)
        
        tk.Label(header,
                text="Settings",
                bg='#f0f2f5',
                fg='#2c3e50',
                font=('Segoe UI', 28, 'bold')).pack(side=tk.LEFT)
        
        # Settings content
        settings_frame = tk.Frame(self.content_area, bg='white')
        settings_frame.pack(fill='both', expand=True, padx=30, pady=(0, 30))
        
        content = tk.Frame(settings_frame, bg='white')
        content.pack(padx=40, pady=40)
        
        # Database management
        tk.Label(content,
                text="Database Management",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 16, 'bold')).pack(anchor='w', pady=(0, 20))
        
        tk.Button(content,
                 text="🗑️ Clear All Attendance Records",
                 command=self.clear_attendance,
                 font=('Segoe UI', 11, 'bold'),
                 bg='#e74c3c',
                 fg='white',
                 relief=tk.FLAT,
                 cursor='hand2',
                 width=30,
                 pady=10).pack(anchor='w', pady=5)
        
        tk.Button(content,
                 text="💾 Backup Database",
                 command=self.backup_database,
                 font=('Segoe UI', 11, 'bold'),
                 bg='#3498db',
                 fg='white',
                 relief=tk.FLAT,
                 cursor='hand2',
                 width=30,
                 pady=10).pack(anchor='w', pady=5)
        
        # System info
        tk.Label(content,
                text="System Information",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 16, 'bold')).pack(anchor='w', pady=(40, 20))
        
        stats = self.get_statistics()
        
        info_frame = tk.Frame(content, bg='#ecf0f1')
        info_frame.pack(fill='x', pady=10)
        
        info_text = f"""
        Total Students: {stats['total_students']}
        Total Subjects: {stats['total_subjects']}
        Total Attendance Records: {stats['month_attendance']}
        Database: attendance_system.db
        """
        
        tk.Label(info_frame,
                text=info_text,
                bg='#ecf0f1',
                fg='#2c3e50',
                font=('Segoe UI', 11),
                justify=tk.LEFT).pack(padx=20, pady=20)
    
    def clear_attendance(self):
        """Clear all attendance records"""
        if messagebox.askyesno("Confirm", "Are you sure you want to delete all attendance records? This cannot be undone."):
            try:
                self.cursor.execute("DELETE FROM attendance")
                self.conn.commit()
                messagebox.showinfo("Success", "All attendance records have been deleted")
                self.show_dashboard_content()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to clear records: {str(e)}")
    
    def backup_database(self):
        """Backup database"""
        try:
            timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_file = f"attendance_system_backup_{timestamp}.db"
            
            import shutil
            shutil.copy2('attendance_system.db', backup_file)
            
            messagebox.showinfo("Success", f"Database backed up to {backup_file}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to backup database: {str(e)}")
    
    # Core functionality methods (from original code)
    def clear_fields(self):
        self.enrollment_var.set("")
        self.name_var.set("")
    
    def validate_input(self):
        enrollment = self.enrollment_var.get().strip()
        name = self.name_var.get().strip()
        
        if not enrollment:
            messagebox.showwarning("Input Error", "Please enter enrollment number")
            return False
        
        if not name:
            messagebox.showwarning("Input Error", "Please enter student name")
            return False
        
        if not enrollment.isdigit():
            messagebox.showwarning("Input Error", "Enrollment number must contain only digits")
            return False
            
        return True
    
    def take_images(self):
        if not self.validate_input():
            return
            
        enrollment = self.enrollment_var.get().strip()
        name = self.name_var.get().strip()
        
        try:
            os.makedirs("TrainingImage", exist_ok=True)
            
            cam = cv2.VideoCapture(0)
            if not cam.isOpened():
                messagebox.showerror("Camera Error", "Cannot access camera")
                return
            
            cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                
            detector = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            sampleNum = 0
            max_samples = 20
            cv2.namedWindow('Face Capture - Press Q to quit', cv2.WINDOW_NORMAL)
            while True:
                ret, img = cam.read()
                if not ret:
                    break
                img = cv2.flip(img, 1)
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                faces = detector.detectMultiScale(gray, 1.3, 5, minSize=(100, 100))
                for (x, y, w, h) in faces:
                    cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 3)
                    if w >= 100 and h >= 100:
                        sampleNum += 1
                        face_img = gray[y:y+h, x:x+w]
                        face_img = cv2.resize(face_img, (200, 200))
                        cv2.imwrite(f"TrainingImage/{name}.{enrollment}.{sampleNum}.jpg", face_img)
                    cv2.putText(img, f'Samples: {sampleNum}/{max_samples}', (x, y-10), 
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                cv2.putText(img, f'Total: {sampleNum}/{max_samples}', (10, 60), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.imshow('Face Capture - Press Q to quit', img)
                if cv2.waitKey(100) & 0xFF == ord('q') or sampleNum >= max_samples:
                    break
            
            cam.release()
            cv2.destroyAllWindows()
            
            self.save_student_details(enrollment, name)
            messagebox.showinfo("Success", f"Images captured successfully!\nTotal: {sampleNum}\nPlease train the model.")
            self.clear_fields()
            
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
    
    def save_student_details(self, enrollment, name):
        try:
            ts = time.time()
            date = datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d')
            current_time = datetime.datetime.fromtimestamp(ts).strftime('%H:%M:%S')
            
            self.cursor.execute(
                "INSERT OR REPLACE INTO students (enrollment, name, registration_date, registration_time) VALUES (?, ?, ?, ?)",
                (enrollment, name, date, current_time)
            )
            self.conn.commit()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save student: {str(e)}")
    
    def train_model(self):
        try:
            os.makedirs("TrainingImageLabel", exist_ok=True)
            recognizer = cv2.face.LBPHFaceRecognizer_create()
            faces, ids = self.get_images_and_labels("TrainingImage")
            
            if len(faces) == 0:
                messagebox.showwarning("Training Error", "No training images found!")
                return
            
            recognizer.train(faces, np.array(ids))
            recognizer.save("TrainingImageLabel/Trainner.yml")
            
            messagebox.showinfo("Success", f"Model trained successfully!\nTotal images: {len(faces)}\nStudents: {len(set(ids))}")
            
        except Exception as e:
            messagebox.showerror("Training Error", f"Failed to train: {str(e)}")
    
    def get_images_and_labels(self, path):
        if not os.path.exists(path):
            return [], []
            
        image_paths = [os.path.join(path, f) for f in os.listdir(path) if f.endswith(('.jpg', '.jpeg', '.png'))]
        face_samples = []
        ids = []
        
        for image_path in image_paths:
            try:
                pil_image = Image.open(image_path).convert('L')
                img_np = np.array(pil_image, 'uint8')
                filename = os.path.basename(image_path)
                parts = filename.split('.')
                
                if len(parts) >= 2 and parts[1].isdigit():
                    face_samples.append(img_np)
                    ids.append(int(parts[1]))
            except:
                continue
        
        return face_samples, ids
    
    def take_attendance(self):
        subject = self.get_subject_input("Automatic Attendance")
        if subject:
            AttendanceTaker(self.window, subject, self.conn)
    
    def manual_attendance(self):
        ManualAttendanceFiller(self.window, self.conn)
    
    def view_students(self):
        StudentViewer(self.window, self.conn)
    
    def view_subjects(self):
        SubjectManager(self.window, self.conn)
    
    def get_subject_input(self, title):
        dialog = tk.Toplevel(self.window)
        dialog.title(title)
        dialog.geometry('400x200')
        dialog.configure(bg='white')
        dialog.transient(self.window)
        dialog.grab_set()
        
        tk.Label(dialog, text="Select Subject:", bg='white', fg='#2c3e50', font=('Segoe UI', 12, 'bold')).pack(pady=20)
        
        self.cursor.execute("SELECT name FROM subjects ORDER BY name")
        subjects = [r[0] for r in self.cursor.fetchall()]
        
        combo_var = tk.StringVar()
        combo = ttk.Combobox(dialog, textvariable=combo_var, values=subjects, font=('Segoe UI', 11), width=30)
        combo.pack(pady=10)
        
        result = [None]
        
        def on_ok():
            val = combo_var.get().strip()
            if val:
                self.cursor.execute("INSERT OR IGNORE INTO subjects (name) VALUES (?)", (val,))
                self.conn.commit()
                result[0] = val
                dialog.destroy()
        
        tk.Button(dialog, text="OK", command=on_ok, font=('Segoe UI', 11, 'bold'), bg='#3498db', fg='white', relief=tk.FLAT, width=15, pady=8).pack(pady=20)
        
        self.window.wait_window(dialog)
        return result[0]
    
    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            try:
                if hasattr(self, 'conn'):
                    self.conn.close()
            except:
                pass
            try:
                self.window.destroy()
            except:
                pass
            try:
                # Restart the login page and start a new main app on success
                def start_main():
                    app = AttendanceSystem()
                    app.run()
                login = LoginPage(on_success=start_main)
                login.run()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to restart login: {str(e)}")

    def safe_exit(self):
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            try:
                self.conn.close()
            except:
                pass
            self.window.destroy()
    
    def run(self):
        try:
            self.window.mainloop()
        finally:
            if hasattr(self, 'conn'):
                self.conn.close()


# Supporting classes
class AttendanceTaker:
    def __init__(self, parent, subject, conn):
        self.parent = parent
        self.subject = subject
        self.conn = conn
        self.attendance_data = []
        self.recognition_confirmed = {}
        self.last_success_name = None
        self.last_success_time = 0
        
        self.setup_ui()
        if self.load_model_and_camera():
            self.parent.after(10, self.process_frame)
    
    def load_model_and_camera(self):
        try:
            self.recognizer = cv2.face.LBPHFaceRecognizer_create()
            if not os.path.exists("TrainingImageLabel/Trainner.yml"):
                messagebox.showerror("Error", "Model not found. Train first!")
                return False
            
            self.recognizer.read("TrainingImageLabel/Trainner.yml")
            self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            
            cursor = self.conn.cursor()
            cursor.execute("SELECT enrollment, name FROM students")
            self.students = {int(row[0]): row[1] for row in cursor.fetchall()}
            
            self.cam = cv2.VideoCapture(0)
            if not self.cam.isOpened():
                messagebox.showerror("Error", "Cannot access camera")
                return False
            
            self.start_time = time.time()
            return True
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return False
    
    def setup_ui(self):
        self.win = tk.Toplevel(self.parent)
        self.win.title(f'Attendance - {self.subject}')
        self.win.geometry('900x700')
        self.win.configure(bg='#f0f2f5')
        
        tk.Label(self.win, text=f'Taking Attendance - {self.subject}', bg='#f0f2f5', fg='#2c3e50', font=('Segoe UI', 16, 'bold')).pack(pady=20)
        
        self.preview_label = tk.Label(self.win, bg='black')
        self.preview_label.pack(fill='both', expand=True, padx=20, pady=20)
        
        self.status_label = tk.Label(self.win, text='Ready...', bg='#f0f2f5', fg='#7f8c8d', font=('Segoe UI', 11))
        self.status_label.pack(pady=10)
        
        tk.Button(self.win, text='Stop & Save', command=self.stop_and_finish, bg='#e74c3c', fg='white', font=('Segoe UI', 12, 'bold'), relief=tk.FLAT, pady=10).pack(pady=20)
        
        self.running = True
        self.win.protocol('WM_DELETE_WINDOW', self.stop_and_finish)
    
    def process_frame(self):
        if not self.running:
            return
        try:
            ret, frame = self.cam.read()
            if ret:
                frame = cv2.flip(frame, 1)
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = self.face_cascade.detectMultiScale(gray, 1.3, 5, minSize=(100, 100))
                show_message = False
                message_coords = None
                for (x, y, w, h) in faces:
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 3)
                    face_region = cv2.resize(gray[y:y+h, x:x+w], (200, 200))
                    enrollment, confidence = self.recognizer.predict(face_region)
                    if confidence < 60:
                        name = self.students.get(enrollment, "Unknown")
                        if name != "Unknown":
                            self.recognition_confirmed[enrollment] = self.recognition_confirmed.get(enrollment, 0) + 1
                            if self.recognition_confirmed[enrollment] >= 3 and not any(e[0] == enrollment for e in self.attendance_data):
                                ts = time.time()
                                date = datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d')
                                current_time = datetime.datetime.fromtimestamp(ts).strftime('%H:%M:%S')
                                self.attendance_data.append((enrollment, name, date, current_time))
                                self.status_label.config(text=f"Attendance marked for: {name} ✔", fg="#27ae60", font=('Segoe UI', 12, 'bold'))
                                # Set flag to show message and store coordinates
                                self._attendance_message_time = time.time()
                                self._attendance_message_coords = (x, y)
                                def reset_status():
                                    self.status_label.config(text="Ready for next student...", fg="#7f8c8d", font=('Segoe UI', 11))
                                self.win.after(2000, reset_status)
                # Draw message if within 2 seconds of marking attendance
                if hasattr(self, '_attendance_message_time') and time.time() - self._attendance_message_time < 2:
                    if hasattr(self, '_attendance_message_coords') and self._attendance_message_coords:
                        x, y = self._attendance_message_coords
                        cv2.putText(frame, "Attendance Marked!", (x, y-30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 3)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(rgb)
                img = img.resize((860, 600))
                imgtk = ImageTk.PhotoImage(image=img)
                self.preview_label.imgtk = imgtk
                self.preview_label.config(image=imgtk)
        except:
            pass
        if self.running:
            self.win.after(30, self.process_frame)
    
    def stop_and_finish(self):
        self.running = False
        try:
            if hasattr(self, 'cam') and self.cam.isOpened():
                self.cam.release()
        except:
            pass
        
        try:
            self.win.destroy()
        except:
            pass
        
        if self.attendance_data:
            self.save_attendance()
    
    def save_attendance(self):
        try:
            import os
            import csv
            ts = time.time()
            date = datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d')
            current_time = datetime.datetime.fromtimestamp(ts).strftime('%H-%M-%S')
            # Save to user-specific CSV
            parent_app = getattr(self.parent, 'username', None)
            if parent_app:
                user_csv = os.path.join(os.getcwd(), 'StudentDetails', f'{self.parent.username}.csv')
                file_exists = os.path.exists(user_csv)
                with open(user_csv, 'a', newline='') as f:
                    writer = csv.writer(f)
                    if not file_exists:
                        writer.writerow(['Date', 'Attendance'])
                    for data in self.attendance_data:
                        writer.writerow([date, 'Present'])
            # Still save to Attendance folder for backup if needed
            os.makedirs("Attendance", exist_ok=True)
            filename = f"Attendance/{self.subject}_{date}_{current_time}.csv"
            with open(filename, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['Enrollment', 'Name', 'Date', 'Time'])
                for data in self.attendance_data:
                    writer.writerow(data)
            cursor = self.conn.cursor()
            for enrollment, name, att_date, att_time in self.attendance_data:
                cursor.execute(
                    "INSERT INTO attendance (enrollment, name, subject, date, time, type) VALUES (?, ?, ?, ?, ?, ?)",
                    (enrollment, name, self.subject, att_date, att_time, 'automatic')
                )
            self.conn.commit()
            messagebox.showinfo("Success", f"Attendance saved successfully!\nFile: {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {str(e)}")


class ManualAttendanceFiller:
    def __init__(self, parent, conn):
        self.parent = parent
        self.conn = conn
        self.students_data = []
        self.setup_ui()
    
    def setup_ui(self):
        self.window = tk.Toplevel(self.parent)
        self.window.title("Manual Attendance")
        self.window.geometry('700x650')
        self.window.configure(bg='white')
        
        # Header
        tk.Label(self.window,
                text="✏️ Manual Attendance Entry",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 18, 'bold')).pack(pady=20)
        scrollbar.pack(side=tk.RIGHT, fill='y')
        
        self.students_list = tk.Listbox(list_frame, font=('Segoe UI', 10), bg='#ecf0f1', fg='#2c3e50', relief=tk.FLAT, yscrollcommand=scrollbar.set)
        self.students_list.pack(fill='both', expand=True, padx=2, pady=2)
        scrollbar.config(command=self.students_list.yview)
        
        # Save button
        tk.Button(self.window, text="💾 Save Attendance", command=self.save_attendance, font=('Segoe UI', 12, 'bold'), bg='#2ecc71', fg='white', relief=tk.FLAT, pady=12).pack(fill='x', padx=40, pady=(0, 20))
    
    def add_student(self):
        enrollment = self.enroll_var.get().strip()
        name = self.name_var.get().strip()
        
        if not enrollment or not name:
            messagebox.showwarning("Input Error", "Please fill both fields")
            return
        
        if not enrollment.isdigit():
            messagebox.showwarning("Input Error", "Enrollment must be numeric")
            return
        
        self.students_list.insert(tk.END, f"{enrollment} - {name}")
        self.students_data.append((enrollment, name))
        
        self.enroll_var.set("")
        self.name_var.set("")
    
    def save_attendance(self):
        if not self.subject_var.get().strip():
            messagebox.showwarning("Input Error", "Please enter subject name")
            return
        if not self.students_data:
            messagebox.showwarning("Input Error", "No students added")
            return
        try:
            import os
            import csv
            subject = self.subject_var.get().strip()
            self.cursor.execute("INSERT OR IGNORE INTO subjects (name) VALUES (?)", (subject,))
            self.conn.commit()
            ts = time.time()
            date = datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d')
            current_time = datetime.datetime.fromtimestamp(ts).strftime('%H-%M-%S')
            # Save to user-specific CSV
            parent_app = getattr(self.parent, 'username', None)
            if parent_app:
                user_csv = os.path.join(os.getcwd(), 'StudentDetails', f'{self.parent.username}.csv')
                file_exists = os.path.exists(user_csv)
                with open(user_csv, 'a', newline='') as f:
                    writer = csv.writer(f)
                    if not file_exists:
                        writer.writerow(['Date', 'Attendance'])
                    for enrollment, name in self.students_data:
                        writer.writerow([date, 'Present'])
            # Still save to Attendance folder for backup if needed
            filename = f"Attendance/Manual_{subject}_{date}_{current_time}.csv"
            os.makedirs("Attendance", exist_ok=True)
            with open(filename, 'w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(['Enrollment', 'Name', 'Date', 'Time'])
                for enrollment, name in self.students_data:
                    writer.writerow([enrollment, name, date, current_time])
            for enrollment, name in self.students_data:
                self.cursor.execute(
                    "INSERT INTO attendance (enrollment, name, subject, date, time, type) VALUES (?, ?, ?, ?, ?, ?)",
                    (enrollment, name, subject, date, current_time, 'manual')
                )
            self.conn.commit()
            messagebox.showinfo("Success", f"Attendance saved to {filename}")
            self.window.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {str(e)}")


class StudentViewer:
    def __init__(self, parent, conn):
        self.parent = parent
        self.conn = conn
        self.view_students()

    def view_students(self):
        import os
        import csv
        students = []
        # Load from database
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT enrollment, name, registration_date, registration_time FROM students ORDER BY enrollment")
            students = cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load data: {str(e)}")
            students = []
        # Load from user CSV
        username = getattr(self.parent, 'username', None)
        csv_students = []
        if username:
            user_csv = os.path.join(os.getcwd(), 'StudentDetails', f'{username}.csv')
            if os.path.exists(user_csv):
                with open(user_csv, 'r', newline='') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        # Only add if not already in students
                        csv_students.append((username, username, row.get('Date', ''), ''))
        # Merge and deduplicate
        all_students = list({(s[0], s[1], s[2], s[3]) for s in students + csv_students})
        if not all_students:
            messagebox.showinfo("Info", "No students found!")
            return
        window = tk.Toplevel(self.parent)
        window.title("Registered Students")
        window.geometry('1000x600')
        window.configure(bg='white')
        # Header
        tk.Label(window,
                text="👥 Registered Students Database",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 18, 'bold')).pack(pady=20)
        # Info
        tk.Label(window,
                text="💡 Double-click on a student to view their images",
                bg='white',
                fg='#7f8c8d',
                font=('Segoe UI', 10)).pack(pady=(0, 10))
        # Treeview
        tree_frame = tk.Frame(window, bg='white')
        tree_frame.pack(fill='both', expand=True, padx=20, pady=20)
        tree = ttk.Treeview(tree_frame,
                           columns=('Enrollment', 'Name', 'Date', 'Time'),
                           show='headings')
        tree.heading('Enrollment', text='Enrollment')
        tree.heading('Name', text='Name')
        tree.heading('Date', text='Registration Date')
        tree.heading('Time', text='Registration Time')
        tree.column('Enrollment', width=150, anchor='center')
        tree.column('Name', width=300, anchor='w')
        tree.column('Date', width=200, anchor='center')
        tree.column('Time', width=200, anchor='center')
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill='y')
        tree.pack(side=tk.LEFT, fill='both', expand=True)
        for student in all_students:
            tree.insert('', 'end', values=student)
        def on_double_click(event):
            item = tree.selection()[0]
            values = tree.item(item, 'values')
            if values:
                self.show_student_images(values[0], values[1])
        tree.bind('<Double-1>', on_double_click)
    
    def show_student_images(self, enrollment, name):
        window = tk.Toplevel(self.parent)
        window.title(f"Images - {name}")
        window.geometry('800x700')
        window.configure(bg='white')
        
        tk.Label(window,
                text=f"📸 Images - {name} ({enrollment})",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 16, 'bold')).pack(pady=20)
        
        import re
        image_dir = "TrainingImage"
        if not os.path.exists(image_dir):
            messagebox.showinfo("Info", "No training images found")
            return
        
        pattern = re.compile(r'(^|[._])' + re.escape(str(enrollment)) + r'([._])')
        student_images = []
        
        for filename in os.listdir(image_dir):
            if filename.lower().endswith(('.jpg', '.jpeg', '.png')) and pattern.search(filename):
                student_images.append(os.path.join(image_dir, filename))
        
        if not student_images:
            messagebox.showinfo("Info", f"No images found for {name}")
            return
        
        canvas = tk.Canvas(window, bg='white')
        scrollbar = ttk.Scrollbar(window, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        row, col = 0, 0
        for img_path in student_images[:20]:
            try:
                img = Image.open(img_path)
                img.thumbnail((150, 150))
                photo = ImageTk.PhotoImage(img)
                
                img_frame = tk.Frame(scrollable_frame, bg='#ecf0f1')
                img_frame.grid(row=row, column=col, padx=10, pady=10)
                
                label = tk.Label(img_frame, image=photo, bg='#ecf0f1')
                label.image = photo
                label.pack(padx=5, pady=5)
                
                col += 1
                if col >= 4:
                    col = 0
                    row += 1
            except:
                continue
        
        canvas.pack(side="left", fill="both", expand=True, padx=20, pady=20)
        scrollbar.pack(side="right", fill="y", pady=20)


class SubjectManager:
    def __init__(self, parent, conn):
        self.parent = parent
        self.conn = conn
        self.show_subjects()
    
    def show_subjects(self):
        window = tk.Toplevel(self.parent)
        window.title("Manage Subjects")
        window.geometry('500x550')
        window.configure(bg='white')
        
        # Header
        tk.Label(window,
                text="📚 Manage Subjects",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 18, 'bold')).pack(pady=20)
        
        # Add subject
        add_frame = tk.Frame(window, bg='white')
        add_frame.pack(fill='x', padx=30, pady=(0, 10))
        
        new_subj_var = tk.StringVar()
        entry = tk.Entry(add_frame, textvariable=new_subj_var, font=('Segoe UI', 11), bg='#ecf0f1', relief=tk.FLAT, width=30)
        entry.pack(side=tk.LEFT, ipady=8, padx=(0, 10))
        
        def add_subject():
            name = new_subj_var.get().strip()
            if not name:
                messagebox.showwarning("Input Error", "Please enter a subject name")
                return
            try:
                cursor = self.conn.cursor()
                cursor.execute("INSERT OR IGNORE INTO subjects (name) VALUES (?)", (name,))
                self.conn.commit()
                new_subj_var.set("")
                refresh_list()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add: {e}")
        
        tk.Button(add_frame, text="➕ Add", command=add_subject, font=('Segoe UI', 11, 'bold'), bg='#3498db', fg='white', relief=tk.FLAT, width=10, pady=8).pack(side=tk.RIGHT)
        
        tk.Label(window,
                text="Double-click a subject to view its attendance",
                bg='white',
                fg='#7f8c8d',
                font=('Segoe UI', 9)).pack(padx=30, pady=(0, 10), anchor='w')
        
        # List
        list_frame = tk.Frame(window, bg='#ecf0f1')
        list_frame.pack(fill='both', expand=True, padx=30, pady=(0, 30))
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill='y')
        
        listbox = tk.Listbox(list_frame, font=('Segoe UI', 11), bg='#ecf0f1', fg='#2c3e50', relief=tk.FLAT, yscrollcommand=scrollbar.set)
        listbox.pack(fill='both', expand=True, padx=5, pady=5)
        scrollbar.config(command=listbox.yview)
        
        def refresh_list():
            listbox.delete(0, tk.END)
            cursor = self.conn.cursor()
            cursor.execute("SELECT name FROM subjects ORDER BY name")
            for row in cursor.fetchall():
                listbox.insert(tk.END, row[0])
        
        def on_double_click(event):
            sel = listbox.curselection()
            if sel:
                subject = listbox.get(sel[0])
                self.view_subject_attendance(subject)
        
        listbox.bind('<Double-1>', on_double_click)
        refresh_list()
    
    def view_subject_attendance(self, subject):
        window = tk.Toplevel(self.parent)
        window.title(f"Attendance - {subject}")
        window.geometry('1000x600')
        window.configure(bg='white')
        
        tk.Label(window,
                text=f"📋 Attendance Records - {subject}",
                bg='white',
                fg='#2c3e50',
                font=('Segoe UI', 18, 'bold')).pack(pady=20)
        
        tree_frame = tk.Frame(window, bg='white')
        tree_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        tree = ttk.Treeview(tree_frame,
                           columns=('Enrollment', 'Name', 'Date', 'Time', 'Type'),
                           show='headings')
        
        tree.heading('Enrollment', text='Enrollment')
        tree.heading('Name', text='Name')
        tree.heading('Date', text='Date')
        tree.heading('Time', text='Time')
        tree.heading('Type', text='Type')
        
        tree.column('Enrollment', width=120, anchor='center')
        tree.column('Name', width=250, anchor='w')
        tree.column('Date', width=150, anchor='center')
        tree.column('Time', width=120, anchor='center')
        tree.column('Type', width=100, anchor='center')
        
        cursor = self.conn.cursor()
        cursor.execute("SELECT enrollment, name, date, time, type FROM attendance WHERE subject = ? ORDER BY date DESC, time DESC", (subject,))
        
        for row in cursor.fetchall():
            tree.insert('', 'end', values=row)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill='y')
        tree.pack(side=tk.LEFT, fill='both', expand=True)


if __name__ == "__main__":
    try:
        def start_main(username):
            app = AttendanceSystem(username)
            app.run()
        
        login = LoginPage(on_success=start_main)
        login.run()
    except Exception as e:
        messagebox.showerror("Fatal Error", f"Application failed to start: {str(e)}")