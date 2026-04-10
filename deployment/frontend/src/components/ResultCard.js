import React from 'react';
import './ResultCard.css';

const PALETTE = {
  'speed limit': '#6366f1',
  'no':          '#ef4444',
  'stop':        '#f59e0b',
  'yield':       '#f97316',
  'priority':    '#3b82f6',
  'default':     '#22c55e',
};
const colour = (name = '') => {
  for (const [k, v] of Object.entries(PALETTE))
    if (name.toLowerCase().includes(k)) return v;
  return PALETTE.default;
};

export default function ResultCard({ result }) {
  if (!result) return null;
  const { class_name, class_id, confidence, top_5 = [], latency_ms, gradcam_url } = result;
  const c   = colour(class_name);
  const pct = (confidence * 100).toFixed(1);

  return (
    <div className="rc">
      {/* ── header ── */}
      <div className="rc__hdr" style={{ borderColor: c }}>
        <div className="rc__id" style={{ background: c }}>#{class_id}</div>
        <div className="rc__mid">
          <div className="rc__name">{class_name}</div>
          <div className="rc__sub">Class {class_id} · {latency_ms} ms · ONNX</div>
        </div>
        <div className="rc__pct" style={{ color: c }}>{pct}%</div>
      </div>

      {/* ── confidence bar ── */}
      <div>
        <div className="rc__bar-lbl">
          <span>Confidence</span><span style={{ color: c }}>{pct}%</span>
        </div>
        <div className="rc__bar-bg">
          <div className="rc__bar-fill" style={{ width: pct + '%', background: c }} />
        </div>
      </div>

      {/* ── top 5 ── */}
      {top_5.length > 0 && (
        <div>
          <div className="section-lbl">Top 5 Predictions</div>
          {top_5.map((t, i) => {
            const tc  = colour(t.class_name);
            const tp  = (t.confidence * 100).toFixed(1);
            return (
              <div key={i} className="rc__t5">
                <span className="rc__t5r">{i + 1}</span>
                <span className="rc__t5n">{t.class_name}</span>
                <div className="rc__t5bg"><div className="rc__t5fill" style={{ width: tp + '%', background: tc }} /></div>
                <span className="rc__t5p" style={{ color: tc }}>{tp}%</span>
              </div>
            );
          })}
        </div>
      )}

      {/* ── Grad-CAM ── */}
      {gradcam_url && (
        <div>
          <div className="section-lbl">Grad-CAM Heatmap</div>
          <img src={gradcam_url} alt="Grad-CAM" className="rc__gcam" />
          <p className="rc__gcam-hint">🌡️ Red regions = areas that drove this prediction</p>
        </div>
      )}

      {/* ── footer ── */}
      <div className="rc__footer">
        ⚡ {latency_ms} ms · ONNX Runtime · Java API Gateway · 98.3% accuracy
      </div>
    </div>
  );
}
