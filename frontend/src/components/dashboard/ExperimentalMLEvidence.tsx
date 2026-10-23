import type { CellSummary } from "../../types/api";

interface Props { data: CellSummary["maize_ml"]; }

export function ExperimentalMLEvidence({ data }: Props) {
  if (!data) return null;
  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4 opacity-80">
      <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
        Experimental Maize Occurrence Evidence
      </h3>
      <div className="text-xs text-amber-600 bg-amber-50 border border-amber-200 rounded-lg px-3 py-1.5 mb-2">
        {data.model_quality ? `Model quality: ${data.model_quality.toUpperCase()}` : "WEAK / EXPERIMENTAL"}
      </div>
      <p className="text-[11px] text-slate-500 mb-2">{data.warning}</p>
      {data.evidence !== null && (
        <div className="text-xs">
          <span className="text-slate-500">Evidence value: </span>
          <span className="font-medium">{data.evidence.toFixed(3)}</span>
        </div>
      )}
      {data.available === false && (
        <div className="text-xs text-slate-400">No maize ML evidence for this cell.</div>
      )}
    </div>
  );
}
