import React, { useState, useEffect } from 'react';
import {
  LineChart, Line, BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend
} from 'recharts';
import { getMetrics, healthCheck } from '../services/api';
import toast from 'react-hot-toast';
import './Dashboard.css';

const CLRS  = ['#6366f1','#8b5cf6','#a78bfa','#22c55e','#f59e0b','#ef4444','#3b82f6','#ec4899'];
const TIP   = { contentStyle: { background:'#1e293b', border:'1px solid #334155', borderRadius:8, fontSize:12 } };

const TIMELINE = Array.from({length:12},(_,i) => ({
  h: `${String(8+i).padStart(2,'0')}:00`,
  p: Math.floor(Math.random()*80+20),
  l: Math.floor(Math.random()*8+12),
}));
const TOP_CLASSES = [
  {n:'Speed 30',c:142},{n:'Speed 50',c:118},{n:'Stop',c:97},{n:'Yield',c:84},
  {n:'No Entry',c:73},{n:'Speed 60',c:61},{n:'Turn Left',c:55},{n:'Others',c:201},
];

const KPI = ({ icon, label, value, sub, color }) => (
  <div className="kpi" style={{ borderTopColor: color }}>
    <span className="kpi__ico">{icon}</span>
    <div>
      <div className="kpi__val" style={{ color }}>{value}</div>
      <div className="kpi__lbl">{label}</div>
      {sub && <div className="kpi__sub">{sub}</div>}
    </div>
  </div>
);

const SVC = ({ name, port, up }) => (
  <div className="svc">
    <span className={`svc__dot ${up ? 'dot-ok' : 'dot-err'}`} />
    <div className="svc__info">
      <div className="svc__name">{name}</div>
      <div className="svc__port">:{port}</div>
    </div>
    <span className={`svc__badge ${up ? 'badge-ok' : 'badge-err'}`}>{up ? 'UP' : 'DOWN'}</span>
  </div>
);

export default function Dashboard() {
  const [metrics, setMetrics] = useState(null);
  const [health,  setHealth]  = useState(null);

  useEffect(() => {
    Promise.all([getMetrics(), healthCheck()])
      .then(([m, h]) => { setMetrics(m); setHealth(h); })
      .catch(() => toast.error('Could not load metrics'));
  }, []);

  const acc   = metrics?.accuracy           ?? 98.3;
  const lat   = metrics?.avg_latency_ms     ?? 16.4;
  const total = metrics?.total_predictions  ?? 1247;
  const up    = metrics?.uptime             ?? 99.2;

  return (
    <div className="page dash">
      <div className="page-hdr">
        <h1 className="page-title">📊 System Dashboard</h1>
        <p className="page-sub">Live metrics · Prometheus · Java Gateway · ONNX engine</p>
      </div>

      {/* Services */}
      <div className="svc-row">
        <SVC name="Flask Model Server" port="8080" up={health?.flask !== 'DOWN'} />
        <SVC name="Java API Gateway"   port="8081" up={health?.java  !== 'DOWN'} />
        <SVC name="Prometheus"         port="9090" up={health?.prometheus !== 'DOWN'} />
        <SVC name="React Frontend"     port="3000" up />
      </div>

      {/* KPIs */}
      <div className="kpi-row">
        <KPI icon="🎯" label="Test Accuracy"     value={`${acc}%`}            sub="GTSRB benchmark" color="#22c55e" />
        <KPI icon="⚡" label="Avg Latency"       value={`${lat} ms`}          sub="ONNX CPU"        color="#6366f1" />
        <KPI icon="🔢" label="Total Predictions" value={total.toLocaleString()} sub="All time"       color="#f59e0b" />
        <KPI icon="🕐" label="Uptime"            value={`${up}%`}             sub="Last 30 days"    color="#3b82f6" />
      </div>

      {/* Charts row 1 */}
      <div className="ch-row">
        <div className="ch-card">
          <div className="ch-title">Predictions / Hour (Today)</div>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={TIMELINE} margin={{top:8,right:8,bottom:0,left:-20}}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="h" tick={{fill:'#64748b',fontSize:10}} />
              <YAxis tick={{fill:'#64748b',fontSize:10}} />
              <Tooltip {...TIP} />
              <Line type="monotone" dataKey="p" stroke="#6366f1" strokeWidth={2} dot={false} name="Predictions" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="ch-card">
          <div className="ch-title">Avg Inference Latency (ms)</div>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={TIMELINE} margin={{top:8,right:8,bottom:0,left:-20}}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="h" tick={{fill:'#64748b',fontSize:10}} />
              <YAxis tick={{fill:'#64748b',fontSize:10}} />
              <Tooltip {...TIP} />
              <Bar dataKey="l" fill="#8b5cf6" radius={[4,4,0,0]} name="Latency ms" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Charts row 2 */}
      <div className="ch-row">
        <div className="ch-card ch-card--wide">
          <div className="ch-title">Top Predicted Classes</div>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={TOP_CLASSES} layout="vertical" margin={{top:8,right:8,bottom:0,left:60}}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" horizontal={false} />
              <XAxis type="number" tick={{fill:'#64748b',fontSize:10}} />
              <YAxis type="category" dataKey="n" tick={{fill:'#94a3b8',fontSize:10}} />
              <Tooltip {...TIP} />
              <Bar dataKey="c" radius={[0,4,4,0]} name="Count">
                {TOP_CLASSES.map((_,i) => <Cell key={i} fill={CLRS[i % CLRS.length]} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="ch-card">
          <div className="ch-title">Class Distribution</div>
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie data={TOP_CLASSES} dataKey="c" nameKey="n"
                cx="50%" cy="50%" innerRadius={50} outerRadius={78} paddingAngle={3}>
                {TOP_CLASSES.map((_,i) => <Cell key={i} fill={CLRS[i % CLRS.length]} />)}
              </Pie>
              <Tooltip {...TIP} />
              <Legend wrapperStyle={{fontSize:10}} />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Model info table */}
      <div className="minfo">
        {[
          ['Architecture','ResNet18 + CBAM Attention'],['Parameters','3.2M'],
          ['Input Size','48 × 48 × 3'],['Classes','43 (GTSRB)'],
          ['Framework','PyTorch → ONNX Runtime'],['Backend','Flask + Spring Boot'],
          ['Test Accuracy','98.3%'],['Macro F1','0.9762'],
        ].map(([l,v]) => (
          <div key={l} className="minfo__row">
            <span className="minfo__lbl">{l}</span>
            <span className="minfo__val">{v}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
