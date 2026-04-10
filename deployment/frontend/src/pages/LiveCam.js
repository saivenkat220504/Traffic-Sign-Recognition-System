import React, { useRef, useState, useCallback, useEffect } from 'react';
import ReactWebcam from 'react-webcam';
import { predictBase64 } from '../services/api';
import ResultCard from '../components/ResultCard';
import toast from 'react-hot-toast';
import './LiveCam.css';

export default function LiveCam() {
  const camRef   = useRef(null);
  const timerRef = useRef(null);
  const [result,   setResult]  = useState(null);
  const [loading,  setLoading] = useState(false);
  const [liveMode, setLive]    = useState(false);
  const [interval, setInt]     = useState(2000);
  const [ready,    setReady]   = useState(false);
  const [thumb,    setThumb]   = useState(null);

  const capture = useCallback(async () => {
    if (!camRef.current) return;
    const b64 = camRef.current.getScreenshot();
    if (!b64) return;
    setThumb(b64); setLoading(true);
    try {
      const d = await predictBase64(b64);
      setResult(d);
    } catch { toast.error('Prediction failed'); }
    finally { setLoading(false); }
  }, []);

  useEffect(() => {
    if (liveMode) timerRef.current = setInterval(capture, interval);
    else clearInterval(timerRef.current);
    return () => clearInterval(timerRef.current);
  }, [liveMode, interval, capture]);

  return (
    <div className="page lcam">
      <div className="page-hdr">
        <h1 className="page-title">📷 Live Camera</h1>
        <p className="page-sub">Real-time traffic sign detection from your webcam</p>
      </div>
      <div className="lcam__layout">
        {/* Camera column */}
        <div className="lcam__left">
          <div className="cam-wrap">
            <ReactWebcam
              ref={camRef}
              screenshotFormat="image/jpeg"
              screenshotQuality={0.9}
              onUserMedia={() => setReady(true)}
              onUserMediaError={() => toast.error('Camera access denied')}
              className="cam-video"
              videoConstraints={{ width: 640, height: 480, facingMode: 'environment' }}
            />
            {loading && <div className="cam-overlay"><div className="cam-spin"/></div>}
            {liveMode && <span className="cam-live-badge">🔴 LIVE</span>}
          </div>

          <div className="lcam__controls">
            <button className="btn btn-primary" onClick={capture} disabled={!ready || loading}>
              {loading ? <><span className="spinner"/>Detecting…</> : '📸 Capture'}
            </button>
            <button
              className={`btn ${liveMode ? 'btn-danger' : 'btn-secondary'}`}
              onClick={() => setLive(v => !v)} disabled={!ready}
            >
              {liveMode ? '⏹ Stop Live' : '▶️ Start Live'}
            </button>
          </div>

          <div className="lcam__slider">
            <label>Interval: <strong>{interval / 1000}s</strong></label>
            <input type="range" min={500} max={5000} step={500}
              value={interval} onChange={e => setInt(+e.target.value)} />
          </div>

          {thumb && (
            <div>
              <div className="section-lbl">Last Frame</div>
              <img src={thumb} alt="frame" className="cam-thumb" />
            </div>
          )}
        </div>

        {/* Result column */}
        <div className="lcam__right">
          {result
            ? <ResultCard result={result} />
            : <div className="empty-state">
                <div className="empty-icon">📷</div>
                <p>Click <strong>Capture</strong> or enable <strong>Live Mode</strong></p>
              </div>
          }
        </div>
      </div>
    </div>
  );
}
