import React from 'react';
import { 
  Zap, 
  Cpu, 
  CheckCircle, 
  Layers, 
  Info,
  Flame
} from 'lucide-react';
import './ResultCard.css';

const PALETTE = {
  'speed limit': '#6366f1', // Indigo
  'no':          '#f43f5e', // Rose/Red
  'stop':        '#ef4444', // Red
  'yield':       '#f59e0b', // Amber
  'priority':    '#0ea5e9', // Sky Blue
  'default':     '#10b981', // Emerald
};

const getThemeColor = (name = '') => {
  for (const [k, v] of Object.entries(PALETTE)) {
    if (name.toLowerCase().includes(k)) return v;
  }
  return PALETTE.default;
};

export default function ResultCard({ result }) {
  if (!result) return null;
  const { class_name, class_id, confidence, top_5 = [], latency_ms, gradcam_url } = result;
  
  const themeColor = getThemeColor(class_name);
  const confidencePercent = (confidence * 100).toFixed(1);

  return (
    <div className="rc" style={{ borderLeft: `4px solid ${themeColor}` }}>
      {/* Header */}
      <div className="rc__hdr">
        <div className="rc__id" style={{ background: themeColor, boxShadow: `0 4px 12px ${themeColor}40` }}>
          #{class_id}
        </div>
        <div className="rc__mid">
          <div className="rc__name">{class_name}</div>
          <div className="rc__sub">Class ID · Index {class_id}</div>
        </div>
        <div className="rc__pct" style={{ color: themeColor }}>
          {confidencePercent}%
        </div>
      </div>

      {/* Primary Confidence Meter */}
      <div className="rc__meter-section">
        <div className="rc__bar-lbl">
          <span>Match Confidence</span>
          <span style={{ color: themeColor, fontWeight: 700 }}>{confidencePercent}%</span>
        </div>
        <div className="rc__bar-bg">
          <div 
            className="rc__bar-fill" 
            style={{ width: `${confidencePercent}%`, background: `linear-gradient(90deg, ${themeColor}dd, ${themeColor})` }} 
          />
        </div>
      </div>

      {/* Top 5 Predictions */}
      {top_5.length > 0 && (
        <div className="rc__top5-section">
          <div className="section-lbl">Top Predictions</div>
          <div className="rc__t5-list">
            {top_5.map((t, i) => {
              const tc = getThemeColor(t.class_name);
              const tp = (t.confidence * 100).toFixed(1);
              return (
                <div key={i} className="rc__t5">
                  <span className="rc__t5r">0{i + 1}</span>
                  <span className="rc__t5n" title={t.class_name}>{t.class_name}</span>
                  <div className="rc__t5bg">
                    <div className="rc__t5fill" style={{ width: `${tp}%`, background: tc }} />
                  </div>
                  <span className="rc__t5p" style={{ color: tc }}>{tp}%</span>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Grad-CAM Heatmap visualization */}
      {gradcam_url && (
        <div className="rc__gcam-section">
          <div className="section-lbl">
            <Flame size={13} style={{ verticalAlign: 'middle', marginRight: '4px', color: '#f59e0b' }} />
            <span>Grad-CAM Visual Attribution</span>
          </div>
          <div className="rc__gcam-wrapper">
            <img src={gradcam_url} alt="Grad-CAM Heatmap" className="rc__gcam" />
          </div>
          <p className="rc__gcam-hint">
            <Info size={12} />
            <span>Bright regions represent features that most heavily influenced the classification decision.</span>
          </p>
        </div>
      )}

      {/* Info Grid Footer */}
      <div className="rc__footer-grid">
        <div className="rc__foot-item">
          <Zap size={13} />
          <span>{latency_ms} ms Latency</span>
        </div>
        <div className="rc__foot-item">
          <Cpu size={13} />
          <span>ONNX Engine</span>
        </div>
        <div className="rc__foot-item">
          <CheckCircle size={13} />
          <span>98.3% Test Acc.</span>
        </div>
        <div className="rc__foot-item">
          <Layers size={13} />
          <span>ResNet18</span>
        </div>
      </div>
    </div>
  );
}
