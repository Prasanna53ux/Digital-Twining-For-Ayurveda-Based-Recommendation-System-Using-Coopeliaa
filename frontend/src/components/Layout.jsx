import { Link, useLocation } from "react-router-dom";

export default function Layout({ children }) {
  const loc = useLocation();
  const isHome = loc.pathname === "/";

  return (
    <div className="app-shell">
      <header className="top-nav">
        <Link to="/" className="brand">
          <span className="brand-mark" aria-hidden />
          <span className="brand-text">AyurTwin</span>
        </Link>
        <nav className="nav-links">
          <Link className={loc.pathname === "/" ? "active" : ""} to="/">
            Home
          </Link>
          <Link className={loc.pathname === "/assess" ? "active" : ""} to="/assess">
            Assessment
          </Link>
        </nav>
      </header>
      <main
        className={
          isHome ? "main-full" : loc.pathname === "/assess" ? "main-assess" : "main-padded main-wide"
        }
      >
        {children}
      </main>
      <footer className="site-footer">
        <p>
          Educational demo — not medical advice. ML labels are synthetic; consult qualified
          practitioners for health decisions.
        </p>
      </footer>
    </div>
  );
}
