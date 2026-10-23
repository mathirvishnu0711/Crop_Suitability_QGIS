import type { PlantNowRecommendation } from "../../types/api";

interface Props { data: PlantNowRecommendation; }

export function PlantNowCard({ data }: Props) {
  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4">
      <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">Plant Now</h3>
      <p className="text-sm text-slate-700 mb-3">{data.recommendation}</p>
      {data.annual_crop_available_now && (
        <div className="flex items-center gap-1.5 text-xs text-emerald-600 mb-1">
          <div className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
          Annual crop available: <strong className="capitalize">{data.annual_crop_available_now}</strong>
        </div>
      )}
      {data.perennial_option && (
        <div className="flex items-center gap-1.5 text-xs text-purple-600">
          <div className="w-1.5 h-1.5 rounded-full bg-purple-500" />
          Perennial: <strong className="capitalize">{data.perennial_option}</strong> (establishment window active)
        </div>
      )}
      <div className="mt-3 pt-2 border-t border-slate-100">
        <div className="text-xs font-medium text-slate-500 mb-1">Next Windows</div>
        <div className="grid grid-cols-2 gap-1">
          {Object.entries(data.next_windows).map(([crop, window]) => (
            <div key={crop} className="text-xs">
              <span className="text-slate-500 capitalize">{crop}: </span>
              <span className="font-medium">{window}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
