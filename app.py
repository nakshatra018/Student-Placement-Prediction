import os
import io
import csv
from flask import Flask, render_template, request, redirect, url_for, flash, session, Response
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import joblib
import pandas as pd
import numpy as np

import database

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'student_placement_prediction_system_secret_key_2026')

# Initialize SQLite tables on startup
database.init_db()

# Load Machine Learning Model and Scaler
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'models', 'random_forest_model.joblib')
SCALER_PATH = os.path.join(os.path.dirname(__file__), 'models', 'scaler.joblib')

try:
    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
    print("Machine learning model and scaler loaded successfully.")
except Exception as e:
    print(f"Error loading machine learning model or scaler: {e}")
    print("Please ensure train_model.py has been run and models directory is populated.")

# --- Authentication Decorators ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please login to access this page.", "warning")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please login to access this page.", "warning")
            return redirect(url_for('login'))
        if session.get('role') != 'admin':
            flash("Access denied. Administrator privileges required.", "error")
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# --- Routes ---

# Home / Index Redirect
@app.route('/')
def index():
    if 'user_id' in session:
        if session.get('role') == 'admin':
            return redirect(url_for('admin_panel'))
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

# Registration Route
@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        role = request.form.get('role', 'student').strip()
        
        if not username or not password:
            flash("Username and password are required.", "error")
            return render_template('register.html')
            
        # Check if user already exists
        existing_user = database.get_user_by_username(username)
        if existing_user:
            flash("Username already exists. Please choose another one.", "error")
            return render_template('register.html')
            
        # Hash password and save user
        hashed_password = generate_password_hash(password)
        user_id = database.create_user(username, hashed_password, role)
        
        if user_id:
            flash("Registration successful. Please login.", "success")
            return redirect(url_for('login'))
        else:
            flash("An error occurred during registration. Please try again.", "error")
            
    return render_template('register.html')

# Login Route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        if not username or not password:
            flash("Username and password are required.", "error")
            return render_template('login.html')
            
        user = database.get_user_by_username(username)
        if user and check_password_hash(user['password'], password):
            # Establish session credentials
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash(f"Welcome back, {username}!", "success")
            
            if user['role'] == 'admin':
                return redirect(url_for('admin_panel'))
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid username or password.", "error")
            
    return render_template('login.html')

# Logout Route
@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))

# Student Dashboard
@app.route('/dashboard')
@login_required
def dashboard():
    if session.get('role') == 'admin':
        return redirect(url_for('admin_panel'))
        
    # Retrieve user's previous testing entries
    history = database.get_prediction_history_by_user_id(session['user_id'])
    return render_template('dashboard.html', history=history)

# Student Form for Prediction
@app.route('/predict', methods=['GET'])
@login_required
def prediction_form():
    if session.get('role') == 'admin':
        return redirect(url_for('admin_panel'))
    return render_template('predict.html')

# Run ML Prediction
@app.route('/predict/run', methods=['POST'])
@login_required
def run_prediction():
    if session.get('role') == 'admin':
        return redirect(url_for('admin_panel'))
        
    # Get form inputs
    name = request.form.get('name', '').strip()
    age = int(request.form.get('age', 21))
    gender = request.form.get('gender', 'Male').strip()
    cgpa = float(request.form.get('cgpa', 0.0))
    attendance = float(request.form.get('attendance', 0.0))
    projects = int(request.form.get('projects', 0))
    internships = int(request.form.get('internships', 0))
    communication = int(request.form.get('communication', 5))
    aptitude = int(request.form.get('aptitude', 50))
    technical = int(request.form.get('technical', 5))
    
    # Save input values for rendering on form error/re-fill
    inputs = {
        'name': name,
        'age': age,
        'gender': gender,
        'cgpa': cgpa,
        'attendance': attendance,
        'projects': projects,
        'internships': internships,
        'communication': communication,
        'aptitude': aptitude,
        'technical': technical
    }
    
    # Validate inputs
    if not name or cgpa < 0.0 or cgpa > 10.0 or attendance < 0.0 or attendance > 100.0 or \
       communication < 1 or communication > 10 or technical < 1 or technical > 10 or \
       aptitude < 0 or aptitude > 100 or projects < 0 or internships < 0:
        flash("Invalid input values. Please review parameters and resubmit.", "error")
        return render_template('predict.html', inputs=inputs)
        
    try:
        # Preprocess features for classification
        gender_encoded = 1 if gender == 'Male' else 0
        
        # Prepare 2D dataframe for scaling (matching train_model.py features order)
        # Order: ['Age', 'Gender', 'CGPA', 'Attendance_Percentage', 'Number_of_Projects', 'Number_of_Internships', 'Communication_Skill_Rating', 'Aptitude_Score', 'Technical_Skill_Rating']
        feature_df = pd.DataFrame([[
            age, gender_encoded, cgpa, attendance, 
            projects, internships, communication, aptitude, technical
        ]], columns=[
            'Age', 'Gender', 'CGPA', 'Attendance_Percentage', 
            'Number_of_Projects', 'Number_of_Internships', 
            'Communication_Skill_Rating', 'Aptitude_Score', 
            'Technical_Skill_Rating'
        ])
        
        # Scale parameters
        scaled_features = scaler.transform(feature_df)
        
        # Predict probability and target outcome
        prob = model.predict_proba(scaled_features)[0][1] * 100 # Likelihood of class 1 (Placed)
        pred_result = int(model.predict(scaled_features)[0])   # 1 or 0
        
        # Generate targeted career improvements
        recommendations = []
        if cgpa < 7.5:
            recommendations.append("Enhance your academic grades. Focus on maintaining/raising your CGPA above 7.5 to clear threshold recruitment filters.")
        if technical < 7:
            recommendations.append("Improve core programming concepts. Participate in bootcamps, code challenges (e.g. LeetCode), and obtain technical certifications.")
        if projects <= 1:
            recommendations.append("Build project portfolio. Work on at least 2-3 substantial projects to showcase your implementation skills on GitHub.")
        if internships == 0:
            recommendations.append("Apply for internships. Practical experience greatly boosts profile rating and exposes you to real-world software practices.")
        if aptitude < 70:
            recommendations.append("Develop aptitude capability. Practice numerical reasoning, logical puzzles, and quantitative problem-solving tests.")
        if communication < 7:
            recommendations.append("Polish communication skills. Take part in mock interviews, presentation sessions, and focus on collaborative teamwork.")
        if attendance < 75:
            recommendations.append("Improve class attendance. Try to keep lecture attendance above 75% to meet academic and recruitment eligibility norms.")
            
        # Standard fallback if all indicators look positive
        if not recommendations:
            recommendations.append("Your academic and skill ratings are highly competitive! Focus on advanced mockup interviews, system design drills, and revision of CS basics.")
            
        # Store records in database
        student_id = database.add_student_record(
            session['user_id'], name, age, gender, cgpa, attendance,
            projects, internships, communication, aptitude, technical
        )
        
        rec_string = "; ".join(recommendations)
        database.add_prediction_record(student_id, prob, pred_result, rec_string)
        
        flash("Placement analysis completed successfully!", "success")
        
        prediction_output = {
            'probability': prob,
            'result': pred_result,
            'recommendations': recommendations
        }
        return render_template('predict.html', prediction=prediction_output, inputs=inputs)
        
    except Exception as e:
        flash(f"Error executing prediction: {e}", "error")
        return render_template('predict.html', inputs=inputs)

# Admin Panel: List Student Records
@app.route('/admin')
@admin_required
def admin_panel():
    search_query = request.args.get('search', '').strip()
    gender_filter = request.args.get('gender', '').strip()
    placement_filter = request.args.get('placement', '').strip()
    
    # Retrieve matching records
    records = database.get_all_records(
        search_query=search_query,
        gender_filter=gender_filter if gender_filter else None,
        placement_filter=placement_filter if placement_filter != '' else None
    )
    
    return render_template(
        'admin.html',
        records=records,
        search_query=search_query,
        gender_filter=gender_filter,
        placement_filter=placement_filter
    )

# Admin Panel: Delete Student Record
@app.route('/admin/delete/<int:student_id>', methods=['POST'])
@admin_required
def delete_student(student_id):
    success = database.delete_student_record(student_id)
    if success:
        flash("Student profile and matching predictions deleted successfully.", "success")
    else:
        flash("Failed to delete student record. Record might not exist.", "error")
    return redirect(url_for('admin_panel'))

# Admin Panel: Export to CSV
@app.route('/admin/export_csv')
@admin_required
def export_csv():
    search_query = request.args.get('search', '').strip()
    gender_filter = request.args.get('gender', '').strip()
    placement_filter = request.args.get('placement', '').strip()
    
    # Retrieve matching records
    records = database.get_all_records(
        search_query=search_query,
        gender_filter=gender_filter if gender_filter else None,
        placement_filter=placement_filter if placement_filter != '' else None
    )
    
    # Generate CSV stream
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write CSV Header
    writer.writerow([
        'Student ID', 'Student Name', 'Age', 'Gender', 'CGPA', 
        'Attendance %', 'Projects Count', 'Internships Count', 
        'Communication Rating', 'Aptitude Score', 'Technical Rating', 
        'Placement Probability %', 'Placement Status', 'Test Created At'
    ])
    
    # Write rows
    for row in records:
        status_str = 'Placed' if row['prediction_result'] == 1 else 'Not Placed'
        writer.writerow([
            row['student_id'],
            row['name'],
            row['age'],
            row['gender'],
            row['cgpa'],
            row['attendance'],
            row['projects'],
            row['internships'],
            row['communication'],
            row['aptitude'],
            row['technical'],
            f"{row['placed_probability']:.1f}",
            status_str,
            row['created_at']
        ])
    
    # Reset CSV buffer position
    output.seek(0)
    
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-disposition": "attachment; filename=placement_prediction_report.csv"}
    )

# Admin Panel: System Analytics
@app.route('/admin/analytics')
@admin_required
def analytics_dashboard():
    # Fetch aggregates from database
    metrics = database.get_analytics_metrics()
    return render_template('analytics.html', metrics=metrics)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
