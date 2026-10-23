import type { SeasonalRecommendation } from "../../types/api";
import { ScoreBar } from "../common/ScoreBar";

interface Props { data: SeasonalRecommendation; }

export function SeasonalStatus({ data }: Props) {
  const crops = Object.entries(data.crops);
  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4">
      <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">Seasonal Status</h3>
      <div className="text-xs text-slate-400 mb-3">September 2026</div>
      <div className="space-y-2">
        {crops.map(([name, info]) => (
          <div key={name} className="flex items-center gap-2">
            <div className={`w-2 h-2 rounded-full ${info.plant_now_eligible ? "bg-emerald-500" : "bg-slate-300"}`} />
            <span className="text-sm font-medium capitalize flex-1">{name}</span>
            {info.seasonal_score !== null && (
              <span className="text-xs text-slate-500">{Math.round(info.seasonal_score * 100)}</span>
            )}
          </div>
        ))}
      </div>
      <div className="mt-3 pt-2 border-t border-slate-100 text-xs text-slate-400 space-y-0.5">
        <div>Rainfall observed: Jan-Aug 2026</div>
        <div>Temperature observed: Jan-Jul 2026</div>
        <div>September assessment: CLIMATOLOGY-BASED</div>
      </div>
    </div>
  );
}
