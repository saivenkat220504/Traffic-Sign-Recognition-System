import React from 'react';
import { useNavigate } from 'react-router-dom';
import {
  ArrowRight,
  Camera,
  CheckCircle2,
  Cpu,
  Eye,
  ScanSearch,
  ShieldCheck,
  Sparkles,
  Zap,
  Layers3,
  BadgeCheck,
} from 'lucide-react';
import './Home.css';

const STATS = [
  { value: '98.3%', label: 'Test accuracy' },
  { value: '43', label: 'Sign classes' },
  { value: '<20ms', label: 'CPU / GPU latency' },
  { value: '50K+', label: 'Training images' },
];

const FEATURES = [
  {
    icon: ShieldCheck,
    title: 'Trusted accuracy',
    desc: 'Built to classify road signs clearly and consistently with a production-minded model pipeline.',
  },
  {
    icon: Cpu,
    title: 'Efficient inference',
    desc: 'Optimized to feel fast and responsive on standard hardware without a heavy interface.',
  },
  {
    icon: Eye,
    title: 'Readable results',
    desc: 'Simple output cards, confidence visibility, and a clean path from upload to prediction.',
  },
];

const STEPS = [
  { icon: ScanSearch, title: 'Upload image', desc: 'Choose a traffic sign photo from your device.' },
  { icon: Sparkles, title: 'AI analyzes', desc: 'The model inspects features and predicts the sign class.' },
  { icon: BadgeCheck, title: 'Get result', desc: 'See the output in a clean, easy-to-read format.' },
];

export default function Home() {
  const nav = useNavigate();

  return (
    <div className="home">
      <section className="hero">
        <div className="hero__grid" />
        <div className="hero__orb hero__orb--one" />
        <div className="hero__orb hero__orb--two" />

        <div className="hero__badge">
          <Sparkles size={15} />
          <span>Premium AI traffic sign recognition</span>
        </div>

        <div className="hero__content">
          <div className="hero__copy">
            <p className="eyebrow">Overview</p>
            <h1>
              Clean traffic sign AI,
              <span> built for clarity.</span>
            </h1>
            <p className="hero__lead">
              A polished, modern interface for traffic sign recognition with a white-and-green visual system,
              fast interactions, and a premium product feel.
            </p>

            <div className="hero__actions">
              <button className="btn btn-primary" onClick={() => nav('/predict')}>
                <ScanSearch size={18} />
                <span>Start prediction</span>
                <ArrowRight size={16} />
              </button>
              <button className="btn btn-secondary" onClick={() => nav('/dashboard')}>
                <Layers3 size={18} />
                <span>View dashboard</span>
              </button>
            </div>

            <div className="hero__trust">
              <div className="hero__trust-item"><CheckCircle2 size={16} /> Clean UX</div>
              <div className="hero__trust-item"><CheckCircle2 size={16} /> Smooth motion</div>
              <div className="hero__trust-item"><CheckCircle2 size={16} /> Premium icons</div>
            </div>
          </div>

          <div className="hero__panel">
            <div className="hero__panel-top">
              <span className="hero__panel-pill">Live preview</span>
              <span className="hero__panel-status"><span /> Ready</span>
            </div>
            <div className="hero__panel-card">
              <div className="hero__panel-icon">
                <Camera size={30} />
              </div>
              <div>
                <div className="hero__panel-title">Traffic Sign Recognition</div>
                <div className="hero__panel-text">Upload an image and get a clear prediction instantly.</div>
              </div>
            </div>
            <div className="hero__panel-card hero__panel-card--alt">
              <ShieldCheck size={18} />
              <span>Designed for a premium, product-first presentation</span>
            </div>
          </div>
        </div>

        <div className="stats">
          {STATS.map((item) => (
            <div key={item.label} className="stat">
              <div className="stat__value">{item.value}</div>
              <div className="stat__label">{item.label}</div>
            </div>
          ))}
        </div>
      </section>

      <section className="section">
        <div className="section__head">
          <p className="eyebrow">Why it feels premium</p>
          <h2>Minimal, bright, and easy to trust.</h2>
          <p>
            The layout keeps only the essentials on screen, uses quiet motion, and avoids visual noise.
          </p>
        </div>

        <div className="feature-grid">
          {FEATURES.map(({ icon: Icon, title, desc }) => (
            <article key={title} className="feature-card">
              <div className="feature-card__icon"><Icon size={22} /></div>
              <h3>{title}</h3>
              <p>{desc}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="section section--soft">
        <div className="section__head section__head--compact">
          <p className="eyebrow">How it works</p>
          <h2>Three simple steps.</h2>
        </div>

        <div className="steps">
          {STEPS.map(({ icon: Icon, title, desc }, idx) => (
            <div key={title} className="step">
              <div className="step__num">0{idx + 1}</div>
              <div className="step__icon"><Icon size={20} /></div>
              <h3>{title}</h3>
              <p>{desc}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
