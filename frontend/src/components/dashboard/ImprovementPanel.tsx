import { useState } from "react";
import type { ImprovementResponse } from "../../types/api";
import { api } from "../../api/client";

interface Props { cellId: number; currentCrop: string; }

const CATEGORY_COLORS: Record<string, string> = {
  manageable: "bg-emerald-50 text-emerald-700 border-emerald-200",
  conditionally_manageable: "bg-amber-50 text-amber-700 border-amber-200",
  structural: "bg-slate-50 text-slate-600 border-slate-200",
};

export function ImprovementPanel({ cellId, currentCrop }: Props) {
  const [crop, setCrop] = useState(currentCrop);
  const [result, setResult] = useState<ImprovementResponse | null>(null);
  const [loading, setLoading] = useState(false);

  const handleLoad = async () => {
    setLoading(true);
    try {
      const res = await api.improvements(cellId, crop);
      setResult(res);
    } catch { setResult(null); }
    finally { setLoading(false); }
  };

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4">
      <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">Improvement Potential</h3>
      <div className="flex gap-2 mb-3">
        <select value={crop} onChange={(e) => setCrop(e.target.value)} className="flex-1 text-xs border rounded px-2 py-1">
          {["maize", "coconut", "rice", "sorghum", "groundnut", "cotton"].map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
        <button onClick={handleLoad} disabled={loading} className="text-xs font-medium bg-slate-800 text-white rounded-lg px-3 py-1 hover:bg-slate-700 disabled:opacity-50">
          {loading ? "..." : "Analyze"}
        </button>
      </div>
      {result && (
        <div className="text-xs space-y-2">
          <div className="font-medium text-slate-700">Current Score: {Math.round(result.current_agro_score * 100)}/100</div>
          {result.improvement_potential.map((item) => (
            <div key={item.component} className={`rounded-lg border px-3 py-2 ${CATEGORY_COLORS[item.category] || CATEGORY_COLORS.structural}`}>
              <div className="flex justify-between font-medium">
                <span>{item.component}</span>
                <span>{Math.round(item.current_score * 100)}/100</span>
              </div>
              <div className="text-[10px] opacity-75">{item.practical_action}</div>
              {item.theoretical_gain > 0 && (
                <div className="text-[10px] mt-0.5">Theoretical gain: +{(item.theoretical_gain * 100).toFixed(1)}</div>
              )}
            </div>
          ))}
          <div className="pt-2 border-t border-slate-100">
            <div className="font-medium text-slate-700">{result.assessment}</div>
            <div className="text-[10px] text-amber-600 mt-1">{result.warning}</div>
          </div>
        </div>
      )}
    </div>
  );
}
