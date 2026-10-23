/**
 * AgricultureHUD — Phase 13C: premium field intelligence overlay.
 * Translucent glass panel with animated scan dot, crop identity, score display.
 * Positioned top-left of map; pointer-events: none to not block Leaflet.
 * Uses ONLY backend data passed as props — does NOT call APIs.
 */
import { AnimatePresence, motion } from "framer-motion";
import { useReducedMotion } from "../../hooks/useReducedMotion";
import { getCropIdentity } from "../../data/cropIdentity";
import { CropIcon } from "../common/CropIcon";

interface Props {
  cellId: number | null;
  lat: number | null;
  lon: number | null;
  bestCrop: string | null;
  bestScore: number | null;  // 0–1 raw float
  resolution: number | null;
}

const EASE_OUT = [0.25, 0.46, 0.45, 0.94] as [number, number, number, number];

export function AgricultureHUD({ cellId, lat, lon, bestCrop, bestScore, resolution }: Props) {
  const reducedMotion = useReducedMotion();
  const hasData = cellId !== null;
  const cropId = bestCrop ? getCropIdentity(bestCrop) : null;
  const scorePct = bestScore !== null ? Math.round(bestScore * 100) : null;

  return (
    <div
      style={{
        position: "absolute",
        top: 12,
        left: 12,
        zIndex: 1000,
        pointerEvents: "none",
      }}
      aria-live="polite"
      aria-label="Selected cell agricultural data"
    >
      <AnimatePresence mode="wait">
        {hasData ? (
          <motion.div
            key={`hud-${cellId}`}
            initial={reducedMotion ? { opacity: 0 } : { opacity: 0, y: -10, scale: 0.96 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={reducedMotion ? { opacity: 0 } : { opacity: 0, y: 5, scale: 0.97 }}
            transition={{ duration: reducedMotion ? 0 : 0.3, ease: EASE_OUT }}
            style={{
              background: "rgba(11, 43, 27, 0.88)",
              backdropFilter: "blur(12px)",
              WebkitBackdropFilter: "blur(12px)",
              border: `1px solid ${cropId ? cropId.color + "44" : "rgba(61,186,114,0.28)"}`,
              borderRadius: 13,
              padding: "10px 13px",
              minWidth: 210,
              maxWidth: 268,
              boxShadow: `0 4px 24px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.06)`,
            }}
          >
            {/* HUD header row */}
            <div style={{ display: "flex", alignItems: "center", gap: 7, marginBottom: 9 }}>
              {/* Animated scan indicator */}
              <div
                className={reducedMotion ? undefined : "hud-scan-dot"}
                style={{
                  width: 7,
                  height: 7,
                  borderRadius: "50%",
                  background: cropId ? cropId.color : "var(--col-crop-light)",
                  boxShadow: cropId
                    ? `0 0 7px ${cropId.color}aa`
                    : "0 0 7px rgba(61,186,114,0.8)",
                  flexShrink: 0,
                }}
              />
              <span
                style={{
                  fontSize: 9,
                  fontWeight: 700,
                  letterSpacing: "1.4px",
                  textTransform: "uppercase",
                  color: "rgba(200,230,214,0.65)",
                }}
              >
                Field Intelligence
              </span>
              <div
                style={{
                  marginLeft: "auto",
                  fontSize: 9,
                  fontWeight: 700,
                  color: "rgba(200,230,214,0.4)",
                  fontFamily: "var(--font-mono)",
                  letterSpacing: "0.5px",
                }}
              >
                CELL #{cellId}
              </div>
            </div>

            {/* Crop recommendation row — transitions when crop changes */}
            {bestCrop && cropId && (
              <AnimatePresence mode="wait">
                <motion.div
                  key={bestCrop}
                  initial={reducedMotion ? {} : { opacity: 0, x: -8 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={reducedMotion ? {} : { opacity: 0, x: 8 }}
                  transition={{ duration: reducedMotion ? 0 : 0.24, ease: EASE_OUT }}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: 9,
                    background: `linear-gradient(135deg, ${cropId.color}18, rgba(255,255,255,0.04))`,
                    border: `1px solid ${cropId.color}33`,
                    borderRadius: 9,
                    padding: "8px 10px",
                    marginBottom: 9,
                  }}
                >
                  {/* Crop icon */}
                  <div
                    style={{
                      width: 32,
                      height: 32,
                      borderRadius: 8,
                      background: `linear-gradient(135deg, ${cropId.color}30, ${cropId.color}18)`,
                      border: `1px solid ${cropId.color}44`,
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                      flexShrink: 0,
                      boxShadow: `0 0 8px ${cropId.color}22`,
                    }}
                  >
                    <CropIcon crop={bestCrop} size={18} strokeWidth={1.9} />
                  </div>

                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div
                      style={{
                        fontSize: 14,
                        fontWeight: 800,
                        color: "#fff",
                        textTransform: "capitalize",
                        lineHeight: 1.1,
                        letterSpacing: "-0.2px",
                      }}
                    >
                      {bestCrop}
                    </div>
                    <div
                      style={{
                        fontSize: 9,
                        color: cropId.color,
                        opacity: 0.85,
                        fontWeight: 500,
                        marginTop: 2,
                        lineHeight: 1.2,
                      }}
                    >
                      {cropId.note}
                    </div>
                  </div>

                  {/* Score badge */}
                  {scorePct !== null && (
                    <div
                      style={{
                        textAlign: "right",
                        flexShrink: 0,
                        background: `${cropId.color}20`,
                        border: `1px solid ${cropId.color}33`,
                        borderRadius: 6,
                        padding: "4px 8px",
                      }}
                    >
                      <div
                        style={{
                          fontSize: 20,
                          fontWeight: 900,
                          fontFamily: "var(--font-mono)",
                          color: cropId.color,
                          lineHeight: 1,
                          letterSpacing: "-0.5px",
                        }}
                      >
                        {scorePct}
                      </div>
                      <div
                        style={{
                          fontSize: 8,
                          color: "rgba(255,255,255,0.3)",
                          letterSpacing: "0.3px",
                          fontWeight: 600,
                        }}
                      >
                        /100
                      </div>
                    </div>
                  )}
                </motion.div>
              </AnimatePresence>
            )}

            {/* Coordinate + grid metadata */}
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 4 }}>
              {[
                { label: "LAT",  value: lat  !== null ? `${lat.toFixed(3)}°N`  : "—" },
                { label: "LON",  value: lon  !== null ? `${lon.toFixed(3)}°E`  : "—" },
                { label: "GRID", value: resolution !== null ? `${resolution}m` : "250m" },
                { label: "ZONE", value: "Coimbatore" },
              ].map(({ label, value }) => (
                <div
                  key={label}
                  style={{
                    background: "rgba(255,255,255,0.04)",
                    borderRadius: 6,
                    padding: "4px 8px",
                    border: "1px solid rgba(255,255,255,0.06)",
                  }}
                >
                  <div
                    style={{
                      fontSize: 7.5,
                      fontWeight: 700,
                      letterSpacing: "0.9px",
                      color: "rgba(200,230,214,0.38)",
                      textTransform: "uppercase",
                      marginBottom: 1,
                    }}
                  >
                    {label}
                  </div>
                  <div
                    style={{
                      fontSize: 11,
                      fontWeight: 700,
                      fontFamily: "var(--font-mono)",
                      color: "rgba(255,255,255,0.72)",
                    }}
                  >
                    {value}
                  </div>
                </div>
              ))}
            </div>
          </motion.div>
        ) : (
          <motion.div
            key="hud-idle"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: reducedMotion ? 0 : 0.22 }}
            style={{
              background: "rgba(11, 43, 27, 0.84)",
              backdropFilter: "blur(10px)",
              WebkitBackdropFilter: "blur(10px)",
              border: "1px solid rgba(61, 186, 114, 0.18)",
              borderRadius: 11,
              padding: "8px 13px",
              boxShadow: "0 2px 16px rgba(0,0,0,0.28)",
            }}
          >
            <div style={{ marginBottom: 3 }}>
              <div style={{
                fontSize: 11,
                fontWeight: 700,
                color: "#c8e6d6",
                letterSpacing: "0.2px",
                lineHeight: 1.2,
              }}>
                Coimbatore District · 250m Grid
              </div>
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <div
                style={{
                  width: 5,
                  height: 5,
                  borderRadius: "50%",
                  background: "#3d6b52",
                  border: "1px solid rgba(61,186,114,0.3)",
                }}
              />
              <span
                style={{
                  fontSize: 9.5,
                  color: "rgba(200,230,214,0.5)",
                  fontWeight: 500,
                }}
              >
                Click map to select a field cell
              </span>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
