from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
import joblib

# Training data (expand this with more examples)
training_logs = [
    ("SQL injection detected from 192.168.1.100", "high"),
    ("Failed login attempt", "low"),
    ("Ransomware signature matched", "critical"),
    ("Unauthorized access attempt", "high"),
    ("Suspicious PowerShell execution as admin", "critical"),
    ("Network timeout", "low"),
    ("Brute force attack on SSH", "high"),
    ("Credential exfiltration detected", "critical"),
    ("System update installed", "low"),
    ("DDoS attack detected", "critical"),
    ("Memory corruption exploit attempt", "high"),
    ("Malware C2 communication", "critical"),
    ("Privilege escalation attempt", "high"),
    ("Unauthorized file modification", "high"),
    ("Data exfiltration in progress", "critical"),
]

# Create pipeline
pipeline = Pipeline([
    ('tfidf', TfidfVectorizer(max_features=100, lowercase=True)),
    ('classifier', RandomForestClassifier(n_estimators=50, random_state=42))
])

# Prepare data
X = [log for log, _ in training_logs]
y = [severity for _, severity in training_logs]

# Train
pipeline.fit(X, y)

# Save model
joblib.dump(pipeline, 'severity_model.pkl')
print("Model trained and saved as severity_model.pkl")

# Test predictions
test_logs = [
    "ransomware detected on system",
    "connection timeout error",
    "brute force attack ongoing"
]

for log in test_logs:
    pred = pipeline.predict([log])[0]
    prob = max(pipeline.predict_proba([log])[0])
    print(f"{log} -> {pred} ({prob:.2f})")
