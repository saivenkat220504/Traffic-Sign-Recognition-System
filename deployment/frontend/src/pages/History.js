import React, { useState, useEffect } from 'react';
import { getHistory } from '../services/api';
import toast from 'react-hot-toast';
import './History.css';

const ConfBadge = ({ v }) => {
  const p = (v * 100).toFixed(1);
  const cls = v >= .95 ? 'badge-ok' : v >= .80 ? 'badge-warn' : 'badge-err';
  return <span className={`cbadge ${cls}`}>{p}%</span>;
};

export default function History() {
  const [rows,    setRows]    = useState([]);
  const [loading, setLoading] = useState(true);
  const [page,    setPage]    = useState(0);
  const [total,   setTotal]   = useState(0);
  const [q,       setQ]       = useState('');
  const SZ = 20;

  useEffect(() => {
    setLoading(true);
    getHistory(page, SZ)
      .then(d => {
        setRows(Array.isArray(d) ? d : (d.content ?? []));
        setTotal(d.totalElements ?? (Array.isArray(d) ? d.length : 0));
      })
      .catch(() => toast.error('Could not load history'))
      .finally(() => setLoading(false));
  }, [page]);

  const rows2 = rows.filter(r => r.class_name?.toLowerCase().includes(q.toLowerCase()));

  return (
    <div className="page hist">
      <div className="page-hdr">
        <h1 className="page-title">📋 Prediction History</h1>
        <p className="page-sub">All inference requests routed through the Java API gateway</p>
      </div>

      <div className="hist__bar">
        <input className="hist__search" type="text" placeholder="🔍  Search by class name…"
          value={q} onChange={e => setQ(e.target.value)} />
        <span className="hist__total">{total} total predictions</span>
      </div>

      {loading
        ? <div className="hist__spin-wrap"><div className="cam-spin"/></div>
        : (
          <>
            <div className="hist__tbl-wrap">
              <table className="hist__tbl">
                <thead>
                  <tr>
                    {['#','Class ID','Sign Name','Confidence','Latency','Timestamp'].map(h => (
                      <th key={h}>{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {rows2.length === 0
                    ? <tr><td colSpan={6} className="hist__empty">No predictions found</td></tr>
                    : rows2.map((r, i) => (
                      <tr key={r.id ?? i}>
                        <td className="td-muted">{page * SZ + i + 1}</td>
                        <td><span className="class-chip">#{r.class_id}</span></td>
                        <td className="td-name">{r.class_name}</td>
                        <td><ConfBadge v={r.confidence} /></td>
                        <td className="td-mono">{r.latency_ms} ms</td>
                        <td className="td-ts">{new Date(r.timestamp).toLocaleString()}</td>
                      </tr>
                    ))
                  }
                </tbody>
              </table>
            </div>

            <div className="hist__pg">
              <button className="btn btn-secondary" onClick={() => setPage(p => p - 1)} disabled={page === 0}>← Prev</button>
              <span className="hist__pginfo">Page {page + 1} / {Math.max(1, Math.ceil(total / SZ))}</span>
              <button className="btn btn-secondary" onClick={() => setPage(p => p + 1)} disabled={(page + 1) * SZ >= total}>Next →</button>
            </div>
          </>
        )
      }
    </div>
  );
}
