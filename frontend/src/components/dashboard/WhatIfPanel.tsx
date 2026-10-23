import { useState } from "react";
import type { WhatIfResponse } from "../../types/api";
import { api } from "../../api/client";

const VARS = [
  { key: "soil_ph", label: "Soil pH", min: 3, max: 9, step: 0.1 },
  { key: "rainfall", label: "Rainfall (mm)", min: 200, max: 2000, step: 50 },
  { key: "slope", label: "Slope (deg)", min: 0, max: 30, step: 0.5 },
];

interface Props { cellId: number; currentCrop: string; }

export function WhatIfPanel({ cellId, currentCrop }: Props) {
  const [crop, setCrop] = useState(currentCrop);
  const [varKey, setVarKey] = useState("soil_ph");
  const [value, setValue] = useState(6.5);
  const [result, setResult] = useState<WhatIfResponse | null>(null);
  const [loading, setLoading] = useState(false);

  const selected = VARS.find((v) => v.key === varKey)!;

  const handleSubmit = async () => {
    setLoading(true);
    try {
      const res = await api.whatIf(cellId, crop, { [varKey]: value });
      setResult(res);
    } catch { setResult(null); }
    finally { setLoading(false); }
  };

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4">
      <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">What-If Analysis</h3>
      <div className="space-y-2 mb-3">
        <select value={crop} onChange={(e) => setCrop(e.target.value)} className="w-full text-xs border rounded px-2 py-1">
          {["maize", "coconut", "rice", "sorghum", "groundnut", "cotton"].map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
        <select value={varKey} onChange={(e) => { setVarKey(e.target.value); setResult(null); }} className="w-full text-xs border rounded px-2 py-1">
          {VARS.map((v) => <option key={v.key} value={v.key}>{v.label}</option>)}
        </select>
        <div className="flex items-center gap-2">
          <input type="range" min={selected.min} max={selected.max} step={selected.step} value={value}
            onChange={(e) => setValue(parseFloat(e.target.value))} className="flex-1" />
          <span className="text-xs font-medium w-16 text-right">{value.toFixed(1)}</span>
        </div>
      </div>
      <button onClick={handleSubmit} disabled={loading} className="w-full text-xs font-medium bg-slate-800 text-white rounded-lg px-3 py-1.5 hover:bg-slate-700 disabled:opacity-50">
        {loading ? "Evaluating..." : "Run Scenario"}
      </button>
      {result && (
        <div className="mt-3 pt-3 border-t border-slate-100 text-xs space-y-1">
          <div className="flex justify-between"><span className="text-slate-500">Original</span><span className="font-medium">{Math.round(result.original.agronomic_score * 100)}/100</span></div>
          <div className="flex justify-between"><span className="text-slate-500">Scenario</span><span className="font-medium">{Math.round(result.scenario.agronomic_score * 100)}/100</span></div>
          <div className="flex justify-between"><span className="text-slate-500">Change</span><span className={`font-medium ${result.difference > 0 ? "text-emerald-600" : result.difference < 0 ? "text-red-600" : ""}`}>{result.difference > 0 ? "+" : ""}{(result.difference * 100).toFixed(1)}</span></div>
          <div className="text-slate-500 mt-1">{result.interpretation}</div>
          <div className="text-amber-600 text-[10px] mt-1">{result.warning}</div>
        </div>
      )}
    </div>
  );
}
