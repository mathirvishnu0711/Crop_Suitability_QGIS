import type { LongTermRecommendation } from "../../types/api";
import { ScoreBar } from "../common/ScoreBar";
import { ConfidenceBadge } from "../common/ConfidenceBadge";

interface Props { data: LongTermRecommendation; }

const CROP_COLORS: Record<string, string> = {
  maize: "emerald", coconut: "purple", rice: "blue", sorghum: "amber", groundnut: "orange", cotton: "pink",
};

export function CropRanking({ data }: Props) {
  const ranking = [
    { crop: data.best_crop, score: data.best_score },
    { crop: data.second_crop, score: data.second_score },
    { crop: data.third_crop, score: data.third_score },
  ];

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4">
      <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">Long-term Recommendation</h3>
      <div className="space-y-3">
        {ranking.map((r, i) => (
          <div key={r.crop} className="flex items-center gap-3">
            <span className={`text-xs font-bold w-5 h-5 rounded-full flex items-center justify-center text-white ${
              i === 0 ? "bg-emerald-500" : i === 1 ? "bg-slate-400" : "bg-slate-300"
            }`}>{i + 1}</span>
            <div className="flex-1">
              <div className="flex items-center gap-2 mb-0.5">
                <span className="text-sm font-semibold capitalize">{r.crop}</span>
                <span className="text-xs text-slate-500">{Math.round(r.score * 100)}/100</span>
              </div>
              <ScoreBar score={r.score} color={CROP_COLORS[r.crop] || "emerald"} />
            </div>
          </div>
        ))}
      </div>
      <div className="mt-3 pt-3 border-t border-slate-100 flex items-center justify-between text-xs">
        <span className="text-slate-500">Confidence</span>
        <ConfidenceBadge confidence={data.ranking_confidence} />
      </div>
      {data.ranking_margin < 0.05 && (
        <div className="mt-2 text-xs text-amber-600 bg-amber-50 border border-amber-200 rounded-lg px-3 py-1.5">
          Top crops are closely matched under the current agronomic criteria.
        </div>
      )}
    </div>
  );
}
