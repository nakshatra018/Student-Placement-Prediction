# Student Placement Prediction System

A comprehensive, production-ready Machine Learning web application designed to predict the likelihood of student placements based on academic and skill-related parameters. The application uses a Python Flask backend, Scikit-learn Random Forest classification, SQLite database storage, Chart.js for data visualization, and a premium custom styled Bootstrap 5 user interface with Light/Dark mode.

---

## Technical Stack
- **Frontend**: HTML5, CSS3 (custom styling, glassmorphism), Bootstrap 5, Bootstrap Icons, JavaScript (ES6)
- **Charts**: Chart.js (custom dashboard integration)
- **Backend**: Python 3.14 (Flask framework)
- **Database**: SQLite3
- **Machine Learning**: Scikit-learn (Random Forest Classifier), Pandas, Numpy, Joblib

---

## Features
1. **User Authentication**: Secure signup and login for students and administrators, with role-based dashboard access.
2. **Interactive Student Form**: Easy-to-use form with live client-side validation to evaluate age, CGPA, attendance, projects, internships, aptitude, communication, and technical ratings.
3. **ML Prediction Engine**: Random Forest Classifier evaluating parameters, outputting real-time probability gauge representations, and storing outputs.
4. **Actionable Feedback**: Rule-based feedback generator offering tailored study and resume suggestions depending on weak features.
5. **Admin Console**: Unified portal where administrators can search and filter student records (by name, gender, or outcome), delete records, and download filtered lists as standard CSV files.
6. **Analytics Hub**: Deep metrics dashboards showcasing class placement rates, averages (CGPA, skills), ranges distributions, and comparative profiles.
7. **Premium UI & UX**: Modern glassmorphic cards, sleek navigation, slideout sidebar, dark mode support, and seamless screen transitions.
8. **Export Reports**: Standard print stylesheet overrides allowing students to download/print prediction sheets as formatted PDFs.

---

## Architectural Layout

### System Architecture

```mermaid
graph TD
    User([User Browser]) -->|HTTP Requests| Flask[Flask Web Server (app.py)]
    Flask -->|Session & Credentials| Auth[Auth Guard Middleware]
    Flask -->|Database CRUD| DB_Manager[Database Manager (database.py)]
    DB_Manager <-->|SQL Queries| SQLite[(SQLite Database: placement_system.db)]
    
    Flask -->|Predict Raw Inputs| Prediction[Prediction Pipeline]
    Prediction -->|Scale Features| Scaler[Fitted StandardScaler (scaler.joblib)]
    Scaler -->|Standardized Array| Classifier[Random Forest Classifier (random_forest_model.joblib)]
    Classifier -->|Placement Prob & Target| Flask
    
    Flask -->|Render Templates| Jinja[Jinja2 HTML Templates]
    Jinja -->|Bootstrap & Chart.js| User
```

### Student Prediction Workflow

```mermaid
sequenceDiagram
    autonumber
    actor Student
    participant WebApp as Flask Web Server
    participant DB as SQLite Database
    participant Scaler as StandardScaler (joblib)
    participant Model as Random Forest Model (joblib)
    
    Student->>WebApp: Submit Student Data Form
    Note over WebApp: Server-side validation check
    WebApp->>DB: Save Student academic parameters
    Note over WebApp: Format features for scaling
    WebApp->>Scaler: Transform features
    Scaler-->>WebApp: Scaled numeric array
    WebApp->>Model: Predict Probability & Target Class
    Model-->>WebApp: Returns probability (e.g. 78%) & Class (1/0)
    Note over WebApp: Run Rule-based Recommendation engine
    WebApp->>DB: Save prediction & recommendation text
    WebApp-->>Student: Display circular gauge, status, and suggestions
```

---

## Directory Structure
```
student_placement_prediction/
│
├── app.py                     # Main Flask backend application (routes, prediction APIs, auth)
├── database.py                # Database connection, schemas, and helper queries
├── train_model.py             # Script to generate synthetic dataset, train Scikit-learn model, and save model files
├── seed_db.py                 # Script to seed database tables with sample testing profiles
├── schema.sql                 # SQL script for database structure
├── requirements.txt           # Python dependency file
├── placement_dataset.csv      # Generated CSV dataset containing 1,000 student rows
├── README.md                  # System Documentation and Deployment instructions
│
├── models/                    # Serialized machine learning models
│   ├── random_forest_model.joblib
│   └── scaler.joblib
│
├── static/
│   ├── css/
│   │   └── style.css          # Customized CSS variables, dark themes, and layout animations
│   └── js/
│       └── main.js            # Frontend JavaScript for Theme Toggle and inputs validation
│
└── templates/                 # Jinja2 Flask templates
    ├── base.html              # Shell layout with navigation sidebars, headers, and dependencies
    ├── login.html             # User registration and login page
    ├── register.html          # Registration form
    ├── dashboard.html         # User Dashboard (Summary cards, prediction history)
    ├── predict.html           # Prediction form and results dashboard (probability gauge, recommendations)
    ├── admin.html             # Admin panel (list view, search/filter, delete records, CSV export)
    └── analytics.html         # Admin Analytics (distributions and comparative averages charts)
```

---

## Setup and Installation

### Prerequisites
- Python 3.10+ (Tested on Python 3.14.1)
- pip package manager

### Steps
1. **Clone or Navigate to the Folder**:
   ```bash
   cd C:\Users\NAKSHATRA SHARMA\.gemini\antigravity\scratch\student_placement_prediction
   ```

2. **Install Dependencies**:
   ```bash
   python -m pip install -r requirements.txt
   ```

3. **Initialize and Seed Database**:
   *(Running this generates `placement_dataset.csv` and trains the Random Forest model if not already done, then seeds the SQLite tables with default data)*
   ```bash
   python train_model.py
   python seed_db.py
   ```

4. **Launch the Server**:
   ```bash
   python app.py
   ```
   The application will start on `http://127.0.0.1:5000/`.

---

## Test Accounts & Credentials
The database seeds default credentials to help with immediate verification:

### 1. Administrator Account
- **Username**: `admin`
- **Password**: `admin123`
- *Access rights*: Admin Console, Student Records Table, Filter & Search, CSV Export, Analytics Hub charts.

### 2. Sample Student Accounts
- **Username**: `student_1` to `student_60` (e.g. `student_1`, `student_2`, ..., `student_60`)
- **Password**: `student123`
- *Access rights*: Student Dashboard, Prediction history logs, Placement Prediction form.

---

## Database Schema Structure
The system maps relationships using three tables with standard constraints:

### 1. `Users`
Holds login details and user roles.
- `id` (INTEGER, Primary Key, Auto-Increment)
- `username` (TEXT, Unique, Not Null)
- `password` (TEXT, Not Null - hashed using PBKDF2)
- `role` (TEXT, Defaults to 'student', e.g. 'student', 'admin')
- `created_at` (TIMESTAMP, Defaults to current time)

### 2. `Students`
Holds scholastic qualifications and skill scores.
- `id` (INTEGER, Primary Key, Auto-Increment)
- `user_id` (INTEGER, Foreign Key referencing `Users(id)` on delete cascade)
- `name` (TEXT, Not Null)
- `age` (INTEGER, Not Null)
- `gender` (TEXT, Not Null, e.g. 'Male', 'Female')
- `cgpa` (REAL, Not Null)
- `attendance` (REAL, Not Null)
- `projects` (INTEGER, Not Null)
- `internships` (INTEGER, Not Null)
- `communication` (INTEGER, Not Null, Scale 1-10)
- `aptitude` (INTEGER, Not Null, Scale 0-100)
- `technical` (INTEGER, Not Null, Scale 1-10)
- `created_at` (TIMESTAMP, Defaults to current time)

### 3. `Predictions`
Stores results output by the Random Forest model.
- `id` (INTEGER, Primary Key, Auto-Increment)
- `student_id` (INTEGER, Foreign Key referencing `Students(id)` on delete cascade)
- `placed_probability` (REAL, Not Null, Range 0.0 - 100.0)
- `prediction_result` (INTEGER, Not Null, `1` for Placed, `0` for Not Placed)
- `recommendations` (TEXT, Semicolon separated recommendations)
- `created_at` (TIMESTAMP, Defaults to current time)

---

## Machine Learning Pipeline Specifications
1. **Features Matrix**:
   - `Age`, `Gender` (Encoded: 0=Female, 1=Male), `CGPA`, `Attendance_Percentage`, `Number_of_Projects`, `Number_of_Internships`, `Communication_Skill_Rating`, `Aptitude_Score`, `Technical_Skill_Rating`.
2. **Preprocessing**:
   - Features scaled using `StandardScaler` to uniform standard deviation.
3. **Model Selection**:
   - `RandomForestClassifier` (parameters: `n_estimators=100`, `max_depth=8`, `min_samples_split=5`) trained on 800 training records.
4. **Accuracy Details**:
   - Achieves ~79% classification accuracy on randomized test sets. Precision and recall scores represent consistent balances across positive/negative predictions.

---

## Verification Test Cases

| Test ID | Test Domain | Description | Steps | Expected Result |
| :--- | :--- | :--- | :--- | :--- |
| **TC-01** | Authentication | Register a student account | Open `/register`, enter `newstudent` / `newpass123`, role `student`, submit. | User successfully created; redirected to `/login` with success alert. |
| **TC-02** | Authentication | Attempt duplicate username registration | Open `/register`, enter `admin` / `pass`, submit. | Validation fails; returns alert "Username already exists." |
| **TC-03** | Authorization | Restrict admin routes for students | Login as `student_1`, navigate to `/admin`. | Access denied; user redirected to `/dashboard` with warning. |
| **TC-04** | Form Validation | Submit form with invalid inputs | Navigate to `/predict`, set CGPA to `11.0`, Attendance to `-5`, submit. | Browser/Javascript blocks submit, highlights form fields with error hints. |
| **TC-05** | Prediction | Run placement prediction for profile | Submit `/predict` with: CGPA `8.8`, Technical `9`, projects `3`, aptitude `85`. | Database inserts student/predictions; page loads gauge displaying high placement probability and recommendations. |
| **TC-06** | Admin Controls | Filter student listings | Login as `admin`, search for `Student_1`, filter placement to `Placed`. | Table renders only matching items. |
| **TC-07** | Admin Controls | Export records to CSV | Click "Export Filtered CSV" button in Admin Panel. | Downloads a CSV spreadsheet containing the exact matching row filters. |
| **TC-08** | Analytics | Inspect analytics indicators | Click "Analytics Hub" sidebar item as admin. | Charts (Status, Skills comparison, CGPA Brackets, Attributes) render correctly. |
| **TC-09** | Layout | Dark/Light mode switch | Click the floating toggle button in the navbar. | Page theme changes immediately; Chart.js backgrounds and grid ticks update color. |
