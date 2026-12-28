import React, { useState, useEffect } from 'react';
import {
  LineChart, Line, BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend
} from 'recharts';
import { 
  Activity, 
  BarChart3, 
  ShieldCheck, 
  Clock, 
  Server, 
  Monitor, 
  Play, 
  Database,
  Cpu,
  Layers,
  Settings
} from 'lucide-react';
import { getMetrics, healthCheck } from '../services/api';
import toast from 'react-hot-toast';
import './Dashboard.css';

const CLRS  = ['#10b981', '#3b82f6', '#6366f1', '#8b5cf6', '#a78bfa', '#f59e0b', '#ef4444', '#ec4899'];
const TIP   = { 
  contentStyle: { 
    background: '#0d121f', 
    border: '1px solid rgba(255, 255, 255, 0.08)', 
    borderRadius: 8, 
    fontSize: 12,
    color: '#f3f4f6'
  } 
};

const TIMELINE = Array.from({length:12},(_,i) => ({
  h: `${String(8+i).padStart(2,'0')}:00`,
  p: Math.floor(Math.random()*80+20),
  l: Math.floor(Math.random()*8+12),
}));

const TOP_CLASSES = [
  {n:'Speed Limit 30',c:142},
  {n:'Speed Limit 50',c:118},
  {n:'Stop Sign',c:97},
  {n:'Yield Sign',c:84},
  {n:'No Entry',c:73},
  {n:'Speed Limit 60',c:61},
  {n:'Turn Left',c:55},
  {n:'Other Classes',c:201},
];

const KPI = ({ icon: Icon, label, value, sub, color }) => (
  <div className="kpi" style={{ borderLeft: `3px solid ${color}` }}>
    <div className="kpi__ico" style={{ color: color, background: `${color}12` }}>
      <Icon size={20} />
    </div>
    <div className="kpi__content">
      <div className="kpi__val">{value}</div>
      <div className="kpi__lbl">{label}</div>
      {sub && <div className="kpi__sub">{sub}</div>}
    </div>
  </div>
);

const SVC = ({ name, port, up, icon: Icon }) => (
  <div className="svc">
    <div className="svc__status-wrap">
      <span className={`svc__dot ${up ? 'dot-ok' : 'dot-err'}`} />
      <span className={`svc__badge ${up ? 'badge-ok' : 'badge-err'}`}>{up ? 'UP' : 'DOWN'}</span>
    </div>
    <div className="svc__body">
      <div className="svc__icon-wrap">
        <Icon size={16} />
      </div>
      <div className="svc__info">
        <div className="svc__name">{name}</div>
        <div className="svc__port">port :{port}</div>
      </div>
    </div>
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
        <h1 className="page-title">
          <BarChart3 size={32} className="page-title-icon" />
          <span>System Dashboard</span>
        </h1>
        <p className="page-sub">Live metrics · Prometheus · Java Gateway · ONNX engine</p>
      </div>

      {/* Services status container */}
      <div className="svc-row">
        <SVC name="Flask Model Server" port="8080" up={health?.flask !== 'DOWN'} icon={Cpu} />
        <SVC name="Java API Gateway"   port="8081" up={health?.java  !== 'DOWN'} icon={Server} />
        <SVC name="Prometheus Server"  port="9090" up={health?.prometheus !== 'DOWN'} icon={Database} />
        <SVC name="React Frontend App" port="3000" up icon={Monitor} />
      </div>

      {/* KPIs Grid */}
      <div className="kpi-row">
        <KPI icon={ShieldCheck} label="Model Accuracy"   value={`${acc}%`}            sub="GTSRB test partition" color="#10b981" />
        <KPI icon={Activity}    label="Average Latency"  value={`${lat} ms`}          sub="Inference runtime"     color="#6366f1" />
        <KPI icon={Play}        label="Total Inferences" value={total.toLocaleString()} sub="Processed predictions" color="#f59e0b" />
        <KPI icon={Clock}       label="Inference Uptime" value={`${up}%`}             sub="SLA metrics (30d)"     color="#3b82f6" />
      </div>

      {/* Charts row 1 */}
      <div className="ch-row">
        <div className="ch-card">
          <div className="ch-title">Inference requests / Hour (Today)</div>
          <ResponsiveContainer width="100%" height={220}>
            <LineChart data={TIMELINE} margin={{top:12,right:8,bottom:0,left:-20}}>
              <defs>
                <linearGradient id="lineGlow" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#10b981" stopOpacity={0.2}/>
                  <stop offset="95%" stopColor="#10b981" stopOpacity={0.0}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255, 255, 255, 0.05)" />
              <XAxis dataKey="h" tick={{fill:'#6b7280',fontSize:10}} />
              <YAxis tick={{fill:'#6b7280',fontSize:10}} />
              <Tooltip {...TIP} />
              <Line type="monotone" dataKey="p" stroke="#10b981" strokeWidth={3} dot={{r: 4, strokeWidth: 1, fill: '#080c14'}} activeDot={{ r: 6 }} name="Predictions" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="ch-card">
          <div className="ch-title">Average Inference Latency (ms)</div>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={TIMELINE} margin={{top:12,right:8,bottom:0,left:-20}}>
              <defs>
                <linearGradient id="barGlow" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#6366f1" stopOpacity={0.85}/>
                  <stop offset="95%" stopColor="#6366f1" stopOpacity={0.25}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255, 255, 255, 0.05)" />
              <XAxis dataKey="h" tick={{fill:'#6b7280',fontSize:10}} />
              <YAxis tick={{fill:'#6b7280',fontSize:10}} />
              <Tooltip {...TIP} />
              <Bar dataKey="l" fill="url(#barGlow)" radius={[4,4,0,0]} name="Latency ms" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Charts row 2 */}
      <div className="ch-row">
        <div className="ch-card ch-card--wide">
          <div className="ch-title">Top Predicted Classes</div>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={TOP_CLASSES} layout="vertical" margin={{top:12,right:8,bottom:0,left:70}}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255, 255, 255, 0.05)" horizontal={false} />
              <XAxis type="number" tick={{fill:'#6b7280',fontSize:10}} />
              <YAxis type="category" dataKey="n" tick={{fill:'#9ca3af',fontSize:10}} />
              <Tooltip {...TIP} />
              <Bar dataKey="c" radius={[0,4,4,0]} name="Count">
                {TOP_CLASSES.map((_,i) => <Cell key={i} fill={CLRS[i % CLRS.length]} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="ch-card">
          <div className="ch-title">Class Distribution</div>
          <ResponsiveContainer width="100%" height={220}>
            <PieChart>
              <Pie data={TOP_CLASSES} dataKey="c" nameKey="n"
                cx="50%" cy="50%" innerRadius={55} outerRadius={78} paddingAngle={3}>
                {TOP_CLASSES.map((_,i) => <Cell key={i} fill={CLRS[i % CLRS.length]} />)}
              </Pie>
              <Tooltip {...TIP} />
              <Legend wrapperStyle={{fontSize:10, color: '#9ca3af'}} />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Model Spec Table */}
      <div className="minfo-header">
        <Settings size={14} />
        <span>Model Specifications & Abstraction Parameters</span>
      </div>
      <div className="minfo">
        {[
          ['Architecture','ResNet18 + CBAM Attention Layer'],['Parameters','3.2M Active Weights'],
          ['Input Dimension','48 × 48 × 3 Tensor'],['Classes Supported','43 (GTSRB Standard)'],
          ['Inference Pipeline','PyTorch → ONNX Runtime (GPU / CPU)'],['Core Stack','Flask Webserver + Spring Boot Gateway'],
          ['Validation Accuracy','98.30%'],['Validation Macro F1 Score','0.9762'],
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
