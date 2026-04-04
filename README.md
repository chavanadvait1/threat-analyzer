# AI Cybersecurity Threat Analyzer

A free, production-ready AI-powered cybersecurity threat analysis system that combines **Software Engineering Project Management (SEPM)**, **Machine Learning (ML)**, and **Large Language Models (LLMs)** to automate the intake and processing of security alerts.

## 🌟 Features
- 🤖 **AI Threat Parsing**: Intelligent analysis of server logs to generate remediation strings using **Llama 3 (via Groq API)**.
- 🧠 **ML Severity Classification**: Automatic severity prediction and anomaly detection (Random Forest) to triage logs instantly.
- 📊 **Real-time Dashboard**: Glassmorphic, custom React UI for visualizing threats with analytical breakdown metrics.
- ⚙️ **Auto-Triage GitHub Tickets**: SEPM integration automatically drafts formatted, IoC-packed incident issues directly on GitHub for swift developer action.

## 🛠 Tech Stack
- **Backend:** Flask + Groq API (Llama 3) + Python Scikit-learn
- **Frontend:** React (CRA) + Recharts + Lucide Icons + Custom CSS
- **Database:** SQLite
- **Deployment:** Render (Backend) + Vercel/Netlify (Frontend)
- **SEPM:** GitHub Rest API for incident auto-generation

## 🚀 Local Development Setup

### Prerequisites
- Python 3.10+
- Node.js 18+
- [Groq API key (free)](https://console.groq.com)
- GitHub Personal Access Token (`repo` scope)

### 1. Backend Setup
```bash
cd backend
python -m venv venv

# On Windows:
.\venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

Create a `.env` file in the `/backend/` folder:
```env
GROQ_API_KEY=gsk_your_token_here
GITHUB_TOKEN=ghp_your_token_here
GITHUB_REPO=your_username/your_repo_name
```

Train the severity model and spin up the server:
```bash
python train_model.py
python app.py
```

### 2. Frontend Setup
In a new terminal window:
```bash
cd frontend
npm install
npm start
```
The glassmorphic metrics dashboard will start at `http://localhost:3000`.

## 💸 Cost Analysis
- **$0.00** — We leverage entirely completely free and open-source infrastructure including Llama 3 on Groq LPUs.

## 📜 License
MIT
