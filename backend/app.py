from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import json
import re
from datetime import datetime
import os
from dotenv import load_dotenv
from groq import Groq
from github_integration import create_github_issue

load_dotenv()

app = Flask(__name__)
CORS(app)

# Note: Using ML severity model if trained, see train_model.py
try:
    import joblib
    severity_model = joblib.load('severity_model.pkl')
except ImportError:
    severity_model = None

try:
    from sklearn.ensemble import IsolationForest
    import numpy as np
    iso_forest = IsolationForest(contamination=0.1, random_state=42)
except ImportError:
    pass

def init_db():
    conn = sqlite3.connect('threats.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS threats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            log_text TEXT NOT NULL,
            severity TEXT,
            description TEXT,
            iocs TEXT,
            is_anomaly INTEGER DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            github_issue_id INTEGER,
            status TEXT DEFAULT 'open'
        )
    ''')
    conn.commit()
    conn.close()

init_db()

def extract_iocs(logs):
    iocs = {'ips': [], 'domains': [], 'hashes': [], 'urls': [], 'commands': []}
    
    # Simple regexes for IoCs
    ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
    iocs['ips'] = list(set(re.findall(ip_pattern, logs)))[:10]
    
    domain_pattern = r'(?:[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,6}'
    iocs['domains'] = list(set(re.findall(domain_pattern, logs)))[:10]
    
    command_keywords = ['cmd.exe', 'powershell', '/bin/bash', 'chmod', 'wget', 'curl']
    iocs['commands'] = [cmd for cmd in command_keywords if cmd in logs.lower()]
    
    return iocs

# Initialize Groq client
client = Groq(api_key=os.environ.get("GROQ_API_KEY")) if os.environ.get("GROQ_API_KEY") else None

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})

@app.route('/analyze-with-groq', methods=['POST'])
def analyze():
    data = request.json
    logs = data.get('logs', '')
    if not logs:
        return jsonify({'error': 'No logs provided'}), 400

    if not client:
        return jsonify({'error': 'Groq API key not configured'}), 500

    try:
        # Advanced analysis using Groq API
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are a cybersecurity expert analyzing raw security logs."
                },
                {
                    "role": "user",
                    "content": f"""Analyze this security log and provide:
1. **Threat Description**: What happened in 2-3 sentences
2. **Severity**: critical/high/medium/low (one word only)
3. **Indicators of Compromise (IoCs)**: List all IPs, domains, hashes, URLs
4. **Attack Type**: (e.g., SQL injection, ransomware, brute force)
5. **Recommended Actions**: 3-4 remediation steps

Security Log:
{logs}

Format your response exactly as:
THREAT DESCRIPTION: [text]
SEVERITY: [critical/high/medium/low]
IOCS: [comma-separated list]
ATTACK TYPE: [type]
REMEDIATION: [numbered list]
"""
                }
            ],
            model="llama-3.1-8b-instant", 
            temperature=0.2,
            max_tokens=1000,
        )
        response_text = chat_completion.choices[0].message.content
        
        # Parse logic
        parsed_data = parse_groq_response(response_text)
        
        # Combine extracted IOCs from groq and regex
        iocs = extract_iocs(logs)
        
        # ML severity overrides
        final_severity = parsed_data.get('severity', 'medium')
        if severity_model is not None:
             final_severity = severity_model.predict([logs])[0]

        # Store in db
        conn = sqlite3.connect('threats.db')
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO threats (log_text, severity, description, iocs) 
               VALUES (?, ?, ?, ?)''',
            (logs, final_severity, parsed_data.get('description', ''), json.dumps(iocs))
        )
        conn.commit()
        threat_id = cursor.lastrowid
        conn.close()

        return jsonify({
            'threat_id': threat_id,
            'severity': final_severity,
            'description': parsed_data.get('description', ''),
            'iocs': iocs,
            'attack_type': parsed_data.get('attack_type', 'Unknown'),
            'remediation': parsed_data.get('remediation', [])
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

def parse_groq_response(response_text):
    result = {
        'description': '',
        'severity': 'medium',
        'attack_type': 'Unknown',
        'remediation': []
    }
    
    lines = response_text.split('\n')
    current_section = None
    
    for line in lines:
        if 'THREAT DESCRIPTION:' in line:
            result['description'] = line.split('THREAT DESCRIPTION:')[1].strip()
        elif 'SEVERITY:' in line:
            sev = line.split('SEVERITY:')[1].strip().lower()
            if sev in ['critical', 'high', 'medium', 'low']:
                result['severity'] = sev
        elif 'ATTACK TYPE:' in line:
            result['attack_type'] = line.split('ATTACK TYPE:')[1].strip()
        elif 'REMEDIATION:' in line:
            current_section = 'remediation'
        elif current_section == 'remediation' and line.strip():
            result['remediation'].append(line.strip())
            
    return result

@app.route('/threats', methods=['GET'])
def get_threats():
    conn = sqlite3.connect('threats.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, severity, description, iocs, created_at, status FROM threats ORDER BY created_at DESC')
    rows = cursor.fetchall()
    conn.close()
    
    threats = []
    for row in rows:
        threats.append({
            'id': row[0],
            'severity': row[1],
            'description': row[2],
            'iocs': json.loads(row[3]) if row[3] else {},
            'created_at': row[4],
            'status': row[5]
        })
    return jsonify(threats)

@app.route('/metrics', methods=['GET'])
def get_metrics():
    conn = sqlite3.connect('threats.db')
    cursor = conn.cursor()
    
    # Count by severity
    cursor.execute('SELECT severity, COUNT(*) FROM threats GROUP BY severity')
    severity_dist = dict(cursor.fetchall())
    
    # Total threats
    cursor.execute('SELECT COUNT(*) FROM threats')
    total = cursor.fetchone()[0]
    
    # Critical threats
    cursor.execute('SELECT COUNT(*) FROM threats WHERE severity = "critical"')
    critical = cursor.fetchone()[0]
    
    # Resolved
    cursor.execute('SELECT COUNT(*) FROM threats WHERE status = "resolved"')
    resolved = cursor.fetchone()[0]
    
    conn.close()
    
    return jsonify({
        'total_threats': total,
        'critical_threats': critical,
        'resolved_threats': resolved,
        'severity_distribution': severity_dist
    })

@app.route('/threats/<int:threat_id>/create-ticket', methods=['POST'])
def create_ticket(threat_id):
    conn = sqlite3.connect('threats.db')
    cursor = conn.cursor()
    cursor.execute('SELECT severity, description, iocs FROM threats WHERE id = ?', (threat_id,))
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        return jsonify({'error': 'Threat not found'}), 404
        
    severity, description, iocs_json = row
    iocs = json.loads(iocs_json) if iocs_json else {}
    
    issue_data = create_github_issue(threat_id, severity, description, iocs)
    
    if issue_data:
        cursor.execute(
            'UPDATE threats SET github_issue_id = ? WHERE id = ?',
            (issue_data['issue_id'], threat_id)
        )
        conn.commit()
        conn.close()
        return jsonify({
            'success': True,
            'issue_id': issue_data['issue_id'],
            'issue_url': issue_data['issue_url']
        })
    else:
        conn.close()
        return jsonify({'error': 'Failed to create GitHub issue.'}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
