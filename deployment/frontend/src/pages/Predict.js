import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import usePredict from '../hooks/usePredict';
import ResultCard from '../components/ResultCard';
import './Predict.css';

export default function Predict() {
  const [preview, setPreview] = useState(null);
  const [file,    setFile]    = useState(null);
  const { result, loading, error, predict, reset } = usePredict();

  const onDrop = useCallback((accepted) => {
    const f = accepted[0];
    if (!f) return;
    setFile(f); setPreview(URL.createObjectURL(f)); reset();
  }, [reset]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'image/*': ['.jpg','.jpeg','.png','.bmp','.ppm'] },
    maxFiles: 1,
  });

  const clear = () => { setPreview(null); setFile(null); reset(); };

  return (
    <div className="page predict">
      <div className="page-hdr">
        <h1 className="page-title">🔍 Image Prediction</h1>
        <p className="page-sub">Upload any traffic sign image — get class, confidence, Top-5 and Grad-CAM</p>
      </div>

      <div className="predict__layout">
        {/* Left */}
        <div className="predict__left">
          <div
            {...getRootProps()}
            className={`dz ${isDragActive ? 'dz--active' : ''} ${preview ? 'dz--loaded' : ''}`}
          >
            <input {...getInputProps()} />
            {preview
              ? <img src={preview} alt="preview" className="dz__img" />
              : (
                <div className="dz__ph">
                  <div className="dz__ico">📂</div>
                  <p className="dz__txt">{isDragActive ? 'Drop it!' : 'Drag & drop or click to browse'}</p>
                  <p className="dz__hint">JPG · PNG · BMP · PPM — max 10 MB</p>
                </div>
              )
            }
          </div>

          <div className="predict__actions">
            <button className="btn btn-primary" onClick={() => predict(file)} disabled={!file || loading}>
              {loading ? <><span className="spinner"/> Analysing…</> : '🚀 Predict Sign'}
            </button>
            {preview && <button className="btn btn-secondary" onClick={clear}>✕ Clear</button>}
          </div>

          {file && (
            <div className="file-meta">
              <span>📄 {file.name}</span>
              <span>{(file.size / 1024).toFixed(1)} KB</span>
            </div>
          )}
          {error && <div className="err-box">⚠️ {error}</div>}
        </div>

        {/* Right */}
        <div className="predict__right">
          {result
            ? <ResultCard result={result} />
            : <div className="empty-state"><div className="empty-icon">🎯</div>
                <p>Upload an image and click <strong>Predict Sign</strong></p>
              </div>
          }
        </div>
      </div>
    </div>
  );
}
