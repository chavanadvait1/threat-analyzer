import random
from datetime import datetime, timedelta

def generate_logs(num_logs=50):
    ips = ["192.168.1.105", "10.0.0.50", "172.16.2.100", "45.33.22.11", "203.0.113.42"]
    users = ["admin", "root", "www-data", "jsmith", "sysadmin"]
    
    benign_messages = [
        "User logged in successfully gracefully via SSH.",
        "User session timeout recorded.",
        "Daily backup process completed without errors.",
        "Database sync successful on port 5432.",
        "System configuration file /etc/nginx/nginx.conf updated by developer.",
        "Health check ping received from load balancer."
    ]
    
    malicious_messages = [
        "ALERT: Potential SQL injection detected from {ip}. Query string: SELECT * FROM users WHERE id = 1 OR 1=1;",
        "Authentication failed for user '{user}' from {ip} (5 attempts within 10 seconds)",
        "Suspicious PowerShell execution: encoded command detected running script bypass policy.",
        "Outbound connection blocked to known malware C2 domain: command.malware.example.com targeting port 443.",
        "Ransomware signature matched: WannaCry variant detected modifying files in C:\\Windows\\System32.",
        "Privilege escalation attempt: user '{user}' executing /bin/bash as root via CVE-2023-4911 exploit.",
        "Hash mismatch detected: 5d41402abc4b2a76b9719d911017c592 for critical system binary smss.exe"
    ]
    
    with open("sample_logs.txt", "w") as f:
        current_time = datetime.now() - timedelta(days=2) # Start logs from 2 days ago
        for i in range(num_logs):
            # Advance time by a random amount of seconds
            current_time += timedelta(seconds=random.randint(10, 600))
            time_str = current_time.strftime("[%Y-%m-%d %H:%M:%S]")
            
            # 25% chance of a malicious log appearing in our sample
            if random.random() < 0.25:
                msg = random.choice(malicious_messages).format(
                    ip=random.choice(ips),
                    user=random.choice(users)
                )
            else:
                msg = random.choice(benign_messages)
                
            f.write(f"{time_str} {msg}\n")
    
    print(f"Successfully generated {num_logs} realistic server logs inside 'sample_logs.txt'!")

if __name__ == "__main__":
    # Generate 30 lines of logs
    generate_logs(30)
