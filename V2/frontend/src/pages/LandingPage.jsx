import { Link } from "react-router-dom";

export default function LandingPage() {
  return (
    <section className="page-panel hero-panel">
      <p className="eyebrow">Research-first, product-enabled</p>
      <h1>
        Sanctuary helps you understand your emotional patterns through reflective conversation.
      </h1>
      <p className="hero-subtitle">
        Not therapy, not diagnosis, just structured storytelling with identity-stripped processing.
      </p>
      <div className="hero-actions">
        <Link to="/auth" className="primary-btn inline-link">
          Start Reflection
        </Link>
        <Link to="/emergency" className="ghost-btn inline-link">
          Emergency Resources
        </Link>
      </div>
      <div className="policy-grid">
        <article>
          <h3>What Sanctuary is</h3>
          <p>
            A privacy-first reflective companion built on logical empathy and narrative coherence.
          </p>
        </article>
        <article>
          <h3>What Sanctuary is not</h3>
          <p>
            Not a therapist, not a diagnostic engine, not a scoring app, and never a social feed.
          </p>
        </article>
      </div>
    </section>
  );
}
