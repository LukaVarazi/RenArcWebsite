from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from submissions import SubmissionHandler
import os

app = Flask(__name__)
CORS(app)  # Enable CORS

# Configuration - UPLOAD_FOLDER is now in the same directory as app.py
UPLOAD_FOLDER = './job-submissions'
EMAIL_CONFIG = {
    'SMTP_SERVER': 'smtp.gmail.com',
    'SMTP_PORT': 587,
    'EMAIL_ADDRESS': 'your_email@gmail.com',  # ← CHANGE THIS
    'EMAIL_PASSWORD': 'your_app_password',    # ← CHANGE THIS
}

# Initialize handler
submission_handler = SubmissionHandler(UPLOAD_FOLDER, EMAIL_CONFIG)

@app.route('/api/submit-application', methods=['POST'])
def submit_application():
    try:
        data = request.get_json()
        success, message = submission_handler.process_submission(data, "job")
        return jsonify({'success': success, 'message': message})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/submit-service-inquiry', methods=['POST'])
def submit_service_inquiry():
    try:
        data = request.get_json()
        success, message = submission_handler.process_submission(data, "service")
        return jsonify({'success': success, 'message': message})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500