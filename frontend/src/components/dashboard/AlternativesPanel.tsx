import { useState } from "react";
import type { LongTermRecommendation, CropComparisonResponse } from "../../types/api";
import { api } from "../../api/client";
import { ScoreBar } from "../common/ScoreBar";

interface Props { data: LongTermRecommendation; cellId: number; }

const CROPS = ["maize", "coconut", "rice", "sorghum", "groundnut", "cotton"];

export function AlternativesPanel({ data, cellId }: Props) {
  const [cropA, setCropA] = useState(data.best_crop);
  const [cropB, setCropB] = useState(data.second_crop);
  const [comparison, setComparison] = useState<CropComparisonResponse | null>(null);
  const [loading, setLoading] = useState(false);

  const handleCompare = async () => {
    setLoading(true);
    try {
      const res = await api.compareCrops(cellId, cropA, cropB);
      setComparison(res);
    } catch { setComparison(null); }
    finally { setLoading(false); }
  };

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4">
      <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">Alternatives & Comparison</h3>
      <div className="space-y-1.5 mb-3">
        {[
          { crop: data.best_crop, score: data.best_score },
          { crop: data.second_crop, score: data.second_score },
          { crop: data.third_crop, score: data.third_score },
        ].map((r, i) => (
          <div key={r.crop} className="flex items-center gap-2">
            <span className="text-xs text-slate-400 w-3">{i + 1}.</span>
            <span className="text-sm font-medium capitalize flex-1">{r.crop}</span>
            <span className="text-xs text-slate-500">{Math.round(r.score * 100)}/100</span>
          </div>
        ))}
      </div>
      <div className="border-t border-slate-100 pt-3">
        <div className="text-xs font-medium text-slate-600 mb-2">Compare Two Crops</div>
        <div className="flex gap-2 mb-2">
          <select value={cropA} onChange={(e) => setCropA(e.target.value)} className="flex-1 text-xs border rounded px-2 py-1">
            {CROPS.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
          <span className="text-xs text-slate-400 self-center">vs</span>
          <select value={cropB} onChange={(e) => setCropB(e.target.value)} className="flex-1 text-xs border rounded px-2 py-1">
            {CROPS.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>
        <button onClick={handleCompare} disabled={loading} className="w-full text-xs font-medium bg-slate-800 text-white rounded-lg px-3 py-1.5 hover:bg-slate-700 disabled:opacity-50">
          {loading ? "Comparing..." : "Compare"}
        </button>
      </div>
      {comparison && (
        <div className="mt-3 pt-3 border-t border-slate-100 text-xs space-y-1">
          <div className="flex justify-between">
            <span className="text-slate-500 capitalize">{comparison.crop_a}</span>
            <span className="font-medium">{Math.round(comparison.score_a * 100)}/100</span>
          </div>
          <div className="flex justify-between">
            <span className="text-slate-500 capitalize">{comparison.crop_b}</span>
            <span className="font-medium">{Math.round(comparison.score_b * 100)}/100</span>
          </div>
          <div className="font-medium text-slate-700">
            {comparison.favors === "equal" ? "Equal" : `Favors ${comparison.favors}`}
            <span className="text-slate-400 ml-1">(diff: {(comparison.difference * 100).toFixed(1)})</span>
          </div>
          {comparison.factors_favoring_a.length > 0 && (
            <div><span className="text-emerald-600">Advantages {comparison.crop_a}:</span> {comparison.factors_favoring_a.join(", ")}</div>
          )}
          {comparison.factors_favoring_b.length > 0 && (
            <div><span className="text-emerald-600">Advantages {comparison.crop_b}:</span> {comparison.factors_favoring_b.join(", ")}</div>
          )}
          {comparison.shared_limitations.length > 0 && (
            <div><span className="text-amber-600">Shared:</span> {comparison.shared_limitations.join(", ")}</div>
          )}
        </div>
      )}
    </div>
  );
}
