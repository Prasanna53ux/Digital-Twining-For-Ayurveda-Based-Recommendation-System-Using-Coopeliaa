import { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { apiUrl } from "../apiBase.js";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ReferenceArea,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

const initial = {
  age: 32,
  gender: "F",
  heart_rate: 72,
  body_temperature_c: 36.8,
  sleep_hours: 7,
  stress_level: 5,
  digestion_score: 6,
  activity_level: 5,
};

function previewWellness(f) {
  const sleep = Number(f.sleep_hours);
  const stress = Number(f.stress_level);
  const sleepScore = Math.max(0, Math.min(100, 100 - Math.abs(sleep - 7.5) * 12));
  const stressScore = Math.max(0, Math.min(100, 100 - (stress - 1) * (100 / 9)));
  return Math.round(sleepScore * 0.5 + stressScore * 0.5);
}

export default function InputPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState(initial);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState(null);

  const wellnessPreview = useMemo(() => previewWellness(form), [form]);

  const scatterData = useMemo(
    () => [{ sleep: Number(form.sleep_hours), stress: Number(form.stress_level), name: "You" }],
    [form.sleep_hours, form.stress_level]
  );

  const barPreviewData = useMemo(() => {
    const sleep = Number(form.sleep_hours);
    const stress = Number(form.stress_level);
    return [
      { name: "Sleep", score: Math.max(0, Math.min(100, 100 - Math.abs(sleep - 7.5) * 12)) },
      { name: "Stress", score: Math.max(0, Math.min(100, 100 - (stress - 1) * (100 / 9))) },
    ];
  }, [form.sleep_hours, form.stress_level]);

  function update(key, value) {
    setForm((prev) => ({ ...prev, [key]: value }));
  }

  async function onSubmit(e) {
    e.preventDefault();
    setErr(null);
    setLoading(true);
    try {
      const payload = {
        age: Number(form.age),
        gender: form.gender,
        heart_rate: Number(form.heart_rate),
        body_temperature_c: Number(form.body_temperature_c),
        sleep_hours: Number(form.sleep_hours),
        stress_level: Number(form.stress_level),
        digestion_score: Number(form.digestion_score),
        activity_level: Number(form.activity_level),
      };
      const res = await fetch(apiUrl("/api/predict"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        const t = await res.text();
        throw new Error(t || res.statusText);
      }
      const data = await res.json();
      navigate("/results", { state: { input: payload, result: data } });
    } catch (ex) {
      setErr(
        ex.message ||
          "Could not reach the API. Start the backend: uvicorn app.main:app --reload (from backend/)."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="assess-page">
      <section className="assess-hero">
        <div className="assess-hero-text">
          <p className="eyebrow">Step 1 of 2 · Lifestyle signals</p>
          <h1 className="assess-title">Build your health profile</h1>
          <p className="assess-sub">
            Slide the controls to match your recent week. The model uses these signals only — not a
            clinical diagnosis. A live preview on the right shows stress vs sleep and a quick wellness
            hint.
          </p>
          <ul className="assess-bullets">
            <li>Vitals & rhythm</li>
            <li>Mind & digestion</li>
            <li>Instant chart preview</li>
          </ul>
        </div>
        <div className="assess-hero-panel">
          <div className="preview-card">
            <p className="preview-label">Quick wellness preview</p>
            <div className="wellness-ring" style={{ "--p": `${wellnessPreview}%` }}>
              <span>{wellnessPreview}</span>
            </div>
            <p className="preview-hint">Heuristic mix of sleep + stress balance (demo).</p>
          </div>
        </div>
      </section>

      <div className="assess-layout">
        <form className="assess-form" onSubmit={onSubmit}>
          <div className="form-section">
            <div className="section-head">
              <span className="section-icon" aria-hidden>
                ◎
              </span>
              <div>
                <h2>Profile</h2>
                <p className="section-desc">Demographics used for encoding in the ML pipeline.</p>
              </div>
            </div>
            <div className="form-grid-pro">
              <label className="field-pro">
                <span className="field-label">Age</span>
                <input
                  type="number"
                  min={5}
                  max={120}
                  value={form.age}
                  onChange={(e) => update("age", e.target.value)}
                />
              </label>
              <label className="field-pro">
                <span className="field-label">Gender</span>
                <select value={form.gender} onChange={(e) => update("gender", e.target.value)}>
                  <option value="M">Male</option>
                  <option value="F">Female</option>
                  <option value="Other">Other</option>
                </select>
              </label>
            </div>
          </div>

          <div className="form-section">
            <div className="section-head">
              <span className="section-icon" aria-hidden>
                ♥
              </span>
              <div>
                <h2>Vitals</h2>
                <p className="section-desc">Heart rate and temperature inform the model alongside lifestyle.</p>
              </div>
            </div>
            <div className="slider-stack">
              <label className="slider-field">
                <div className="slider-top">
                  <span>Heart rate</span>
                  <span className="slider-value">{form.heart_rate} bpm</span>
                </div>
                <input
                  type="range"
                  min={40}
                  max={200}
                  value={form.heart_rate}
                  onChange={(e) => update("heart_rate", e.target.value)}
                />
                <div className="slider-ticks">
                  <span>40</span>
                  <span>120</span>
                  <span>200</span>
                </div>
              </label>
              <label className="slider-field">
                <div className="slider-top">
                  <span>Body temperature</span>
                  <span className="slider-value">{form.body_temperature_c} °C</span>
                </div>
                <input
                  type="range"
                  min={35}
                  max={40}
                  step={0.01}
                  value={form.body_temperature_c}
                  onChange={(e) => update("body_temperature_c", e.target.value)}
                />
              </label>
            </div>
          </div>

          <div className="form-section">
            <div className="section-head">
              <span className="section-icon" aria-hidden>
                ☾
              </span>
              <div>
                <h2>Rhythm & stress</h2>
                <p className="section-desc">Sleep and stress are strong drivers in the explainable model view.</p>
              </div>
            </div>
            <div className="slider-stack">
              <label className="slider-field">
                <div className="slider-top">
                  <span>Sleep duration</span>
                  <span className="slider-value">{form.sleep_hours} h</span>
                </div>
                <input
                  type="range"
                  min={2}
                  max={14}
                  step={0.5}
                  value={form.sleep_hours}
                  onChange={(e) => update("sleep_hours", e.target.value)}
                />
              </label>
              <label className="slider-field">
                <div className="slider-top">
                  <span>Stress (1–10)</span>
                  <span className="slider-value">{form.stress_level}</span>
                </div>
                <input
                  type="range"
                  min={1}
                  max={10}
                  value={form.stress_level}
                  onChange={(e) => update("stress_level", e.target.value)}
                />
              </label>
            </div>
          </div>

          <div className="form-section">
            <div className="section-head">
              <span className="section-icon" aria-hidden>
                ☀
              </span>
              <div>
                <h2>Digestion & activity</h2>
                <p className="section-desc">Subjective scores — how you feel lately, not lab tests.</p>
              </div>
            </div>
            <div className="slider-stack">
              <label className="slider-field">
                <div className="slider-top">
                  <span>Digestion score</span>
                  <span className="slider-value">{form.digestion_score}</span>
                </div>
                <input
                  type="range"
                  min={1}
                  max={10}
                  step={0.1}
                  value={form.digestion_score}
                  onChange={(e) => update("digestion_score", e.target.value)}
                />
              </label>
              <label className="slider-field">
                <div className="slider-top">
                  <span>Activity level</span>
                  <span className="slider-value">{form.activity_level}</span>
                </div>
                <input
                  type="range"
                  min={1}
                  max={10}
                  step={0.1}
                  value={form.activity_level}
                  onChange={(e) => update("activity_level", e.target.value)}
                />
              </label>
            </div>
          </div>

          {err && <div className="alert">{err}</div>}

          <div className="form-submit-bar">
            <p className="submit-hint">Next: dosha breakdown, XAI, dashboard & PDF report.</p>
            <button className="btn btn-primary btn-lg" type="submit" disabled={loading}>
              {loading ? "Running model…" : "Analyze & continue"}
            </button>
          </div>
        </form>

        <aside className="assess-side" aria-label="Preview charts">
          <div className="side-card">
            <h3>Stress vs sleep</h3>
            <p className="side-card-desc">Shaded band = informal “comfort” zone (demo).</p>
            <div className="chart-wrap">
              <ResponsiveContainer width="100%" height={220}>
                <ScatterChart margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.08)" />
                  <XAxis
                    type="number"
                    dataKey="sleep"
                    name="Sleep"
                    unit="h"
                    domain={[2, 14]}
                    stroke="#9aa8b8"
                  />
                  <YAxis
                    type="number"
                    dataKey="stress"
                    name="Stress"
                    domain={[1, 10]}
                    stroke="#9aa8b8"
                  />
                  <Tooltip
                    cursor={{ strokeDasharray: "3 3" }}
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
                  <Scatter data={scatterData} fill="#5b8def">
                    {scatterData.map((_, i) => (
                      <Cell key={i} />
                    ))}
                  </Scatter>
                </ScatterChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="side-card">
            <h3>Signal balance</h3>
            <p className="side-card-desc">Sleep vs stress sub-scores (preview).</p>
            <div className="chart-wrap">
              <ResponsiveContainer width="100%" height={180}>
                <BarChart data={barPreviewData} margin={{ top: 8, right: 8, left: -20, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.08)" />
                  <XAxis dataKey="name" stroke="#9aa8b8" />
                  <YAxis domain={[0, 100]} stroke="#9aa8b8" />
                  <Tooltip
                    contentStyle={{ background: "#171e27", border: "1px solid rgba(255,255,255,0.1)" }}
                  />
                  <Bar dataKey="score" radius={[6, 6, 0, 0]}>
                    {barPreviewData.map((_, i) => (
                      <Cell key={i} fill={i % 2 === 0 ? "#3ecf8e" : "#5b8def"} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
}
