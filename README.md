# 📸 Smart Presence – Attendance Management System using Face Recognition

Smart Presence is an advanced **Python-based attendance system** that uses **OpenCV facial recognition** to automatically detect and mark attendance for students or employees.  
The system includes a **modern dashboard**, subject management, attendance filtering, CSV export, and optional database storage.

---

## ⭐ Key Features

### 🔹 Face Recognition Attendance
- Real-time face detection and recognition  
- Automatically records attendance with **name, time, and subject**  
- Students get **instant feedback** ("Attendance Marked") on camera screen  

### 🔹 Student Registration
- Register new students with **ID & Name**  
- Captures **20–200 images** per student  
- Stores images in `TrainingImage/` folder

### 🔹 Model Training
- Train facial recognition model using captured images  
- Takes **5–10 minutes** depending on dataset size  
- Saves trained model in `TrainingImageLabel/`

### 🔹 View Attendance
- View all attendance records  
- Filter by:
  - Subject  
  - Date  
  - Name  
  - Time  
- Attendance saved as **CSV files**

### 🔹 Manual Attendance
- Mark attendance manually when face recognition is not required  
- Also stored in CSV + database (optional)

### 🔹 Dashboard
- Total Students  
- Total Subjects  
- Today’s Attendance  
- This Month’s Attendance  
- Attendance Statistics Graph  
- Calendar with daily highlights  
- Recent activity section  

### 🔹 Subject Management
- Add new subjects  
- Assign subject to attendance  
- Manage all subjects from the dashboard  

### 🔹 Database Storage (Optional)
- Supports **MySQL / WAMP Server**  
- Update DB credentials in `AMS_Run.py`

### 🔹 Modern UI
- Sidebar navigation  
- Clean, professional dashboard layout  
- Easy to use: Students, Subjects, Reports, Settings, Logout  

---

## 📂 Project Workflow

### 1️⃣ Register Student  
- Enter **Student ID** & **Name**  
- Click **Take Images**  
- System captures 20–200 facial images  

### 2️⃣ Train the Model  
- Click **Train Model**  
- Training uses collected images  
- Saves `.yml` model file inside `TrainingImageLabel/`

### 3️⃣ Take Attendance  
- Click **Take Attendance**  
- Camera opens → Face detected → Attendance stored  
- System saves CSV in `Attendance/` folder  

### 4️⃣ View Attendance  
- See all attendance logs  
- Filter by subject/date/name  

### 5️⃣ Manual Attendance  
- Use when face recognition is not required  

### 6️⃣ Subject Management  
- Add/remove/manage subject names  

---

## 🚀 Requirements

Install these Python packages:

```bash




pip install opencv-python
pip install Pillow
pip install pandas

---

## 📬 Contact

For help, queries, or collaboration:

👉 **Portfolio:** https://sahiltalaviya-portfolio.netlify.app/
👉 **Github:** https://github.com/sahiltalaviya99



---