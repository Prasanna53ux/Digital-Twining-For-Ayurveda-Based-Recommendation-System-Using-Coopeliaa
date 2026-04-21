import { useLocation, Link } from "react-router-dom";
import { useCallback, useState } from "react";
import { apiUrl } from "../apiBase.js";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ReferenceArea,
} from "recharts";

const DOSHA_COLORS = {
  Vata: "#5b8def",
  Pitta: "#e8916c",
  Kapha: "#3ecf8e",
};

function doshaBadgeClass(dosha) {
  const d = (dosha || "").toLowerCase();
  if (d === "pitta") return "dosha-pitta";
  if (d === "kapha") return "dosha-kapha";
  return "dosha-vata";
}

export default function ResultsPage() {
  const loc = useLocation();
  const state = loc.state;
  const [pdfLoading, setPdfLoading] = useState(false);
  const [pdfErr, setPdfErr] = useState(null);

  const downloadPdf = useCallback(async () => {
    if (!state?.input || !state?.result) return;
    setPdfErr(null);
    setPdfLoading(true);
    try {
      const res = await fetch(apiUrl("/api/report/pdf"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ input: state.input, result: state.result }),
      });
      if (!res.ok) {
        const t = await res.text();
        throw new Error(t || "PDF failed");
      }
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "ayur-twin-report.pdf";
      a.click();
      URL.revokeObjectURL(url);
    } catch (e) {
      setPdfErr(e.message || "Could not generate PDF");
    } finally {
      setPdfLoading(false);
    }
  }, [state]);

  if (!state?.result) {
    return (
      <div className="page empty-results">
        <p>No results yet.</p>
        <Link className="btn btn-primary" to="/assess">
          Go to assessment
        </Link>
      </div>
    );
  }

  const { input, result } = state;
  const {
    dosha,
    dosha_percentages,
    probabilities,
    explanation,
    recommendations,
    simulation,
    health_summary,
    daily_routine,
  } = result;

  const pctList = dosha_percentages
    ? Object.entries(dosha_percentages).map(([name, value]) => ({ name, value }))
    : probabilities
      ? Object.entries(probabilities).map(([name, value]) => ({ name, value: value * 100 }))
      : [];

  const pieData = pctList.map((d) => ({ ...d, fill: DOSHA_COLORS[d.name] || "#888" }));

  const comp = health_summary?.components || {};
  const barData = Object.entries(comp).map(([k, v]) => ({
    key: k,
    label: k.replace(/_/g, " "),
    score: v,
  }));

  const stressSleepPoint = [
    { sleep: input.sleep_hours, stress: input.stress_level, name: "You" },
  ];

  return (
    <div className="page results-page">
      <header className="results-header">
        <div>
          <p className="eyebrow">Results · Dosha analysis</p>
          <h1 className="results-title">Your personalized dashboard</h1>
          <p className="muted">
            Explainable AI + percentage distribution + health charts. Educational demo only.
          </p>
        </div>
        <div className="results-header-actions">
          <button
            type="button"
            className="btn btn-primary"
            onClick={downloadPdf}
            disabled={pdfLoading}
          >
            {pdfLoading ? "Preparing PDF…" : "Download PDF report"}
          </button>
          <Link className="btn btn-ghost" to="/assess">
            New assessment
          </Link>
        </div>
      </header>
      {pdfErr && <div className="alert">{pdfErr}</div>}

      <section className="result-hero">
        <div className={`dosha-block ${doshaBadgeClass(dosha)}`}>
          <p className="eyebrow">Dominant dosha tendency</p>
          <h2 className="dosha-name">{dosha}</h2>
          {pctList.length > 0 && (
            <ul className="prob-list">
              {pctList.map(({ name, value }) => {
                const pct = typeof value === "number" && value <= 1 ? value * 100 : Number(value);
                return (
                  <li key={name}>
                    <span>{name}</span>
                    <meter value={pct} min={0} max={100} />
                    <span className="prob-val">{pct.toFixed(1)}%</span>
                  </li>
                );
              })}
            </ul>
          )}
        </div>

        <div className="chart-card">
          <h3 className="chart-card-title">Dosha distribution (%)</h3>
          <div className="chart-wrap tall">
            <ResponsiveContainer width="100%" height={260}>
              <PieChart>
                <Pie
                  data={pieData}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={90}
                  paddingAngle={2}
                >
                  {pieData.map((entry, i) => (
                    <Cell key={i} fill={entry.fill} stroke="rgba(0,0,0,0.2)" />
                  ))}
                </Pie>
                <Tooltip
                  formatter={(v) => [`${Number(v).toFixed(1)}%`, "Share"]}
                  contentStyle={{ background: "#171e27", border: "1px solid rgba(255,255,255,0.1)" }}
                />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        {simulation && (
          <div className="twin-card">
            <h3>Digital twin (CoppeliaSim)</h3>
            <p className="twin-label">{simulation.label}</p>
            <div className="twin-swatches">
              <div
                className="swatch"
                style={{
                  background: `rgb(${simulation.tint_rgb?.join(",") || "200,200,200"})`,
                }}
              />
              <div className="twin-meta">
                <p>
                  <strong>Motion scale</strong> {simulation.movement_speed_factor?.toFixed(2) ?? "—"}
                </p>
                <p>
                  <strong>Animation</strong> {simulation.animation_speed?.toFixed(2) ?? "—"}
                </p>
              </div>
            </div>
            <p className="muted small">
              Vata → faster/light · Pitta → warm/active · Kapha → slow/steady. Run{" "}
              <code>coppelia_remote_client.py --dosha {dosha}</code>
            </p>
          </div>
        )}
      </section>

      <section className="dashboard-section">
        <h2 className="section-title">Health dashboard</h2>
        <div className="dashboard-grid">
          <div className="chart-card wide">
            <div className="chart-card-head">
              <h3>Stress vs sleep</h3>
              <p className="muted small">Your position vs an informal balance zone.</p>
            </div>
            <div className="chart-wrap">
              <ResponsiveContainer width="100%" height={280}>
                <ScatterChart margin={{ top: 8, right: 16, left: 0, bottom: 8 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.08)" />
                  <XAxis type="number" dataKey="sleep" name="Sleep" unit="h" domain={[2, 14]} stroke="#9aa8b8" />
                  <YAxis type="number" dataKey="stress" name="Stress" domain={[1, 10]} stroke="#9aa8b8" />
                  <Tooltip
                    contentStyle={{ background: "#171e27", border: "1px solid rgba(255,255,255,0.1)" }}
                  />
                  <ReferenceArea
                    x1={6}
                    x2={9}
                    y1={1}
                    y2={5}
                    strokeOpacity={0}
                    fill="var(--accent)"
                    fillOpacity={0.08}
                  />
                  <Scatter data={stressSleepPoint} fill="#5b8def">
                    {stressSleepPoint.map((_, i) => (
                      <Cell key={i} />
                    ))}
                  </Scatter>
                </ScatterChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="chart-card wide">
            <div className="chart-card-head">
              <h3>Wellness components (demo index)</h3>
              <p className="muted small">
                Overall index:{" "}
                <strong>{health_summary?.overall_wellness_index ?? "—"}</strong> / 100
              </p>
            </div>
            <div className="chart-wrap">
              <ResponsiveContainer width="100%" height={280}>
                <BarChart data={barData} layout="vertical" margin={{ left: 24, right: 16 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.08)" />
                  <XAxis type="number" domain={[0, 100]} stroke="#9aa8b8" />
                  <YAxis type="category" dataKey="label" width={120} stroke="#9aa8b8" />
                  <Tooltip
                    contentStyle={{ background: "#171e27", border: "1px solid rgba(255,255,255,0.1)" }}
                  />
                  <Bar dataKey="score" radius={[0, 6, 6, 0]}>
                    {barData.map((_, i) => (
                      <Cell key={i} fill={i % 2 === 0 ? "#3ecf8e" : "#5b8def"} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
            {health_summary?.flags?.length > 0 && (
              <ul className="flag-list">
                {health_summary.flags.map((f, i) => (
                  <li key={i}>{f}</li>
                ))}
              </ul>
            )}
          </div>
        </div>
      </section>

      {explanation && (
        <section className="xai-section">
          <h2 className="section-title">Explainable AI</h2>
          <p className="xai-summary">{explanation.summary}</p>
          <p className="muted small">Method: {explanation.method}</p>
          <div className="xai-factors">
            {(explanation.factors || []).slice(0, 6).map((fac, i) => (
              <article key={i} className="xai-card">
                <h4>{fac.label || fac.feature}</h4>
                {fac.typical_for_prediction && (
                  <p>
                    <strong>Your value:</strong> {fac.your_value ?? "—"} — {fac.typical_for_prediction}
                  </p>
                )}
                {fac.shap_value != null && (
                  <p>
                    <strong>Model attribution (SHAP):</strong> {Number(fac.shap_value).toFixed(4)} —{" "}
                    {fac.direction}
                  </p>
                )}
                {fac.strength != null && (
                  <div className="meter-line">
                    <span style={{ width: `${Math.min(100, fac.strength * 100)}%` }} />
                  </div>
                )}
              </article>
            ))}
          </div>
        </section>
      )}

      <section className="routine-section">
        <h2 className="section-title">Daily routine generator</h2>
        <div className="routine-grid">
          {["morning", "midday", "evening"].map((block) => (
            <article key={block} className="routine-card">
              <h3>{block.charAt(0).toUpperCase() + block.slice(1)}</h3>
              <ul>
                {(daily_routine?.[block] || []).map((x, j) => (
                  <li key={j}>{x}</li>
                ))}
              </ul>
            </article>
          ))}
        </div>
      </section>

      <section className="rec-section">
        <h2 className="section-title">Personalized recommendations</h2>
        <div className="rec-grid">
          <article className="rec-card">
            <h3>Diet</h3>
            <ul>
              {recommendations.diet?.map((x, i) => (
                <li key={i}>{x}</li>
              ))}
            </ul>
          </article>
          <article className="rec-card">
            <h3>Lifestyle</h3>
            <ul>
              {recommendations.lifestyle?.map((x, i) => (
                <li key={i}>{x}</li>
              ))}
            </ul>
          </article>
          <article className="rec-card">
            <h3>Yoga & pranayama</h3>
            <ul>
              {recommendations.yoga?.map((x, i) => (
                <li key={i}>{x}</li>
              ))}
            </ul>
          </article>
        </div>
      </section>

      <div className="page-actions">
        <Link className="btn btn-ghost" to="/">
          Back home
        </Link>
      </div>
    </div>
  );
}
