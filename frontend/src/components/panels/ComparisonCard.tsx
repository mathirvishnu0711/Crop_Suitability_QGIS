import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import type { LongTermRecommendation, CropComparisonResponse } from "../../types/api";
import { api } from "../../api/client";
import { CropIcon } from "../common/CropIcon";

interface Props { data: LongTermRecommendation; cellId: number }

const CROPS = ["maize", "coconut", "rice", "sorghum", "groundnut", "cotton"];

export function ComparisonCard({ data, cellId }: Props) {
  const [cropA, setCropA] = useState(data.best_crop);
  const [cropB, setCropB] = useState(data.second_crop);
  const [comparison, setComparison] = useState<CropComparisonResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleCompare = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.compareCrops(cellId, cropA, cropB);
      setComparison(res);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Comparison failed");
      setComparison(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card" style={{ display: "flex", flexDirection: "column", gap: 12 }}>
      <div className="card-header" style={{ marginBottom: 0 }}>
        <div className="card-title-section">
          <div className="card-title-icon blue">⚖</div>
          <span className="card-title">Compare Crops</span>
        </div>
      </div>

      {/* Visual Workspace: Top Cards */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "stretch", gap: 8 }}>
        {/* Crop A Card */}
        <div style={{ flex: 1, background: "var(--col-surface)", border: "1px solid var(--col-border-light)", borderRadius: 12, padding: "12px 8px", display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>
          <div style={{ width: 36, height: 36, borderRadius: "50%", background: "rgba(45, 154, 95, 0.15)", display: "flex", alignItems: "center", justifyContent: "center" }}>
            <CropIcon crop={cropA} />
          </div>
          <select value={cropA} onChange={(e) => setCropA(e.target.value)} className="ag-select" style={{ fontSize: 11, padding: "4px 8px", backgroundPosition: "right 6px center" }}>
            {CROPS.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
          {comparison && (
            <motion.div initial={{ opacity: 0, scale: 0.8 }} animate={{ opacity: 1, scale: 1 }} className="hero-score-num" style={{ fontSize: 18, color: "var(--col-crop)" }}>
              {Math.round(comparison.score_a * 100)}
            </motion.div>
          )}
        </div>

        <div style={{ display: "flex", alignItems: "center", fontWeight: 800, fontSize: 11, color: "var(--col-text-4)" }}>VS</div>

        {/* Crop B Card */}
        <div style={{ flex: 1, background: "var(--col-surface)", border: "1px solid var(--col-border-light)", borderRadius: 12, padding: "12px 8px", display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>
          <div style={{ width: 36, height: 36, borderRadius: "50%", background: "rgba(29, 111, 164, 0.15)", display: "flex", alignItems: "center", justifyContent: "center" }}>
            <CropIcon crop={cropB} />
          </div>
          <select value={cropB} onChange={(e) => setCropB(e.target.value)} className="ag-select" style={{ fontSize: 11, padding: "4px 8px", backgroundPosition: "right 6px center" }}>
            {CROPS.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
          {comparison && (
            <motion.div initial={{ opacity: 0, scale: 0.8 }} animate={{ opacity: 1, scale: 1 }} className="hero-score-num" style={{ fontSize: 18, color: "var(--col-irrigation)" }}>
              {Math.round(comparison.score_b * 100)}
            </motion.div>
          )}
        </div>
      </div>

      <button onClick={handleCompare} disabled={loading} className="btn-primary" style={{ width: "100%" }}>
        {loading ? <><span className="loading-spinner" style={{ width: 11, height: 11 }} /> Simulating…</> : "Run Comparison"}
      </button>

      {error && <div className="alert-strip red">{error}</div>}

      <AnimatePresence mode="wait">
        {comparison && (
          <motion.div
            key={`${comparison.crop_a}-${comparison.crop_b}`}
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.3 }}
            style={{ overflow: "hidden" }}
          >
            <div className="divider" style={{ margin: "12px 0" }} />
            
            <div style={{ fontSize: 11, fontWeight: 600, color: "var(--col-text-3)", marginBottom: 12, textAlign: "center" }}>
              FACTOR PROFILE COMPARISON
            </div>

            <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
              {Object.entries(comparison.component_comparison).map(([factor, scores], idx) => (
                <div key={factor}>
                  <div style={{ display: "flex", justifyContent: "space-between", fontSize: 10, fontWeight: 700, color: "var(--col-text-4)", textTransform: "uppercase", marginBottom: 4 }}>
                    <span>{factor.replace(/_/g, " ")}</span>
                  </div>
                  
                  {/* Crop A Bar */}
                  <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 3 }}>
                    <div style={{ width: 12, height: 12, borderRadius: "50%", background: "var(--col-crop-subtle)", display: "flex", alignItems: "center", justifyContent: "center" }}>
                      <span style={{ fontSize: 8, color: "var(--col-crop)" }}>A</span>
                    </div>
                    <div style={{ flex: 1, height: 6, background: "var(--col-surface-2)", borderRadius: 4 }}>
                      <motion.div
                        initial={{ width: 0 }}
                        animate={{ width: `${Math.max(0, Math.min(1, scores.crop_a)) * 100}%` }}
                        transition={{ duration: 0.5, delay: idx * 0.05 }}
                        style={{ height: "100%", background: "var(--col-crop)", borderRadius: 4 }}
                      />
                    </div>
                    <span style={{ fontSize: 10, width: 24, textAlign: "right", fontFamily: "var(--font-mono)", color: "var(--col-text-2)" }}>{Math.round(scores.crop_a * 100)}</span>
                  </div>

                  {/* Crop B Bar */}
                  <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                    <div style={{ width: 12, height: 12, borderRadius: "50%", background: "var(--col-irrigation-subtle)", display: "flex", alignItems: "center", justifyContent: "center" }}>
                      <span style={{ fontSize: 8, color: "var(--col-irrigation)" }}>B</span>
                    </div>
                    <div style={{ flex: 1, height: 6, background: "var(--col-surface-2)", borderRadius: 4 }}>
                      <motion.div
                        initial={{ width: 0 }}
                        animate={{ width: `${Math.max(0, Math.min(1, scores.crop_b)) * 100}%` }}
                        transition={{ duration: 0.5, delay: idx * 0.05 }}
                        style={{ height: "100%", background: "var(--col-irrigation)", borderRadius: 4 }}
                      />
                    </div>
                    <span style={{ fontSize: 10, width: 24, textAlign: "right", fontFamily: "var(--font-mono)", color: "var(--col-text-2)" }}>{Math.round(scores.crop_b * 100)}</span>
                  </div>
                </div>
              ))}
            </div>

            {(comparison.factors_favoring_a.length > 0 || comparison.factors_favoring_b.length > 0) && (
              <div style={{ marginTop: 16, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8, background: "var(--col-surface)", padding: 10, borderRadius: 8, border: "1px solid var(--col-border-light)" }}>
                <div>
                  <div style={{ fontSize: 9.5, fontWeight: 700, color: "var(--col-crop)", textTransform: "uppercase", marginBottom: 4 }}>Favors {comparison.crop_a}</div>
                  <div style={{ fontSize: 10.5, color: "var(--col-text-3)", lineHeight: 1.4 }}>{comparison.factors_favoring_a.join(", ") || "—"}</div>
                </div>
                <div>
                  <div style={{ fontSize: 9.5, fontWeight: 700, color: "var(--col-irrigation)", textTransform: "uppercase", marginBottom: 4 }}>Favors {comparison.crop_b}</div>
                  <div style={{ fontSize: 10.5, color: "var(--col-text-3)", lineHeight: 1.4 }}>{comparison.factors_favoring_b.join(", ") || "—"}</div>
                </div>
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
