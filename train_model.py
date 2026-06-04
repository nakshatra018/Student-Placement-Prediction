import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
import joblib

# Ensure output directories exist
os.makedirs('models', exist_ok=True)

# Set random seed for reproducibility
np.random.seed(42)

def generate_dataset(num_samples=1000):
    """Generate a realistic dataset for student placement prediction."""
    print(f"Generating synthetic dataset with {num_samples} records...")
    
    # 1. Generate core features
    names = [f"Student_{i+1}" for i in range(num_samples)]
    ages = np.random.randint(20, 26, size=num_samples) # 20 to 25 years old
    genders = np.random.choice(['Male', 'Female'], size=num_samples, p=[0.55, 0.45])
    
    # CGPA: Beta distribution scaled to 5.0 - 10.0 (centered around 7.5)
    cgpa = np.random.beta(a=5, b=5, size=num_samples) * 5.0 + 5.0
    cgpa = np.round(cgpa, 2)
    
    # Attendance: Beta distribution scaled to 60.0 - 100.0 (centered around 82)
    attendance = np.random.beta(a=6, b=4, size=num_samples) * 40.0 + 60.0
    attendance = np.round(attendance, 1)
    
    # Projects: 0 to 5 (centered around 2)
    projects = np.random.poisson(lam=1.8, size=num_samples)
    projects = np.clip(projects, 0, 5)
    
    # Internships: 0 to 3 (centered around 0.8)
    internships = np.random.poisson(lam=0.7, size=num_samples)
    internships = np.clip(internships, 0, 3)
    
    # Ratings and scores
    communication = np.random.randint(1, 11, size=num_samples) # 1 to 10
    technical = np.random.randint(1, 11, size=num_samples)     # 1 to 10
    
    # Aptitude: 30 to 100 (centered around 68)
    aptitude = np.random.normal(loc=68, scale=12, size=num_samples)
    aptitude = np.clip(aptitude, 30, 100).astype(int)
    
    # 2. Probability of Placement formula
    # Convert features to normalized 0-1 ranges for weight multiplication
    cgpa_norm = (cgpa - 5.0) / 5.0
    tech_norm = (technical - 1.0) / 9.0
    apt_norm = (aptitude - 30.0) / 70.0
    proj_norm = np.minimum(projects / 3.0, 1.0)
    intern_norm = np.minimum(internships / 2.0, 1.0)
    att_norm = (attendance - 60.0) / 40.0
    comm_norm = (communication - 1.0) / 9.0
    
    # Calculate base probability with weights
    prob = (
        cgpa_norm * 0.35 +        # High importance
        tech_norm * 0.22 +        # High importance
        apt_norm * 0.15 +         # Medium importance
        intern_norm * 0.12 +      # Medium importance
        proj_norm * 0.08 +        # Low-medium importance
        att_norm * 0.04 +         # Low importance
        comm_norm * 0.04          # Low importance
    )
    
    # Add normal noise
    noise = np.random.normal(0, 0.07, size=num_samples)
    final_prob = prob + noise
    
    # Force within [0, 1] range
    final_prob = np.clip(final_prob, 0.0, 1.0)
    
    # Threshold for placement (let's say 0.52)
    placed = (final_prob >= 0.52).astype(int)
    
    # Build dataframe
    df = pd.DataFrame({
        'Name': names,
        'Age': ages,
        'Gender': genders,
        'CGPA': cgpa,
        'Attendance_Percentage': attendance,
        'Number_of_Projects': projects,
        'Number_of_Internships': internships,
        'Communication_Skill_Rating': communication,
        'Aptitude_Score': aptitude,
        'Technical_Skill_Rating': technical,
        'Placed': placed
    })
    
    # Save CSV
    df.to_csv('placement_dataset.csv', index=False)
    print("Dataset saved to 'placement_dataset.csv'")
    return df

def train_and_save_model(df):
    """Train a Random Forest Classifier and save it alongside the scaler."""
    print("Preparing data for training...")
    
    # Extract features (Name is excluded as it is not a feature)
    feature_cols = [
        'Age', 'Gender', 'CGPA', 'Attendance_Percentage', 
        'Number_of_Projects', 'Number_of_Internships', 
        'Communication_Skill_Rating', 'Aptitude_Score', 
        'Technical_Skill_Rating'
    ]
    
    X = df[feature_cols].copy()
    y = df['Placed']
    
    # Encode categorical features: Gender ('Female' -> 0, 'Male' -> 1)
    X['Gender'] = X['Gender'].map({'Female': 0, 'Male': 1})
    
    # Split into train and test sets (80% train, 20% test)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Initialize Random Forest Classifier
    rf_model = RandomForestClassifier(
        n_estimators=100, 
        max_depth=8, 
        min_samples_split=5, 
        random_state=42
    )
    
    # Fit the model
    print("Training Random Forest Classifier...")
    rf_model.fit(X_train_scaled, y_train)
    
    # Predictions
    y_pred = rf_model.predict(X_test_scaled)
    accuracy = accuracy_score(y_test, y_pred)
    
    print("\n--- Model Training Results ---")
    print(f"Model Accuracy: {accuracy * 100:.2f}%")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))
    
    # Save model files
    model_path = 'models/random_forest_model.joblib'
    scaler_path = 'models/scaler.joblib'
    
    joblib.dump(rf_model, model_path)
    joblib.dump(scaler, scaler_path)
    print(f"\nModel saved successfully to '{model_path}'")
    print(f"Scaler saved successfully to '{scaler_path}'")
    
if __name__ == "__main__":
    df = generate_dataset()
    train_and_save_model(df)
