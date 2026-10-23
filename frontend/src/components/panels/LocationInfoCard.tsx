import { motion } from "framer-motion";
import type { CellSummary } from "../../types/api";
import { useReducedMotion } from "../../hooks/useReducedMotion";

interface Props { data: CellSummary }

export function LocationInfoCard({ data }: Props) {
  const { location } = data;
  const reducedMotion = useReducedMotion();

  return (
    <motion.div
      className="card card-sm"
      initial={reducedMotion ? {} : { opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: reducedMotion ? 0 : 0.28, ease: "easeOut" }}
    >
      <div className="card-header" style={{ marginBottom: 8 }}>
        <div className="card-title-section">
          <div className="card-title-icon green">📍</div>
          <span className="card-title">Selected Location</span>
        </div>
        <span style={{
          fontSize: 10, color: "var(--col-crop)", fontWeight: 600,
          background: "var(--col-crop-muted)", padding: "2px 7px", borderRadius: 99,
        }}>
          Coimbatore District
        </span>
      </div>

      <div className="location-grid">
        {[
          { label: "Latitude",        value: `${location.latitude.toFixed(4)}°N` },
          { label: "Longitude",       value: `${location.longitude.toFixed(4)}°E` },
          { label: "Cell ID",         value: String(location.cell_id) },
          { label: "Grid Resolution", value: `${location.resolution_m}m` },
        ].map(({ label, value }) => (
          <div key={label} className="location-cell">
            <div className="location-cell-label">{label}</div>
            <div className="location-cell-value">{value}</div>
          </div>
        ))}
      </div>
    </motion.div>
  );
}
