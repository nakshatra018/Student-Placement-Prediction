import urllib.request
import urllib.parse
import sys

import time

BASE_URL = 'http://127.0.0.1:5000'

def run_tests():
    print("Starting integration tests on Student Placement Prediction System server...")
    
    # Generate unique username using timestamp to prevent database collision
    unique_username = f"test_student_{int(time.time())}"
    print(f"Using unique student username for tests: {unique_username}")
    
    # Configure opener with cookie support to persist logins
    cookie_processor = urllib.request.HTTPCookieProcessor()
    opener = urllib.request.build_opener(cookie_processor)
    urllib.request.install_opener(opener)
    
    errors = 0
    
    # Test 1: Redirect to login
    print("\n[Test 1] Testing index route redirection to login...")
    try:
        resp = urllib.request.urlopen(f"{BASE_URL}/")
        final_url = resp.geturl()
        content = resp.read().decode('utf-8')
        if "/login" in final_url and "Login" in content:
            print("  -> Success: Index correctly redirects to Login page.")
        else:
            print("  -> Failure: Index did not redirect to Login.")
            errors += 1
    except Exception as e:
        print(f"  -> Error: {e}")
        errors += 1

    # Test 2: Register a new student user
    print("\n[Test 2] Testing User Registration...")
    try:
        data = urllib.parse.urlencode({
            'username': unique_username,
            'password': 'password123',
            'role': 'student'
        }).encode('utf-8')
        
        resp = urllib.request.urlopen(f"{BASE_URL}/register", data=data)
        content = resp.read().decode('utf-8')
        
        # Flask redirects /register to /login on success
        if "/login" in resp.geturl() and "Registration successful" in content:
            print("  -> Success: Student user registered successfully.")
        else:
            print("  -> Failure: Registration did not result in redirect/success message.")
            errors += 1
    except Exception as e:
        print(f"  -> Error: {e}")
        errors += 1

    # Test 3: Log in as the registered student
    print("\n[Test 3] Testing Student Login...")
    try:
        data = urllib.parse.urlencode({
            'username': unique_username,
            'password': 'password123'
        }).encode('utf-8')
        
        resp = urllib.request.urlopen(f"{BASE_URL}/login", data=data)
        content = resp.read().decode('utf-8')
        
        if "/dashboard" in resp.geturl() and "Dashboard" in content:
            print("  -> Success: Student logged in and redirected to Dashboard.")
        else:
            print("  -> Failure: Login failed or redirected to wrong page.")
            errors += 1
    except Exception as e:
        print(f"  -> Error: {e}")
        errors += 1

    # Test 4: Submit the Student Placement Form (Prediction Engine run)
    print("\n[Test 4] Testing Placement Prediction Form Submission...")
    try:
        data = urllib.parse.urlencode({
            'name': 'Test Integration Student',
            'age': 22,
            'gender': 'Male',
            'cgpa': 8.75,
            'attendance': 92.5,
            'projects': 3,
            'internships': 1,
            'communication': 8,
            'aptitude': 85,
            'technical': 9
        }).encode('utf-8')
        
        resp = urllib.request.urlopen(f"{BASE_URL}/predict/run", data=data)
        content = resp.read().decode('utf-8')
        
        if "Placement analysis completed successfully!" in content and "Likely Placed" in content:
            print("  -> Success: Prediction submitted. Model output results: Likely Placed.")
        elif "Placement analysis completed successfully!" in content:
            print("  -> Success: Prediction submitted. Model output run successfully.")
        else:
            print("  -> Failure: Prediction submission output message not found.")
            errors += 1
    except Exception as e:
        print(f"  -> Error: {e}")
        errors += 1

    # Test 5: Verify Student Dashboard updates with history
    print("\n[Test 5] Verify Student Dashboard has prediction history...")
    try:
        resp = urllib.request.urlopen(f"{BASE_URL}/dashboard")
        content = resp.read().decode('utf-8')
        if "8.75" in content and "9/10" in content:
            print("  -> Success: Dashboard correctly lists the student's prediction history row.")
        else:
            print("  -> Failure: Dashboard list does not display the test record (CGPA 8.75 or Tech 9/10).")
            errors += 1
    except Exception as e:
        print(f"  -> Error: {e}")
        errors += 1

    # Test 6: Log out and check access to dashboard
    print("\n[Test 6] Testing Session Logout...")
    try:
        resp = urllib.request.urlopen(f"{BASE_URL}/logout")
        content = resp.read().decode('utf-8')
        if "/login" in resp.geturl():
            print("  -> Success: Logged out and redirected.")
            
            # Confirm dashboard is now blocked and redirects back to login
            try:
                resp_dash = urllib.request.urlopen(f"{BASE_URL}/dashboard")
                final_url = resp_dash.geturl()
                if "/login" in final_url:
                    print("  -> Success: Access to dashboard was blocked and redirected to login.")
                else:
                    print("  -> Failure: Access to dashboard was not redirected to login.")
                    errors += 1
            except Exception as e:
                print(f"  -> Success: Blocked with exception: {e}")
        else:
            print("  -> Failure: Logout did not redirect to login.")
            errors += 1
    except Exception as e:
        print(f"  -> Error: {e}")
        errors += 1

    # Test 7: Log in as Administrator
    print("\n[Test 7] Testing Admin Login...")
    try:
        data = urllib.parse.urlencode({
            'username': 'admin',
            'password': 'admin123'
        }).encode('utf-8')
        
        resp = urllib.request.urlopen(f"{BASE_URL}/login", data=data)
        content = resp.read().decode('utf-8')
        
        if "/admin" in resp.geturl() and "Admin Console" in content:
            print("  -> Success: Admin logged in and redirected to Admin Console.")
        else:
            print("  -> Failure: Admin login failed.")
            errors += 1
    except Exception as e:
        print(f"  -> Error: {e}")
        errors += 1

    # Test 8: Access Analytics Hub
    print("\n[Test 8] Testing Analytics Hub view...")
    try:
        resp = urllib.request.urlopen(f"{BASE_URL}/admin/analytics")
        content = resp.read().decode('utf-8')
        if "System Analytics Hub" in content and "placementPieChart" in content:
            print("  -> Success: Analytics Hub loaded successfully with ChartJS canvas objects.")
        else:
            print("  -> Failure: Analytics dashboard content not verified.")
            errors += 1
    except Exception as e:
        print(f"  -> Error: {e}")
        errors += 1

    # Test 9: Export CSV Data
    print("\n[Test 9] Testing CSV Export route...")
    try:
        resp = urllib.request.urlopen(f"{BASE_URL}/admin/export_csv")
        content = resp.read().decode('utf-8')
        headers = resp.info()
        content_disposition = headers.get('Content-Disposition', '')
        
        if "attachment" in content_disposition and "Student ID" in content and "Test Integration Student" in content:
            print("  -> Success: CSV file generated and downloaded correctly. Row contains our test student.")
        else:
            print("  -> Failure: CSV headers or content mismatches.")
            errors += 1
    except Exception as e:
        print(f"  -> Error: {e}")
        errors += 1

    # Print summary
    print("\n=================================")
    print(f"Testing Finished. Total Errors: {errors}")
    print("=================================")
    
    if errors == 0:
        print("SYSTEM VERIFICATION SUCCESSFUL: All endpoints, ML prediction, session authentication, and database operations are working properly!")
        sys.exit(0)
    else:
        print("SYSTEM VERIFICATION FAILED: Review the failures above.")
        sys.exit(1)

if __name__ == '__main__':
    run_tests()
