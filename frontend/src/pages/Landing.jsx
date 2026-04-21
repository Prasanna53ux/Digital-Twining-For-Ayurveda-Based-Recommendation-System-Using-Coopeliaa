import { Link } from "react-router-dom";

export default function Landing() {
  return (
    <div className="landing">
      <section className="hero">
        <div className="hero-bg" role="img" aria-label="Calm wellness landscape" />
        <div className="hero-inner">
          <p className="eyebrow">AI · Machine Learning · CoppeliaSim</p>
          <h1 className="hero-title">Digital Twin for Ayurvedic Personalization</h1>
          <p className="hero-lead">
            A full-stack system that estimates dosha tendencies from lifestyle signals, delivers
            structured recommendations, and drives a simulation-ready digital twin profile.
          </p>
          <div className="hero-actions">
            <Link className="btn btn-primary" to="/assess">
              Start assessment
            </Link>
            <a className="btn btn-ghost" href="#how">
              How it works
            </a>
          </div>
        </div>
      </section>

      <section id="how" className="section grid-3 section-after-hero">
        <article className="card">
          <h3>Inputs</h3>
          <p>
            Age, vitals, sleep, stress, digestion, and activity — captured through a clear form with
            sliders and dropdowns.
          </p>
        </article>
        <article className="card">
          <h3>ML core</h3>
          <p>
            Random Forest classifier (vs. Gradient Boosting) on scaled numeric features and encoded
            gender, with held-out evaluation.
          </p>
        </article>
        <article className="card">
          <h3>Digital twin</h3>
          <p>
            Dosha-specific motion and color cues map to CoppeliaSim via the ZMQ Remote API for live
            visualization.
          </p>
        </article>
      </section>
    </div>
  );
}
