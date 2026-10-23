import { motion } from "framer-motion";
import type { SeasonalRecommendation, PlantNowRecommendation } from "../../types/api";
import { useReducedMotion } from "../../hooks/useReducedMotion";
import { PlantingTimeline } from "./PlantingTimeline";

interface Props {
  seasonal: SeasonalRecommendation;
  plantNow: PlantNowRecommendation;
}

/**
 * Convert raw backend planting_status enum strings to:
 * - a display label (short, human-readable)
 * - a CSS class for the chip
 */
function formatPlantingStatus(raw: string | null): { label: string; cssClass: string } {
  if (!raw) return { label: "Wait", cssClass: "wait" };
  const up = raw.toUpperCase();
  if (up === "PLANT_NOW" || up === "PLANT NOW") return { label: "Plant Now", cssClass: "plant-now" };
  if (up.startsWith("OUTSIDE")) return { label: "Off-season", cssClass: "outside-window" };
  if (up.startsWith("NEXT_SEASON") || up.startsWith("NEXT SEASON")) return { label: "Next season", cssClass: "next-season" };
  if (up === "WAIT") return { label: "Wait", cssClass: "wait" };
  if (up === "MARGINAL") return { label: "Marginal", cssClass: "wait" };
  if (up === "OPTIMAL") return { label: "Optimal", cssClass: "plant-now" };
  // Fallback: title-case the raw string
  return {
    label: raw.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase()),
    cssClass: "wait",
  };
}

// Decorative sprout SVG — rises and leaves unfold, plays once then stops
function SproutAnimation({ isPerennial }: { isPerennial: boolean }) {
  return (
    <div style={{ display: "flex", justifyContent: "center", alignItems: "flex-end", height: 44, pointerEvents: "none" }}>
      <svg width="36" height="44" viewBox="0 0 36 44" fill="none" aria-hidden="true">
        {/* Stem */}
        <motion.line
          x1="18" y1="42" x2="18" y2="26"
          stroke="var(--col-crop)"
          strokeWidth="2"
          strokeLinecap="round"
          initial={{ pathLength: 0 }}
          animate={{ pathLength: 1 }}
          transition={{ duration: 0.5, ease: "easeOut" }}
        />
        {/* Left leaf */}
        <motion.path
          d="M18 32 Q10 28 8 22 Q12 24 18 28"
          fill="var(--col-crop-subtle)"
          stroke="var(--col-crop)"
          strokeWidth="1.2"
          strokeLinejoin="round"
          initial={{ opacity: 0, scale: 0, originX: "18px", originY: "32px" }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.4, delay: 0.4, ease: [0.34, 1.56, 0.64, 1] }}
        />
        {/* Right leaf */}
        <motion.path
          d="M18 30 Q26 26 28 20 Q24 22 18 26"
          fill="var(--col-crop-subtle)"
          stroke="var(--col-crop)"
          strokeWidth="1.2"
          strokeLinejoin="round"
          initial={{ opacity: 0, scale: 0, originX: "18px", originY: "30px" }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.4, delay: 0.55, ease: [0.34, 1.56, 0.64, 1] }}
        />
        {/* Perennial palm fronds (for coconut) */}
        {isPerennial && (
          <>
            <motion.path
              d="M18 26 Q12 18 8 16"
              stroke="var(--col-crop)"
              strokeWidth="1.5"
              strokeLinecap="round"
              fill="none"
              initial={{ pathLength: 0 }}
              animate={{ pathLength: 1 }}
              transition={{ duration: 0.4, delay: 0.7, ease: "easeOut" }}
            />
            <motion.path
              d="M18 26 Q24 18 28 16"
              stroke="var(--col-crop)"
              strokeWidth="1.5"
              strokeLinecap="round"
              fill="none"
              initial={{ pathLength: 0 }}
              animate={{ pathLength: 1 }}
              transition={{ duration: 0.4, delay: 0.8, ease: "easeOut" }}
            />
            <motion.path
              d="M18 26 Q18 14 18 10"
              stroke="var(--col-crop)"
              strokeWidth="1.5"
              strokeLinecap="round"
              fill="none"
              initial={{ pathLength: 0 }}
              animate={{ pathLength: 1 }}
              transition={{ duration: 0.4, delay: 0.65, ease: "easeOut" }}
            />
          </>
        )}
      </svg>
    </div>
  );
}

export function SeasonalCard({ seasonal, plantNow }: Props) {
  const crops = Object.entries(seasonal.crops);
  const reducedMotion = useReducedMotion();

  const isPerennial = plantNow.perennial_option !== null;
  const hasAnnualNow = plantNow.annual_crop_available_now !== null;

  return (
    <motion.div
      className="card"
      initial={reducedMotion ? {} : { opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: reducedMotion ? 0 : 0.28, ease: "easeOut" }}
    >
      <div className="card-header">
        <div className="card-title-section">
          <div className="card-title-icon amber">☀</div>
          <span className="card-title">Seasonal Status · Sept 2026</span>
        </div>
        {seasonal.best_seasonal_crop && (
          <span style={{
            fontSize: 10.5, fontWeight: 700, color: "var(--col-crop)",
            background: "var(--col-crop-muted)", padding: "2px 8px", borderRadius: 99,
            textTransform: "capitalize",
          }}>
            Best: {seasonal.best_seasonal_crop}
          </span>
        )}
      </div>

      {/* Plant-Now visual card */}
      {(hasAnnualNow || isPerennial) && (
        <motion.div
          initial={reducedMotion ? {} : { opacity: 0, scale: 0.97 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: reducedMotion ? 0 : 0.35, ease: [0.34, 1.1, 0.64, 1] }}
          className={reducedMotion ? undefined : "plant-now-card"}
          style={{
            marginBottom: 12,
            background: "linear-gradient(135deg, var(--col-crop-muted) 0%, var(--col-crop-subtle)22 100%)",
            border: "1px solid var(--col-crop-subtle)",
            borderRadius: 12, padding: "10px 14px",
            display: "grid",
            gridTemplateColumns: isPerennial ? "1fr auto" : "1fr",
            gap: 8, alignItems: "center",
          }}
        >
          <div>
            <div style={{
              fontSize: 10, fontWeight: 700, letterSpacing: "0.6px",
              textTransform: "uppercase", color: "var(--col-crop)", marginBottom: 3,
              display: "flex", alignItems: "center", gap: 5,
            }}>
              <div style={{
                width: 6, height: 6, borderRadius: "50%",
                background: "var(--col-crop)",
                boxShadow: "0 0 6px rgba(45,154,95,0.6)",
                animation: reducedMotion ? undefined : "season-dot-pulse 2.5s ease-in-out 3",
              }} />
              {isPerennial ? "Perennial Available" : "Annual Crop · Plant Now"}
            </div>
            {hasAnnualNow && (
              <div style={{ fontSize: 14, fontWeight: 700, color: "var(--col-text)", textTransform: "capitalize" }}>
                {plantNow.annual_crop_available_now}
              </div>
            )}
            {isPerennial && (
              <div style={{ fontSize: 13, fontWeight: 700, color: "var(--col-text)", textTransform: "capitalize" }}>
                {plantNow.perennial_option} <span style={{ fontSize: 10, fontWeight: 500, color: "var(--col-text-3)" }}>· Year-round</span>
              </div>
            )}
          </div>
          {/* Decorative sprout — only if not reduced motion */}
          {!reducedMotion && (
            <SproutAnimation isPerennial={isPerennial} />
          )}
        </motion.div>
      )}


      {/* Crop rows */}
      <div style={{ display: "flex", flexDirection: "column", gap: 0 }}>
        {crops.map(([name, info], i) => (
          <motion.div
            key={name}
            className="season-row"
            style={{ borderBottom: "1px solid var(--col-border-light)" }}
            initial={reducedMotion ? {} : { opacity: 0, x: -8 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: reducedMotion ? 0 : 0.26, delay: reducedMotion ? 0 : i * 0.06, ease: "easeOut" }}
          >
            {/* Animated dot */}
            <div
              className={`season-dot ${info.plant_now_eligible ? "active" : "inactive"}`}
              style={info.plant_now_eligible && !reducedMotion ? {
                boxShadow: "0 0 0 0 rgba(45, 154, 95, 0.5)",
                animation: "season-dot-pulse 2.5s ease-in-out 2",
              } : undefined}
            />

            <span className="season-crop-name">{name}</span>

            {/* Mini score bar */}
            {info.seasonal_score !== null && (
              <div style={{ display: "flex", alignItems: "center", gap: 5, marginRight: 6, minWidth: 60 }}>
                <div style={{
                  flex: 1, height: 4,
                  background: "var(--col-surface-2)",
                  borderRadius: 99, overflow: "hidden",
                  minWidth: 36,
                }}>
                  <motion.div
                    style={{
                      height: "100%", borderRadius: 99,
                      background: info.plant_now_eligible
                        ? "linear-gradient(90deg, var(--col-crop) 0%, var(--col-crop-light) 100%)"
                        : "var(--col-border)",
                    }}
                    initial={{ width: "0%" }}
                    animate={{ width: `${Math.round((info.seasonal_score ?? 0) * 100)}%` }}
                    transition={{
                      duration: reducedMotion ? 0 : 0.55,
                      delay: reducedMotion ? 0 : 0.12 + i * 0.06,
                      ease: [0.25, 0.46, 0.45, 0.94],
                    }}
                  />
                </div>
                <span style={{ fontSize: 11, fontWeight: 700, fontFamily: "var(--font-mono)", color: "var(--col-text-3)" }}>
                  {Math.round(info.seasonal_score * 100)}
                </span>
              </div>
            )}

            <span className={`season-status-chip ${info.plant_now_eligible ? "plant-now" : formatPlantingStatus(info.planting_status).cssClass}`}>
              {info.plant_now_eligible ? "Plant Now" : formatPlantingStatus(info.planting_status).label}
            </span>
          </motion.div>
        ))}
      </div>

      {/* Irrigation motif: SVG wave line (decorative, labeled) */}
      <div style={{
        marginTop: 10, paddingTop: 8,
        borderTop: "1px solid var(--col-border-light)",
        display: "flex", alignItems: "center", gap: 6,
      }}>
        <svg
          width="60"
          height="12"
          viewBox="0 0 60 12"
          fill="none"
          className="irrigation-wave-svg"
          aria-hidden="true"
        >
          <path
            d="M0 6 Q5 2 10 6 Q15 10 20 6 Q25 2 30 6 Q35 10 40 6 Q45 2 50 6 Q55 10 60 6"
            stroke="var(--col-irrigation)"
            strokeWidth="1.5"
            strokeLinecap="round"
            style={{ strokeDasharray: "8 4", animation: reducedMotion ? undefined : "water-wave-path 3s ease-in-out infinite" }}
          />
        </svg>
        <span style={{ fontSize: 9, color: "var(--col-text-4)", fontStyle: "italic" }}>
          Irrigation context (decorative) · not infrastructure data
        </span>
      </div>


      {/* Planting Calendar Timeline */}
      <div className="divider" style={{ marginTop: 10 }} />
      <PlantingTimeline seasonal={seasonal} plantNow={plantNow} />

      {/* Next windows */}
      {Object.keys(plantNow.next_windows).length > 0 && (
        <div style={{ marginTop: 10 }}>
          <div style={{
            fontSize: 10, fontWeight: 700, letterSpacing: "0.5px",
            textTransform: "uppercase", color: "var(--col-text-4)", marginBottom: 6,
          }}>
            Next Planting Windows
          </div>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 5 }}>
            {Object.entries(plantNow.next_windows).map(([crop, window]) => (
              <div key={crop} style={{
                background: "var(--col-surface)", border: "1px solid var(--col-border-light)",
                borderRadius: 7, padding: "5px 8px",
              }}>
                <div style={{ fontSize: 9.5, fontWeight: 600, color: "var(--col-text-4)", textTransform: "capitalize" }}>{crop}</div>
                <div style={{ fontSize: 11.5, fontWeight: 600, color: "var(--col-text-2)" }}>{window}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div style={{ marginTop: 8, fontSize: 10, color: "var(--col-text-4)", lineHeight: 1.4 }}>
        Rainfall: Jan–Aug 2026 (observed) · Temperature: Jan–Jul 2026 (observed) · Sep: climatology-based
      </div>
    </motion.div>
  );
}
