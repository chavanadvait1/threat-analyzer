import React from 'react';
import { BarChart, Bar, XAxis, Tooltip, ResponsiveContainer } from 'recharts';

export default function MetricsDashboard({ metrics }) {
  if (!metrics) return null;

  const chartData = [
    { name: 'Critical', count: metrics.severity_distribution.critical || 0 },
    { name: 'High', count: metrics.severity_distribution.high || 0 },
    { name: 'Medium', count: metrics.severity_distribution.medium || 0 },
    { name: 'Low', count: metrics.severity_distribution.low || 0 }
  ];

  return (
    <div className="metrics-row">
      <div className="metric-card">
        <div className="metric-value" style={{ color: '#60a5fa' }}>{metrics.total_threats || 0}</div>
        <div className="metric-label">Total Threats Detected</div>
      </div>
      
      <div className="metric-card critical">
        <div className="metric-value" style={{ color: 'var(--critical)' }}>{metrics.critical_threats || 0}</div>
        <div className="metric-label">Critical Alerts</div>
      </div>

      <div className="metric-card resolved">
        <div className="metric-value" style={{ color: 'var(--low)' }}>{metrics.resolved_threats || 0}</div>
        <div className="metric-label">Threats Resolved</div>
      </div>

      <div className="metric-card" style={{ padding: '1rem', display: 'flex', flexDirection: 'column' }}>
        <div className="metric-label" style={{ marginBottom: '0.5rem' }}>Severity Distribution</div>
        <div style={{ flex: 1, minHeight: '80px', width: '100%' }}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData}>
              <XAxis dataKey="name" tick={{fill: '#94a3b8', fontSize: 12}} axisLine={false} tickLine={false} />
              <Tooltip 
                cursor={{fill: 'rgba(255,255,255,0.05)'}}
                contentStyle={{ backgroundColor: '#1e293b', border: 'none', borderRadius: '8px' }}
              />
              <Bar dataKey="count" fill="#3b82f6" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
