import os
import pandas as pd
from werkzeug.security import generate_password_hash
import joblib

import database

def seed():
    print("Seeding database with records from placement_dataset.csv...")
    database.init_db()
    
    # Check if we already have student records. If yes, skip seeding to avoid duplication.
    conn = database.get_db_connection()
    count = conn.execute("SELECT COUNT(*) FROM Students;").fetchone()[0]
    conn.close()
    
    if count > 0:
        print(f"Database already contains {count} student records. Skipping seeding.")
        return
        
    # Read the dataset
    if not os.path.exists('placement_dataset.csv'):
        print("placement_dataset.csv not found. Please run train_model.py first.")
        return
        
    df = pd.read_csv('placement_dataset.csv')
    
    # Load ML Model and Scaler
    model = joblib.load('models/random_forest_model.joblib')
    scaler = joblib.load('models/scaler.joblib')
    
    # Hash password for dummy users
    hashed_password = generate_password_hash("student123")
    
    # Let's seed 60 records
    seed_count = min(60, len(df))
    print(f"Seeding {seed_count} student records...")
    
    for i in range(seed_count):
        row = df.iloc[i]
        username = f"student_{i+1}"
        name = row['Name']
        age = int(row['Age'])
        gender = row['Gender']
        cgpa = float(row['CGPA'])
        attendance = float(row['Attendance_Percentage'])
        projects = int(row['Number_of_Projects'])
        internships = int(row['Number_of_Internships'])
        communication = int(row['Communication_Skill_Rating'])
        aptitude = int(row['Aptitude_Score'])
        technical = int(row['Technical_Skill_Rating'])
        
        # Create User
        user_id = database.create_user(username, hashed_password, 'student')
        if not user_id:
            # Username might exist (e.g. if we ran this partially)
            user = database.get_user_by_username(username)
            user_id = user['id']
            
        # Add Student record
        student_id = database.add_student_record(
            user_id, name, age, gender, cgpa, attendance, 
            projects, internships, communication, aptitude, technical
        )
        
        # Run ML Predict
        gender_encoded = 1 if gender == 'Male' else 0
        feature_df = pd.DataFrame([[
            age, gender_encoded, cgpa, attendance, 
            projects, internships, communication, aptitude, technical
        ]], columns=[
            'Age', 'Gender', 'CGPA', 'Attendance_Percentage', 
            'Number_of_Projects', 'Number_of_Internships', 
            'Communication_Skill_Rating', 'Aptitude_Score', 
            'Technical_Skill_Rating'
        ])
        
        scaled_features = scaler.transform(feature_df)
        prob = model.predict_proba(scaled_features)[0][1] * 100
        pred_result = int(model.predict(scaled_features)[0])
        
        # Recommendations
        recommendations = []
        if cgpa < 7.5:
            recommendations.append("Enhance your academic grades. Focus on maintaining/raising your CGPA above 7.5 to clear threshold recruitment filters.")
        if technical < 7:
            recommendations.append("Improve core programming concepts. Participate in bootcamps, code challenges, and obtain technical certifications.")
        if projects <= 1:
            recommendations.append("Build project portfolio. Work on at least 2-3 substantial projects to showcase your implementation skills on GitHub.")
        if internships == 0:
            recommendations.append("Apply for internships. Practical experience boosts profile rating and exposes you to real-world software practices.")
        if aptitude < 70:
            recommendations.append("Develop aptitude capability. Practice numerical reasoning, logical puzzles, and quantitative problem-solving tests.")
        if communication < 7:
            recommendations.append("Polish communication skills. Take part in mock interviews and focus on collaborative teamwork.")
        if attendance < 75:
            recommendations.append("Improve class attendance. Keep lecture attendance above 75% to meet academic and recruitment eligibility norms.")
            
        if not recommendations:
            recommendations.append("Your academic and skill ratings are highly competitive! Focus on advanced mockup interviews and revision of CS basics.")
            
        rec_string = "; ".join(recommendations)
        
        # Add Prediction record
        database.add_prediction_record(student_id, prob, pred_result, rec_string)
        
    print("Database seeding completed successfully.")

if __name__ == '__main__':
    seed()
