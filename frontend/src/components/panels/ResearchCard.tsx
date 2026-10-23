import type { CellSummary } from "../../types/api";

interface Props { data: CellSummary["maize_ml"] }

export function ResearchCard({ data }: Props) {
  if (!data) return null;

  return (
    <div className="card">
      {/* Header with clear experimental label */}
      <div style={{ display: "flex", alignItems: "flex-start", justifyContent: "space-between", gap: 8, marginBottom: 10 }}>
        <div className="card-title-section">
          <div className="card-title-icon amber">⚗</div>
          <span className="card-title">Maize Occurrence Model</span>
        </div>
        <span className="research-badge">⚠ Experimental</span>
      </div>

      {/* Prominent disclaimer */}
      <div className="alert-strip amber" style={{ marginBottom: 10 }}>
        <div style={{ fontWeight: 700, marginBottom: 2, fontSize: 11 }}>
          Not used for primary recommendation
        </div>
        <div style={{ fontSize: 11, lineHeight: 1.45 }}>
          This is an experimental ML model trained on species occurrence data.
          Results are indicative only and do not replace the primary agronomic suitability assessment.
        </div>
      </div>

      {/* Model quality */}
      <div style={{
        display: "flex", alignItems: "center", justifyContent: "space-between",
        background: "var(--col-surface)", border: "1px solid var(--col-border-light)",
        borderRadius: 8, padding: "8px 12px", marginBottom: 10,
      }}>
        <div>
          <div style={{ fontSize: 10, fontWeight: 600, color: "var(--col-text-4)", textTransform: "uppercase", letterSpacing: "0.4px", marginBottom: 2 }}>
            Model Quality
          </div>
          <div style={{ fontSize: 13, fontWeight: 700, color: "var(--col-harvest)", textTransform: "uppercase" }}>
            {data.model_quality || "WEAK / EXPERIMENTAL"}
          </div>
        </div>
        {data.evidence !== null && (
          <div style={{ textAlign: "right" }}>
            <div style={{ fontSize: 10, fontWeight: 600, color: "var(--col-text-4)", textTransform: "uppercase", letterSpacing: "0.4px", marginBottom: 2 }}>
              Evidence Value
            </div>
            <div style={{ fontSize: 20, fontWeight: 800, fontFamily: "var(--font-mono)", color: "var(--col-text-2)" }}>
              {data.evidence.toFixed(3)}
            </div>
          </div>
        )}
      </div>

      {/* Availability note */}
      {data.available === false && (
        <div style={{ fontSize: 11.5, color: "var(--col-text-4)", fontStyle: "italic" }}>
          No maize ML evidence available for this grid cell.
        </div>
      )}

      {/* Warning text */}
      {data.warning && (
        <div style={{ fontSize: 11, color: "var(--col-text-3)", lineHeight: 1.45 }}>{data.warning}</div>
      )}

      <div style={{ marginTop: 10, paddingTop: 8, borderTop: "1px solid var(--col-border-light)", fontSize: 10, color: "var(--col-text-4)", lineHeight: 1.4 }}>
        Advanced Analysis · For research purposes only · Phase 13A
      </div>
    </div>
  );
}
