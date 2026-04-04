import React, { useState, useEffect } from 'react';
import './App.css';
import MetricsDashboard from './components/MetricsDashboard';
import { ShieldAlert, Terminal, Lock, Globe, Hash, Clock, CheckCircle } from 'lucide-react';

function App() {
  const [threats, setThreats] = useState([]);
  const [metrics, setMetrics] = useState(null);
  const [logInput, setLogInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [severityFilter, setSeverityFilter] = useState('all');

  const API_URL = 'http://127.0.0.1:5000';

  useEffect(() => {
    fetchThreats();
    fetchMetrics();
  }, []);

  const fetchThreats = async () => {
    try {
      const response = await fetch(`${API_URL}/threats`);
      const data = await response.json();
      setThreats(data);
    } catch (error) {
      console.error('Error fetching threats:', error);
    }
  };

  const fetchMetrics = async () => {
    try {
      const response = await fetch(`${API_URL}/metrics`);
      const data = await response.json();
      setMetrics(data);
    } catch (error) {
      console.error('Error fetching metrics:', error);
    }
  };

  const handleAnalyzeWithGroq = async () => {
    if (!logInput.trim()) return;

    setLoading(true);
    try {
      const response = await fetch(`${API_URL}/analyze-with-groq`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ logs: logInput })
      });

      if (!response.ok) {
         throw new Error("Failed analysis, status: " + response.status);
      }

      await response.json();
      setLogInput('');
      fetchThreats();
      fetchMetrics();
    } catch (error) {
      console.error('Error analyzing logs:', error);
      alert('Error analyzing logs. Make sure backend is running and API key is valid.');
    } finally {
      setLoading(false);
    }
  };

  const handleCreateTicket = async (threatId) => {
    try {
      const response = await fetch(`${API_URL}/threats/${threatId}/create-ticket`, {
        method: 'POST'
      });
      const data = await response.json();
      if (response.ok) {
        alert(`GitHub issue created successfully!\nIssue ID: ${data.issue_id}\nURL: ${data.issue_url}`);
        fetchThreats();
      } else {
        alert(`Failed to create ticket: ${data.error}`);
      }
    } catch (error) {
      console.error('Error creating ticket:', error);
      alert('Failed to connect to backend for ticket creation.');
    }
  };

  const filtered = severityFilter === 'all' 
    ? threats 
    : threats.filter(t => t.severity === severityFilter);

  return (
    <div className="container">
      <h1><ShieldAlert size={40} style={{ verticalAlign: 'middle', marginRight: '10px' }} /> Cybersecurity Threat Analyzer</h1>

      {metrics && <MetricsDashboard metrics={metrics} />}

      <div className="glass-panel">
        <h2><Terminal size={20} style={{ verticalAlign: 'middle' }} /> Analyze Security Logs (Llama 3 Powered)</h2>
        <textarea
          value={logInput}
          onChange={(e) => setLogInput(e.target.value)}
          placeholder="Paste security logs here (syslog, access logs, IDS alerts)...&#10;We'll intelligently extract the threat and categorize it!"
          rows="6"
        />
        <button className="btn-ticket" style={{color: 'white', background: 'var(--accent)'}} onClick={handleAnalyzeWithGroq} disabled={loading || !logInput.trim()}>
          {loading ? 'Analyzing with Llama 3...' : 'Analyze Logs Securely'}
        </button>
      </div>

      <div className="glass-panel">
        <div className="threats-header">
          <h2>Detected Threats ({filtered.length})</h2>
          <div className="filter-buttons">
            {['all', 'critical', 'high', 'medium', 'low'].map(sev => (
              <button
                key={sev}
                className={`filter-btn ${severityFilter === sev ? 'active' : ''}`}
                onClick={() => setSeverityFilter(sev)}
              >
                {sev.toUpperCase()}
              </button>
            ))}
          </div>
        </div>

        {filtered.length === 0 ? (
          <p className="empty">No threats matched. Upload logs to get started.</p>
        ) : (
          <div className="threat-list">
            {filtered.map(threat => (
              <div
                key={threat.id}
                className={`threat-card ${threat.severity}`}
              >
                <div className="threat-header">
                  <h3 style={{ color: `var(--${threat.severity})` }}>
                    {threat.severity?.toUpperCase()} ALERT
                  </h3>
                  <span className="threat-id">[{threat.id}]</span>
                </div>
                
                <p className="threat-time"><Clock size={14} style={{ verticalAlign: 'middle', marginRight: '5px' }}/> {new Date(threat.created_at).toLocaleString()}</p>
                
                {threat.description && (
                  <p className="threat-desc">{threat.description}</p>
                )}

                {threat.iocs && Object.keys(threat.iocs).length > 0 && (
                  <div className="iocs">
                    <strong>Indicators of Compromise:</strong>
                    {threat.iocs.ips?.length > 0 && (
                      <div><Globe size={14} style={{ verticalAlign: 'middle'}}/> {threat.iocs.ips.join(', ')}</div>
                    )}
                    {threat.iocs.domains?.length > 0 && (
                      <div><Lock size={14} style={{ verticalAlign: 'middle'}}/> {threat.iocs.domains.join(', ')}</div>
                    )}
                    {threat.iocs.hashes?.length > 0 && (
                      <div><Hash size={14} style={{ verticalAlign: 'middle'}}/> {threat.iocs.hashes.join(', ')}</div>
                    )}
                  </div>
                )}
                
                <div className="threat-actions">
                  <button className="btn-ticket" onClick={() => handleCreateTicket(threat.id)}>Create GitHub Ticket</button>
                  <button className="btn-resolve"><CheckCircle size={18} style={{ marginRight: '5px' }}/> Resolve</button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
