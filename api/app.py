from flask import Flask, jsonify, request
import time
import random
import os
import jwt
from datetime import datetime, timedelta

app = Flask(__name__)

# Dummy secret key for JWT
SECRET_KEY = "your-super-secret-key"

@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'service': 'api'})

@app.route('/api/data')
def get_data():
    try:
        # Simulate database call
        time.sleep(random.uniform(0.1, 0.3))
        return jsonify({'data': 'sample data', 'timestamp': time.time()})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Added for Part 4 Security Tests
@app.route('/api/secure-data')
def get_secure_data():
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"error": "Authorization header missing or malformed"}), 401
    
    token = auth_header.split(" ")[1]

    if token == "expired":
         return jsonify({"error": "Token has expired"}), 401
    
    try:
        # A real app would validate the JWT token properly
        # jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        if token != "valid-token": # Simplified check
            raise jwt.InvalidTokenError
        return jsonify({"secure_data": "this is protected data"})
    except jwt.ExpiredSignatureError:
        return jsonify({"error": "Token has expired"}), 401
    except jwt.InvalidTokenError:
        return jsonify({"error": "Invalid token"}), 401


# Added for Part 4 Security Tests
@app.route('/api/debug')
def debug_endpoint():
    scenario = request.args.get('scenario')
    if scenario == "database_down":
        return jsonify({
            "error": "Connection to database failed",
            "internal_config": "db_connection_string=postgresql://user:password@host:5432/db"
        }), 500
    elif scenario == "high_cpu_load":
        # In a real test, this would trigger high CPU, here we just return an error
         return jsonify({"error": "High CPU detected, process killed"}), 503
    else:
        return jsonify({"message": f"Simulating {scenario}", "details": "No sensitive data exposed."})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)