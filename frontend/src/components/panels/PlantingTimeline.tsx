/**
 * PlantingTimeline — Phase 13C: premium visual planting calendar.
 * Horizontal month-row grid with animated fill, crop icons, and current-month
 * highlight. Uses ONLY existing SeasonalRecommendation + PlantNowRecommendation data.
 * Does NOT invent or hard-code scientific planting windows.
 */
import { motion } from "framer-motion";
import type { SeasonalRecommendation, PlantNowRecommendation } from "../../types/api";
import { useReducedMotion } from "../../hooks/useReducedMotion";
import { getCropIdentity } from "../../data/cropIdentity";
import { CropIcon } from "../common/CropIcon";

interface Props {
  seasonal: SeasonalRecommendation;
  plantNow: PlantNowRecommendation;
}

const MONTHS = [
  "Jan", "Feb", "Mar", "Apr", "May", "Jun",
  "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
];
// Current reference: September 2026
const CURRENT_MONTH_INDEX = 8; // 0-based

// Parse backend next_window strings like "Oct 2026 – Jan 2027" into month ranges.
function parseWindowMonths(windowStr: string | undefined): number[] {
  if (!windowStr || windowStr === "Perennial — available year-round") return [];
  const match = windowStr.match(/(\w+)(?:\s+\d{4})?\s*[–-]\s*(\w+)/);
  if (!match) return [];
  const startName = match[1];
  const endName   = match[2];
  const startIdx  = MONTHS.findIndex(m =>
    m.toLowerCase().startsWith(startName.toLowerCase().slice(0, 3))
  );
  const endIdx    = MONTHS.findIndex(m =>
    m.toLowerCase().startsWith(endName.toLowerCase().slice(0, 3))
  );
  if (startIdx === -1) return [];
  const result: number[] = [];
  if (endIdx === -1 || endIdx >= startIdx) {
    for (let i = startIdx; i <= (endIdx === -1 ? startIdx : endIdx); i++) result.push(i);
  } else {
    for (let i = startIdx; i < 12; i++) result.push(i);
    for (let i = 0; i <= endIdx; i++) result.push(i);
  }
  return result;
}

function buildCropTimeline(
  cropName: string,
  cropInfo: { plant_now_eligible: boolean; next_window: string; planting_status: string }
): { months: boolean[] } {
  const active = new Set<number>();

  if (cropInfo.plant_now_eligible) {
    active.add(CURRENT_MONTH_INDEX);
    active.add(Math.max(0, CURRENT_MONTH_INDEX - 1));
    active.add(Math.min(11, CURRENT_MONTH_INDEX + 1));
  }

  if (cropInfo.next_window) {
    parseWindowMonths(cropInfo.next_window).forEach(m => active.add(m));
  }

  // Coconut / perennials: mark all months
  if (cropName.toLowerCase() === "coconut") {
    for (let i = 0; i < 12; i++) active.add(i);
  }

  return { months: MONTHS.map((_, i) => active.has(i)) };
}

export function PlantingTimeline({ seasonal, plantNow }: Props) {
  const reducedMotion = useReducedMotion();
  const crops = Object.entries(seasonal.crops);

  return (
    <div style={{ marginTop: 12 }}>
      {/* Section label */}
      <div
        style={{
          fontSize: 10,
          fontWeight: 700,
          letterSpacing: "0.7px",
          textTransform: "uppercase",
          color: "var(--col-text-4)",
          marginBottom: 10,
          display: "flex",
          alignItems: "center",
          gap: 6,
        }}
      >
        <svg
          width="12"
          height="12"
          viewBox="0 0 24 24"
          fill="none"
          stroke="var(--col-harvest)"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
          aria-hidden="true"
        >
          <rect x="3" y="4" width="18" height="18" rx="2" ry="2" />
          <line x1="16" y1="2" x2="16" y2="6" />
          <line x1="8" y1="2" x2="8" y2="6" />
          <line x1="3" y1="10" x2="21" y2="10" />
        </svg>
        Planting Calendar
        <span style={{ fontSize: 9, color: "var(--col-text-4)", fontWeight: 500 }}>
          · Seasonal analysis
        </span>
      </div>

      {/* Timeline container with visible track line */}
      <div
        style={{
          background: "var(--col-surface)",
          border: "1px solid var(--col-border-light)",
          borderRadius: 10,
          padding: "10px 10px 6px",
          overflow: "hidden",
        }}
      >
        {/* Month header row */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "72px repeat(12, 1fr)",
            gap: 2,
            marginBottom: 6,
            overflowX: "auto",
          }}
        >
          <div />
          {MONTHS.map((m, i) => {
            const isCurrent = i === CURRENT_MONTH_INDEX;
            return (
              <div
                key={m}
                style={{
                  fontSize: 7.5,
                  fontWeight: isCurrent ? 800 : 500,
                  textAlign: "center",
                  color: isCurrent ? "var(--col-crop)" : "var(--col-text-4)",
                  position: "relative",
                  padding: "2px 0",
                }}
              >
                {m}
                {isCurrent && (
                  <div
                    style={{
                      position: "absolute",
                      bottom: -2,
                      left: "50%",
                      transform: "translateX(-50%)",
                      width: 4,
                      height: 4,
                      borderRadius: "50%",
                      background: "var(--col-crop)",
                      boxShadow: "0 0 5px rgba(45,154,95,0.7)",
                    }}
                  />
                )}
              </div>
            );
          })}
        </div>

        {/* ── CONTINUOUS horizontal track bar across all months ── */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "72px repeat(12, 1fr)",
            gap: 2,
            marginBottom: 2,
          }}
        >
          <div />
          {MONTHS.map((_, i) => (
            <div
              key={i}
              style={{
                height: 1,
                background: i === CURRENT_MONTH_INDEX
                  ? "rgba(45,154,95,0.35)"
                  : "var(--col-border-light)",
              }}
            />
          ))}
        </div>

        {/* Crop rows */}
        <div style={{ display: "flex", flexDirection: "column", gap: 5, marginTop: 4 }}>
          {crops.map(([cropName, info], rowIdx) => {
            const { months } = buildCropTimeline(cropName, info);
            const cropId = getCropIdentity(cropName);
            const isPerennial = cropName.toLowerCase() === "coconut";

            return (
              <motion.div
                key={cropName}
                initial={reducedMotion ? {} : { opacity: 0, x: -12 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{
                  duration: reducedMotion ? 0 : 0.3,
                  delay: reducedMotion ? 0 : rowIdx * 0.07,
                  ease: [0.25, 0.46, 0.45, 0.94],
                }}
                style={{
                  display: "grid",
                  gridTemplateColumns: "72px repeat(12, 1fr)",
                  gap: 2,
                  alignItems: "center",
                }}
              >
                {/* Crop label with icon */}
                <div
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: 4,
                    overflow: "hidden",
                    paddingRight: 4,
                  }}
                >
                  <div
                    style={{
                      flexShrink: 0,
                      width: 16,
                      height: 16,
                      borderRadius: 4,
                      background: info.plant_now_eligible
                        ? `${cropId.color}22`
                        : "var(--col-surface-2)",
                      border: `1px solid ${info.plant_now_eligible ? cropId.color + "44" : "var(--col-border-light)"}`,
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                    }}
                  >
                    <CropIcon
                      crop={cropName}
                      size={10}
                      strokeWidth={2.2}
                      style={{ opacity: info.plant_now_eligible ? 1 : 0.4 }}
                    />
                  </div>
                  <span
                    style={{
                      fontSize: 9.5,
                      fontWeight: 600,
                      color: info.plant_now_eligible
                        ? "var(--col-text-2)"
                        : "var(--col-text-4)",
                      textTransform: "capitalize",
                      whiteSpace: "nowrap",
                      overflow: "hidden",
                      textOverflow: "ellipsis",
                    }}
                  >
                    {cropName}
                  </span>
                </div>

                {/* Month cells */}
                {months.map((active, monthIdx) => {
                  const isCurrent = monthIdx === CURRENT_MONTH_INDEX;
                  const isActiveAndCurrent = active && isCurrent;
                  const bgTrack = isCurrent
                    ? "rgba(45,154,95,0.06)"
                    : "var(--col-surface-2)";

                  return (
                    <div
                      key={monthIdx}
                      title={active ? `${cropName}: planting window in ${MONTHS[monthIdx]}` : undefined}
                      style={{
                        height: 16,
                        borderRadius: 3,
                        position: "relative",
                        overflow: "hidden",
                        background: bgTrack,
                        border: isCurrent
                          ? "1px solid rgba(45,154,95,0.18)"
                          : "none",
                      }}
                    >
                      {/* Fill bar */}
                      {active && (
                        <motion.div
                          className={isActiveAndCurrent ? "timeline-bar-active" : undefined}
                          initial={{ width: "0%" }}
                          animate={{ width: "100%" }}
                          transition={{
                            duration: reducedMotion ? 0 : 0.5,
                            delay: reducedMotion
                              ? 0
                              : 0.18 + rowIdx * 0.07 + monthIdx * 0.012,
                            ease: [0.25, 0.46, 0.45, 0.94],
                          }}
                          style={{
                            position: "absolute",
                            top: 0,
                            left: 0,
                            bottom: 0,
                            borderRadius: 3,
                            background: isPerennial
                              ? `linear-gradient(90deg, ${cropId.color}55, ${cropId.color}88)`
                              : isActiveAndCurrent
                              ? `linear-gradient(90deg, ${cropId.color}cc, ${cropId.color})`
                              : `linear-gradient(90deg, ${cropId.color}77, ${cropId.color}aa)`,
                          }}
                        />
                      )}

                      {/* Current month active pulse overlay */}
                      {isActiveAndCurrent && !reducedMotion && (
                        <div
                          style={{
                            position: "absolute",
                            inset: 0,
                            borderRadius: 3,
                            background: "rgba(255,255,255,0.18)",
                            animation: "timeline-current-pulse 2s ease-in-out 3",
                          }}
                        />
                      )}
                    </div>
                  );
                })}
              </motion.div>
            );
          })}
        </div>
      </div>

      {/* Legend */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 12,
          marginTop: 7,
          flexWrap: "wrap",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 4 }}>
          <div
            style={{
              width: 12,
              height: 8,
              borderRadius: 2,
              background: "var(--col-crop)",
            }}
          />
          <span style={{ fontSize: 9, color: "var(--col-text-4)" }}>
            Active window
          </span>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 4 }}>
          <div
            style={{
              width: 8,
              height: 8,
              borderRadius: "50%",
              background: "var(--col-crop)",
              boxShadow: "0 0 4px rgba(45,154,95,0.5)",
            }}
          />
          <span style={{ fontSize: 9, color: "var(--col-text-4)" }}>
            Sep 2026 (current)
          </span>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 4 }}>
          <div
            style={{
              width: 12,
              height: 8,
              borderRadius: 2,
              background: "var(--col-border)",
            }}
          />
          <span style={{ fontSize: 9, color: "var(--col-text-4)" }}>
            Inactive
          </span>
        </div>
      </div>

      {/* Plant-now advice strip */}
      {plantNow.recommendation && (
        <motion.div
          initial={reducedMotion ? {} : { opacity: 0, y: 6 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{
            duration: reducedMotion ? 0 : 0.3,
            delay: reducedMotion ? 0 : 0.55,
            ease: [0.25, 0.46, 0.45, 0.94],
          }}
          style={{
            marginTop: 10,
            background:
              "linear-gradient(135deg, var(--col-crop-muted) 0%, rgba(232,247,239,0.5) 100%)",
            border: "1px solid var(--col-crop-subtle)",
            borderRadius: 8,
            padding: "8px 12px",
            display: "flex",
            alignItems: "flex-start",
            gap: 8,
          }}
        >
          {/* Irrigation wave decorative */}
          <svg
            width="18"
            height="18"
            viewBox="0 0 24 24"
            fill="none"
            stroke="var(--col-crop)"
            strokeWidth="2"
            strokeLinecap="round"
            aria-hidden="true"
            style={{ flexShrink: 0, marginTop: 1 }}
          >
            <path d="M2 12 Q5 9 8 12 Q11 15 14 12 Q17 9 20 12 Q22 14 24 12" />
            <path d="M2 8 Q4 6 6 8" strokeOpacity="0.4" />
          </svg>
          <div>
            <div
              style={{
                fontSize: 10.5,
                fontWeight: 700,
                color: "var(--col-crop)",
                marginBottom: 2,
              }}
            >
              Plant-Now Advice
            </div>
            <div
              style={{
                fontSize: 11.5,
                color: "var(--col-text-2)",
                lineHeight: 1.45,
              }}
            >
              {plantNow.recommendation}
            </div>
          </div>
        </motion.div>
      )}
    </div>
  );
}
