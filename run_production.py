import os
from waitress import serve
from app import app

if __name__ == '__main__':
    # Default port 5000 or from environment variable
    port = int(os.environ.get('PORT', 5000))
    host = os.environ.get('HOST', '0.0.0.0')
    
    print("==========================================================")
    print(f"Deploying Student Placement Prediction System...")
    print(f"WSGI Server: Waitress (Production-grade, Multi-threaded)")
    print(f"Listening on: http://{host}:{port}")
    print("==========================================================")
    
    serve(app, host=host, port=port, threads=4)
