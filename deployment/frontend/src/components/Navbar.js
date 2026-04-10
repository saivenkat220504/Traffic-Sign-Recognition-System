import React, { useState, useEffect } from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import { Activity, BarChart3, Camera, House, Menu, ScanSearch, History, LogIn, ShieldCheck, X } from 'lucide-react';
import './Navbar.css';

const LINKS = [
  { to: '/', icon: House, label: 'Overview' },
  { to: '/predict', icon: ScanSearch, label: 'Predict' },
  { to: '/webcam', icon: Camera, label: 'Live Cam' },
  { to: '/history', icon: History, label: 'History' },
  { to: '/dashboard', icon: BarChart3, label: 'Dashboard' },
];

export default function Navbar() {
  const [scrolled, setScrolled] = useState(false);
  const [open, setOpen] = useState(false);
  const location = useLocation();

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 10);
    window.addEventListener('scroll', onScroll);
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  useEffect(() => setOpen(false), [location]);

  return (
    <nav className={`nav ${scrolled ? 'nav--scrolled' : ''}`}>
      <div className="nav__wrap">
        <NavLink to="/" className="nav__brand" aria-label="TrafficAI home">
          <span className="nav__mark">
            <ShieldCheck size={18} />
          </span>
          <span className="nav__name">Traffic<span>AI</span></span>
          <span className="nav__chip">98.3%</span>
        </NavLink>

        <ul className={`nav__list ${open ? 'nav__list--open' : ''}`}>
          {LINKS.map(({ to, icon: Icon, label }) => (
            <li key={to}>
              <NavLink
                to={to}
                className={({ isActive }) => `nav__link ${isActive ? 'nav__link--active' : ''}`}
              >
                <Icon size={16} strokeWidth={2.1} />
                <span>{label}</span>
              </NavLink>
            </li>
          ))}
        </ul>

        <div className="nav__right">
          <span className="nav__live">
            <Activity size={14} />
            <span>Live</span>
          </span>
          <NavLink to="/predict" className="nav__cta">
            <LogIn size={15} />
            <span>Start</span>
          </NavLink>
          <button className="nav__toggle" onClick={() => setOpen(v => !v)} aria-label="Toggle navigation">
            {open ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>
      </div>
    </nav>
  );
}
