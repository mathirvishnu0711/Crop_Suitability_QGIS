import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import type { WhatIfResponse, EnvironmentData } from "../../types/api";
import { api } from "../../api/client";

const VARS = [
  { key: "soil_ph", envKey: "soil_ph", label: "Soil pH", min: 3, max: 9, step: 0.1, unit: "pH" },
  { key: "rainfall", envKey: "rainfall_annual_mean", label: "Rainfall", min: 200, max: 2000, step: 50, unit: "mm/yr" },
  { key: "slope", envKey: "slope_mean", label: "Slope", min: 0, max: 30, step: 0.5, unit: "°" },
];

const CROPS = ["maize", "coconut", "rice", "sorghum", "groundnut", "cotton"];

interface Props { cellId: number; currentCrop: string; environment: EnvironmentData }

export function WhatIfCard({ cellId, currentCrop, environment }: Props) {
  const [crop, setCrop] = useState(currentCrop);
  const [varKey, setVarKey] = useState("soil_ph");
  const selected = VARS.find((v) => v.key === varKey)!;
  
  // Initialize value from environment if available, otherwise mid-range
  const envVal = (environment as any)[selected.envKey];
  const initialValue = typeof envVal === "number" ? envVal : (selected.min + selected.max) / 2;
  
  const [value, setValue] = useState(initialValue);
  const [result, setResult] = useState<WhatIfResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Update value when variable changes
  useEffect(() => {
    const val = (environment as any)[selected.envKey];
    setValue(typeof val === "number" ? val : (selected.min + selected.max) / 2);
    setResult(null);
  }, [varKey, environment, selected.envKey, selected.min, selected.max]);

  const handleSubmit = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.whatIf(cellId, crop, { [varKey]: value });
      setResult(res);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Scenario failed");
      setResult(null);
    } finally {
      setLoading(false);
    }
  };

  const diff = result ? result.difference : null;
  const originalValue = typeof envVal === "number" ? envVal : null;

  return (
    <div className="card" style={{ display: "flex", flexDirection: "column", gap: 12 }}>
      <div className="card-header" style={{ marginBottom: 0 }}>
        <div className="card-title-section">
          <div className="card-title-icon amber">⚡</div>
          <span className="card-title">What-If Scenario</span>
        </div>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
        <div>
          <div style={{ fontSize: 9.5, fontWeight: 700, color: "var(--col-text-4)", textTransform: "uppercase", marginBottom: 4 }}>Crop</div>
          <select id="whatif-crop" value={crop} onChange={(e) => { setCrop(e.target.value); setResult(null); }} className="ag-select" style={{ fontSize: 11, padding: "4px 8px" }}>
            {CROPS.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>
        <div>
          <div style={{ fontSize: 9.5, fontWeight: 700, color: "var(--col-text-4)", textTransform: "uppercase", marginBottom: 4 }}>Factor</div>
          <select id="whatif-variable" value={varKey} onChange={(e) => setVarKey(e.target.value)} className="ag-select" style={{ fontSize: 11, padding: "4px 8px" }}>
            {VARS.map((v) => <option key={v.key} value={v.key}>{v.label}</option>)}
          </select>
        </div>
      </div>

      <div style={{ background: "var(--col-surface)", padding: "12px 12px 16px", borderRadius: 8, border: "1px solid var(--col-border-light)" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
          <div style={{ fontSize: 10, fontWeight: 600, color: "var(--col-text-4)" }}>{selected.label}</div>
          <div style={{ fontSize: 13, fontWeight: 800, fontFamily: "var(--font-mono)", color: "var(--col-crop)" }}>
            {value.toFixed(1)} <span style={{ fontSize: 9.5, fontWeight: 500, color: "var(--col-text-4)" }}>{selected.unit}</span>
          </div>
        </div>
        
        <div style={{ position: "relative", padding: "0 8px" }}>
          <input
            id="whatif-slider"
            type="range"
            className="whatif-slider"
            min={selected.min}
            max={selected.max}
            step={selected.step}
            value={value}
            onChange={(e) => setValue(parseFloat(e.target.value))}
            style={{ width: "100%", position: "relative", zIndex: 10 }}
          />
          {originalValue !== null && (
            <div style={{
              position: "absolute",
              top: 8,
              left: `calc(8px + ${(originalValue - selected.min) / (selected.max - selected.min)} * (100% - 16px))`,
              width: 2, height: 8, background: "var(--col-text-4)", transform: "translateX(-50%)", zIndex: 5
            }}>
              <div style={{ position: "absolute", top: 10, left: "50%", transform: "translateX(-50%)", fontSize: 8.5, color: "var(--col-text-4)", fontWeight: 600 }}>CUR</div>
            </div>
          )}
        </div>
        <div style={{ display: "flex", justifyContent: "space-between", fontSize: 9.5, color: "var(--col-text-4)", marginTop: 6, padding: "0 4px" }}>
          <span>{selected.min} {selected.unit}</span>
          <span>{selected.max} {selected.unit}</span>
        </div>
      </div>

      <button id="btn-run-scenario" onClick={handleSubmit} disabled={loading} className="btn-primary" style={{ width: "100%" }}>
        {loading ? <><span className="loading-spinner" style={{ width: 11, height: 11 }} /> Evaluating…</> : "Run Scenario"}
      </button>

      {error && <div className="alert-strip red">{error}</div>}

      <AnimatePresence mode="wait">
        {result && (
          <motion.div
            key={result.difference}
            initial={{ opacity: 0, y: 5 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.3 }}
          >
            <div className="divider" style={{ margin: "12px 0" }} />
            
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", background: "var(--col-surface)", padding: 12, borderRadius: 8, border: "1px solid var(--col-border-light)", marginBottom: 8 }}>
              <div style={{ flex: 1, textAlign: "center" }}>
                <div style={{ fontSize: 9, fontWeight: 700, color: "var(--col-text-4)", textTransform: "uppercase" }}>Current Score</div>
                <div style={{ fontSize: 16, fontWeight: 800, fontFamily: "var(--font-mono)", color: "var(--col-text-2)" }}>{Math.round(result.original.agronomic_score * 100)}</div>
                <div style={{ fontSize: 9.5, color: "var(--col-text-3)", marginTop: 2 }}>{originalValue !== null ? originalValue.toFixed(1) : "—"} {selected.unit}</div>
              </div>
              
              <div style={{ padding: "0 10px", display: "flex", flexDirection: "column", alignItems: "center" }}>
                <div style={{ fontSize: 14, color: "var(--col-border)" }}>→</div>
                {diff !== null && diff !== 0 && (
                  <motion.div
                    initial={{ scale: 0.5, opacity: 0 }}
                    animate={{ scale: 1, opacity: 1 }}
                    className={`diff-${diff > 0 ? "positive" : "negative"}`}
                    style={{ fontSize: 11, fontWeight: 800, fontFamily: "var(--font-mono)", marginTop: 4 }}
                  >
                    {diff > 0 ? "+" : ""}{(diff * 100).toFixed(1)}
                  </motion.div>
                )}
              </div>
              
              <div style={{ flex: 1, textAlign: "center" }}>
                <div style={{ fontSize: 9, fontWeight: 700, color: "var(--col-crop)", textTransform: "uppercase" }}>Scenario Score</div>
                <div style={{ fontSize: 16, fontWeight: 800, fontFamily: "var(--font-mono)", color: "var(--col-crop)" }}>{Math.round(result.scenario.agronomic_score * 100)}</div>
                <div style={{ fontSize: 9.5, color: "var(--col-crop)", marginTop: 2 }}>{value.toFixed(1)} {selected.unit}</div>
              </div>
            </div>

            <div style={{ fontSize: 11, color: "var(--col-text-2)", lineHeight: 1.4, textAlign: "center", marginBottom: 6 }}>
              {result.interpretation}
            </div>
            
            <div style={{ fontSize: 9.5, color: "var(--col-text-4)", fontStyle: "italic", textAlign: "center", marginTop: 8 }}>
              Scenario analysis reflects the project suitability model, not a guaranteed field outcome.
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
