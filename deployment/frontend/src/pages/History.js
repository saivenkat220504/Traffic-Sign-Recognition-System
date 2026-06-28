import React, { useState, useEffect } from 'react';
import { 
  History as HistoryIcon, 
  Search, 
  Database, 
  ChevronLeft, 
  ChevronRight,
  Clock,
  Calendar,
  Layers
} from 'lucide-react';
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
        <h1 className="page-title">
          <HistoryIcon size={32} className="page-title-icon" />
          <span>Prediction History</span>
        </h1>
        <p className="page-sub">All inference requests routed through the Java API gateway</p>
      </div>

      <div className="hist__bar">
        <div className="hist__search-wrapper">
          <Search size={16} className="hist__search-icon" />
          <input 
            className="hist__search" 
            type="text" 
            placeholder="Search predictions by class name…"
            value={q} 
            onChange={e => setQ(e.target.value)} 
          />
        </div>
        <span className="hist__total">
          <Database size={14} />
          <span>{total} total records</span>
        </span>
      </div>

      {loading ? (
        <div className="hist__spin-wrap">
          <div className="cam-spin" />
        </div>
      ) : (
        <>
          <div className="hist__tbl-wrap">
            <table className="hist__tbl">
              <thead>
                <tr>
                  <th>#</th>
                  <th>Class ID</th>
                  <th>Sign Name</th>
                  <th>Confidence</th>
                  <th>
                    <div className="hist__th-align">
                      <Clock size={12} />
                      <span>Latency</span>
                    </div>
                  </th>
                  <th>
                    <div className="hist__th-align">
                      <Calendar size={12} />
                      <span>Timestamp</span>
                    </div>
                  </th>
                </tr>
              </thead>
              <tbody>
                {rows2.length === 0 ? (
                  <tr>
                    <td colSpan={6} className="hist__empty">
                      No predictions found matching your query
                    </td>
                  </tr>
                ) : (
                  rows2.map((r, i) => (
                    <tr key={r.id ?? i}>
                      <td className="td-muted">{page * SZ + i + 1}</td>
                      <td>
                        <span className="class-chip">
                          <Layers size={11} />
                          <span>#{r.class_id}</span>
                        </span>
                      </td>
                      <td className="td-name">{r.class_name}</td>
                      <td><ConfBadge v={r.confidence} /></td>
                      <td className="td-mono">{r.latency_ms} ms</td>
                      <td className="td-ts">
                        {new Date(r.timestamp).toLocaleString(undefined, {
                          dateStyle: 'medium',
                          timeStyle: 'short'
                        })}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>

          <div className="hist__pg">
            <button 
              className="btn btn-secondary btn-nav-arrow" 
              onClick={() => setPage(p => p - 1)} 
              disabled={page === 0}
            >
              <ChevronLeft size={16} />
              <span>Prev</span>
            </button>
            <span className="hist__pginfo">Page {page + 1} of {Math.max(1, Math.ceil(total / SZ))}</span>
            <button 
              className="btn btn-secondary btn-nav-arrow" 
              onClick={() => setPage(p => p + 1)} 
              disabled={(page + 1) * SZ >= total}
            >
              <span>Next</span>
              <ChevronRight size={16} />
            </button>
          </div>
        </>
      )}
    </div>
  );
}
