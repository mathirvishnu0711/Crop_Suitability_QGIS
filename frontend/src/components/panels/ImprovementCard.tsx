import { useState } from "react";
import type { ImprovementResponse } from "../../types/api";
import { api } from "../../api/client";

const CROPS = ["maize", "coconut", "rice", "sorghum", "groundnut", "cotton"];

const CATEGORY_META: Record<string, { label: string; color: string; class: string }> = {
  manageable: {
    label: "Manageable",
    color: "var(--col-crop)",
    class: "manageable",
  },
  conditionally_manageable: {
    label: "Conditional",
    color: "var(--col-harvest)",
    class: "conditionally_manageable",
  },
  structural: {
    label: "Fixed",
    color: "var(--col-text-4)",
    class: "structural",
  },
};

interface Props { cellId: number; currentCrop: string }

export function ImprovementCard({ cellId, currentCrop }: Props) {
  const [crop, setCrop] = useState(currentCrop);
  const [result, setResult] = useState<ImprovementResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleLoad = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.improvements(cellId, crop);
      setResult(res);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Analysis failed");
      setResult(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card">
      <div className="card-header">
        <div className="card-title-section">
          <div className="card-title-icon green">📈</div>
          <span className="card-title">Improvement Potential</span>
        </div>
      </div>

      <div style={{ display: "flex", gap: 8, marginBottom: 12, alignItems: "center" }}>
        <select id="improvement-crop" value={crop} onChange={(e) => setCrop(e.target.value)} className="ag-select" style={{ flex: 1 }}>
          {CROPS.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
        <button id="btn-analyze-improvement" onClick={handleLoad} disabled={loading} className="btn-primary" style={{ whiteSpace: "nowrap" }}>
          {loading ? "…" : "Analyze"}
        </button>
      </div>

      {error && <div className="alert-strip red" style={{ marginBottom: 8 }}>{error}</div>}

      {result && (
        <div>
          {/* Score summary */}
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", background: "var(--col-surface)", border: "1px solid var(--col-border-light)", borderRadius: 8, padding: "8px 12px", marginBottom: 10 }}>
            <div>
              <div style={{ fontSize: 10, fontWeight: 600, color: "var(--col-text-4)", textTransform: "uppercase", letterSpacing: "0.4px" }}>Current Score</div>
              <div style={{ fontSize: 22, fontWeight: 800, fontFamily: "var(--font-mono)", color: "var(--col-text)" }}>
                {Math.round(result.current_agro_score * 100)}
                <span style={{ fontSize: 11, fontWeight: 500, color: "var(--col-text-4)", marginLeft: 3 }}>/100</span>
              </div>
            </div>
            {result.total_manageable_gain > 0 && (
              <div style={{ textAlign: "right" }}>
                <div style={{ fontSize: 10, fontWeight: 600, color: "var(--col-text-4)", textTransform: "uppercase", letterSpacing: "0.4px" }}>Potential Gain</div>
                <div style={{ fontSize: 18, fontWeight: 800, fontFamily: "var(--font-mono)", color: "var(--col-crop)" }}>
                  +{(result.total_manageable_gain * 100).toFixed(1)}
                </div>
              </div>
            )}
          </div>

          {/* Improvement items */}
          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            {result.improvement_potential.map((item) => {
              const meta = CATEGORY_META[item.category] || CATEGORY_META.structural;
              return (
                <div key={item.component} className={`improvement-item ${meta.class}`} style={{ display: "flex", flexDirection: "column", gap: 6, padding: "12px" }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 6, fontSize: 11, fontWeight: 700, textTransform: "uppercase" }}>
                    <span style={{ color: "var(--col-text)" }}>{item.component}</span>
                    <span style={{ color: "var(--col-border)", fontSize: 14 }}>→</span>
                    <span style={{ color: meta.color }}>{meta.label}</span>
                    <span style={{ marginLeft: "auto", fontSize: 11, fontWeight: 700, color: meta.color }}>{Math.round(item.current_score * 100)}/100</span>
                  </div>
                  
                  <div style={{ display: "flex", alignItems: "flex-start", gap: 6 }}>
                    <span style={{ color: "var(--col-border)", marginTop: 1, fontSize: 14 }}>→</span>
                    <div style={{ flex: 1, fontSize: 11.5, color: "var(--col-text-2)", lineHeight: 1.4 }}>{item.practical_action}</div>
                  </div>
                  
                  {item.theoretical_gain > 0 && (
                    <div style={{ display: "flex", alignItems: "flex-start", gap: 6 }}>
                      <span style={{ color: "var(--col-border)", marginTop: 1, fontSize: 14 }}>→</span>
                      <div style={{ flex: 1, fontSize: 10.5, fontWeight: 700, color: meta.color }}>
                        Expected Model Potential: +{(item.theoretical_gain * 100).toFixed(1)} pts
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>

          {/* Assessment */}
          <div style={{ marginTop: 10 }}>
            <div className="divider" />
            <div style={{ fontSize: 12, fontWeight: 600, color: "var(--col-text-2)", lineHeight: 1.4, marginBottom: 4 }}>
              {result.assessment}
            </div>
            {result.warning && (
              <div style={{ fontSize: 10.5, color: "var(--col-harvest)", lineHeight: 1.4 }}>{result.warning}</div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
