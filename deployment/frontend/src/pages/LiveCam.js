import React, { useRef, useState, useCallback, useEffect } from 'react';
import ReactWebcam from 'react-webcam';
import { 
  Camera, 
  Video, 
  VideoOff, 
  Clock, 
  Image as ImageIcon,
  Activity, 
  AlertCircle
} from 'lucide-react';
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
    } catch { 
      toast.error('Prediction failed'); 
    } finally { 
      setLoading(false); 
    }
  }, []);

  useEffect(() => {
    if (liveMode) {
      timerRef.current = setInterval(capture, interval);
    } else {
      clearInterval(timerRef.current);
    }
    return () => clearInterval(timerRef.current);
  }, [liveMode, interval, capture]);

  return (
    <div className="page lcam">
      <div className="page-hdr">
        <h1 className="page-title">
          <Camera size={32} className="page-title-icon" />
          <span>Live Camera</span>
        </h1>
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
            {loading && (
              <div className="cam-overlay">
                <div className="cam-scanner-line" />
                <div className="cam-spin" />
              </div>
            )}
            {liveMode && (
              <span className="cam-live-badge">
                <span className="cam-live-dot" />
                <span>LIVE FEED</span>
              </span>
            )}
          </div>

          <div className="lcam__controls">
            <button className="btn btn-primary" onClick={capture} disabled={!ready || loading}>
              {loading ? (
                <>
                  <span className="spinner" />
                  <span>Detecting…</span>
                </>
              ) : (
                <>
                  <Camera size={16} />
                  <span>Capture Frame</span>
                </>
              )}
            </button>
            <button
              className={`btn ${liveMode ? 'btn-danger' : 'btn-secondary'}`}
              onClick={() => setLive(v => !v)} 
              disabled={!ready}
            >
              {liveMode ? (
                <>
                  <VideoOff size={16} />
                  <span>Stop Live</span>
                </>
              ) : (
                <>
                  <Video size={16} />
                  <span>Start Live</span>
                </>
              )}
            </button>
          </div>

          <div className="lcam__slider">
            <div className="lcam__slider-hdr">
              <span className="lcam__slider-lbl">
                <Clock size={14} />
                <span>Auto-Refresh Interval</span>
              </span>
              <strong className="lcam__slider-val">{interval / 1000}s</strong>
            </div>
            <input 
              type="range" 
              min={500} 
              max={5000} 
              step={500}
              value={interval} 
              onChange={e => setInt(+e.target.value)} 
              className="lcam__range"
            />
          </div>

          {thumb && (
            <div className="lcam__thumb-section">
              <div className="section-lbl">
                <ImageIcon size={13} style={{ verticalAlign: 'middle', marginRight: '4px' }} />
                <span>Last Captured Snapshot</span>
              </div>
              <div className="cam-thumb-wrapper">
                <img src={thumb} alt="Captured frame" className="cam-thumb" />
              </div>
            </div>
          )}
        </div>

        {/* Result column */}
        <div className="lcam__right">
          {result ? (
            <ResultCard result={result} />
          ) : (
            <div className="empty-state">
              <Camera size={42} className="empty-state__icon" />
              <p>Click <strong>Capture Frame</strong> or enable <strong>Live Feed</strong> to begin sign classification.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
