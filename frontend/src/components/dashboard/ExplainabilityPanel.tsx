import type { Explanation } from "../../types/api";
import { ScoreBar } from "../common/ScoreBar";

interface Props { data: Explanation; }

const COMP_COLORS: Record<string, string> = {
  "Soil pH": "emerald", Rainfall: "blue", "Soil Texture": "amber", Slope: "purple", Temperature: "red",
};

export function ExplainabilityPanel({ data }: Props) {
  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4">
      <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">Why {data.best_crop}?</h3>
      {data.strongest_factors.length > 0 && (
        <div className="mb-2">
          <div className="text-xs font-medium text-emerald-600 mb-1">Strongest Factors</div>
          {data.strongest_factors.map((f) => (
            <div key={f} className="text-xs text-slate-600 flex items-center gap-1">
              <span className="text-emerald-500">&#9650;</span> {f}
            </div>
          ))}
        </div>
      )}
      {data.limiting_factors.length > 0 && (
        <div className="mb-3">
          <div className="text-xs font-medium text-red-600 mb-1">Limiting Factors</div>
          {data.limiting_factors.map((f) => (
            <div key={f} className="text-xs text-slate-600 flex items-center gap-1">
              <span className="text-red-400">&#9660;</span> {f}
            </div>
          ))}
        </div>
      )}
      <div className="text-xs font-medium text-slate-600 mb-1">Component Scores</div>
      <div className="space-y-1.5">
        {Object.entries(data.component_scores).map(([name, score]) => (
          <ScoreBar key={name} score={score ?? 0} label={name} color={COMP_COLORS[name] || "emerald"} />
        ))}
      </div>
    </div>
  );
}
