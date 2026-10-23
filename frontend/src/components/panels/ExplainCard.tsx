/**
 * ExplainCard — Phase 13C: premium factor network visualization.
 * Center: recommended crop. Branches: strong (crop-green) / limiting (harvest-amber).
 * Exact numerical component bars remain below — all values from backend only.
 * Visual network is explanatory only — does NOT alter scientific logic.
 */
import { motion, AnimatePresence } from "framer-motion";
import type { Explanation } from "../../types/api";
import { useReducedMotion } from "../../hooks/useReducedMotion";
import { getCropIdentity } from "../../data/cropIdentity";
import { CropIcon } from "../common/CropIcon";

interface Props { data: Explanation }

const COMP_COLOR: Record<string, string> = {
  "Soil pH":      "green",
  "Rainfall":     "blue",
  "Soil Texture": "amber",
  "Slope":        "soil",
  "Temperature":  "amber",
};

const TOOLTIP_TEXT: Record<string, string> = {
  "Soil pH":      "Soil acidity/alkalinity — optimal range varies by crop.",
  "Rainfall":     "Annual mean rainfall from observed 2026 data.",
  "Soil Texture": "Sand/Clay/Silt composition affecting water retention.",
  "Slope":        "Mean slope from DEM — steep terrain limits cultivation.",
  "Temperature":  "Long-term climatological temperature suitability.",
};

const STRONG_COLOR = "#2d9a5f";
const LIMIT_COLOR  = "#d4920a";

// ── Factor network SVG — radial branches from crop center ─────────────────
function FactorNetwork({
  crop,
  strongest,
  limiting,
  reducedMotion,
}: {
  crop: string;
  strongest: string[];
  limiting: string[];
  reducedMotion: boolean;
}) {
  const cropId = getCropIdentity(crop);

  // Build factor list: strong first, then limiting
  const allFactors = [
    ...strongest.map((f, i) => ({ label: f, type: "strong" as const, idx: i })),
    ...limiting.map((f, i) => ({ label: f, type: "limit" as const, idx: i })),
  ];

  const total = allFactors.length || 1;
  // Use a wide-arc spread: factors evenly placed in a 220° arc
  const arcStart = -1.9;
  const arcEnd   =  0.95;
  const arcRange = arcEnd - arcStart;

  const W = 220, H = 130;
  const cx = W / 2, cy = 55;
  const radius = 72;

  return (
    <div
      style={{
        position: "relative",
        width: "100%",
        overflow: "visible",
        marginBottom: 4,
      }}
    >
      <svg
        width="100%"
        viewBox={`0 0 ${W} ${H}`}
        style={{ maxHeight: 140, overflow: "visible" }}
        aria-hidden="true"
      >
        {/* Center node glow ring */}
        <circle
          cx={cx}
          cy={cy}
          r={28}
          fill="none"
          stroke={`${cropId.color}20`}
          strokeWidth="12"
        />
        {/* Center node */}
        <circle
          cx={cx}
          cy={cy}
          r={24}
          fill={`${cropId.color}1a`}
          stroke={cropId.color}
          strokeWidth="1.8"
        />
        {/* Inner ring detail */}
        <circle
          cx={cx}
          cy={cy}
          r={18}
          fill="none"
          stroke={`${cropId.color}30`}
          strokeWidth="1"
        />

        {/* Factor branches */}
        {allFactors.map((factor, i) => {
          const angle =
            total === 1
              ? 0
              : arcStart + (i / (total - 1)) * arcRange;
          const ex = cx + radius * Math.cos(angle);
          const ey = cy + radius * Math.sin(angle) * 0.75;
          const isStrong = factor.type === "strong";
          const branchColor = isStrong ? STRONG_COLOR : LIMIT_COLOR;
          const branchLen = Math.hypot(ex - cx, ey - cy);

          return (
            <g key={factor.label}>
              {/* Branch line — draws in */}
              <motion.line
                x1={cx}
                y1={cy}
                x2={ex}
                y2={ey}
                stroke={branchColor}
                strokeWidth={isStrong ? 2 : 1.5}
                strokeOpacity={isStrong ? 0.7 : 0.55}
                strokeDasharray={branchLen}
                strokeLinecap="round"
                initial={{ strokeDashoffset: reducedMotion ? 0 : branchLen }}
                animate={{ strokeDashoffset: 0 }}
                transition={{
                  duration: reducedMotion ? 0 : 0.45,
                  delay: reducedMotion ? 0 : 0.2 + i * 0.09,
                  ease: [0.25, 0.46, 0.45, 0.94],
                }}
              />

              {/* End node circle */}
              <motion.circle
                cx={ex}
                cy={ey}
                r={isStrong ? 5.5 : 4.5}
                fill={branchColor}
                opacity={0}
                initial={{ scale: 0, opacity: 0 }}
                animate={{ scale: 1, opacity: isStrong ? 0.88 : 0.7 }}
                transition={{
                  duration: reducedMotion ? 0 : 0.28,
                  delay: reducedMotion ? 0 : 0.4 + i * 0.09,
                }}
              />

              {/* End node inner */}
              <motion.circle
                cx={ex}
                cy={ey}
                r={isStrong ? 2.5 : 2}
                fill="white"
                opacity={0}
                initial={{ opacity: 0 }}
                animate={{ opacity: 0.7 }}
                transition={{
                  duration: reducedMotion ? 0 : 0.2,
                  delay: reducedMotion ? 0 : 0.5 + i * 0.09,
                }}
              />

              {/* Factor label */}
              <motion.text
                x={ex}
                y={ey + (ey > cy + 8 ? 14 : ey < cy - 8 ? -9 : ex < cx ? -8 : 14)}
                textAnchor={ex < cx - 20 ? "end" : ex > cx + 20 ? "start" : "middle"}
                fontSize="8"
                fill={branchColor}
                fontWeight="700"
                fontFamily="var(--font-sans, system-ui)"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{
                  duration: reducedMotion ? 0 : 0.25,
                  delay: reducedMotion ? 0 : 0.52 + i * 0.09,
                }}
              >
                {factor.label.length > 11
                  ? factor.label.slice(0, 10) + "…"
                  : factor.label}
              </motion.text>
            </g>
          );
        })}

        {/* Center crop abbreviation */}
        <text
          x={cx}
          y={cy + 4}
          textAnchor="middle"
          fontSize="10"
          fill={cropId.color}
          fontWeight="800"
          fontFamily="var(--font-sans, system-ui)"
          letterSpacing="0.5"
        >
          {crop.slice(0, 3).toUpperCase()}
        </text>
      </svg>

      {/* Legend pills */}
      <div
        style={{
          display: "flex",
          gap: 12,
          justifyContent: "center",
          marginTop: -10,
          marginBottom: 4,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 4 }}>
          <div
            style={{
              width: 9,
              height: 9,
              borderRadius: "50%",
              background: STRONG_COLOR,
            }}
          />
          <span
            style={{
              fontSize: 9,
              color: "var(--col-text-3)",
              fontWeight: 600,
            }}
          >
            Strongest factors
          </span>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 4 }}>
          <div
            style={{
              width: 9,
              height: 9,
              borderRadius: "50%",
              background: LIMIT_COLOR,
            }}
          />
          <span
            style={{
              fontSize: 9,
              color: "var(--col-text-3)",
              fontWeight: 600,
            }}
          >
            Limiting factors
          </span>
        </div>
      </div>
    </div>
  );
}

export function ExplainCard({ data }: Props) {
  const reducedMotion = useReducedMotion();
  const cropId = getCropIdentity(data.best_crop);

  return (
    <AnimatePresence mode="wait">
      <motion.div
        key={data.best_crop}
        className="card"
        initial={reducedMotion ? {} : { opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        exit={reducedMotion ? {} : { opacity: 0, y: -5 }}
        transition={{ duration: reducedMotion ? 0 : 0.28, ease: "easeOut" }}
      >
        <div className="card-header">
          <div className="card-title-section">
            <div className="card-title-icon blue">
              <CropIcon crop={data.best_crop} size={14} strokeWidth={2.2} />
            </div>
            <span className="card-title">Why {data.best_crop}?</span>
          </div>
          <span
            style={{
              fontSize: 9,
              color: cropId.color,
              fontWeight: 700,
              background: cropId.colorMuted,
              padding: "2px 7px",
              borderRadius: 99,
              border: `1px solid ${cropId.colorSubtle}`,
            }}
          >
            {cropId.note}
          </span>
        </div>

        {/* Factor network visualization */}
        {(data.strongest_factors.length > 0 || data.limiting_factors.length > 0) && (
          <div
            style={{
              background: "var(--col-surface)",
              border: "1px solid var(--col-border-light)",
              borderRadius: 10,
              padding: "8px 8px 4px",
              marginBottom: 12,
            }}
          >
            <FactorNetwork
              crop={data.best_crop}
              strongest={data.strongest_factors}
              limiting={data.limiting_factors}
              reducedMotion={reducedMotion}
            />
          </div>
        )}

        {/* Strongest factor tags */}
        {data.strongest_factors.length > 0 && (
          <div style={{ marginBottom: 10 }}>
            <div
              style={{
                fontSize: 9.5,
                fontWeight: 700,
                letterSpacing: "0.5px",
                textTransform: "uppercase",
                color: STRONG_COLOR,
                marginBottom: 5,
                display: "flex",
                alignItems: "center",
                gap: 4,
              }}
            >
              <span>▲</span>
              Strongest Factors
            </div>
            <div style={{ display: "flex", flexWrap: "wrap" }}>
              {data.strongest_factors.map((f, i) => (
                <motion.span
                  key={f}
                  className="factor-tag positive"
                  title={TOOLTIP_TEXT[f] || f}
                  style={{ cursor: "help" }}
                  initial={reducedMotion ? {} : { opacity: 0, scale: 0.85 }}
                  animate={{ opacity: 1, scale: 1 }}
                  transition={{
                    duration: reducedMotion ? 0 : 0.22,
                    delay: reducedMotion ? 0 : i * 0.07,
                    ease: "easeOut",
                  }}
                >
                  ✓ {f}
                </motion.span>
              ))}
            </div>
          </div>
        )}

        {data.limiting_factors.length > 0 && (
          <div style={{ marginBottom: 10 }}>
            <div
              style={{
                fontSize: 9.5,
                fontWeight: 700,
                letterSpacing: "0.5px",
                textTransform: "uppercase",
                color: LIMIT_COLOR,
                marginBottom: 5,
                display: "flex",
                alignItems: "center",
                gap: 4,
              }}
            >
              <span>▼</span>
              Limiting Factors
            </div>
            <div style={{ display: "flex", flexWrap: "wrap" }}>
              {data.limiting_factors.map((f, i) => (
                <motion.span
                  key={f}
                  className="factor-tag negative"
                  title={TOOLTIP_TEXT[f] || f}
                  style={{ cursor: "help" }}
                  initial={reducedMotion ? {} : { opacity: 0, scale: 0.85 }}
                  animate={{ opacity: 1, scale: 1 }}
                  transition={{
                    duration: reducedMotion ? 0 : 0.22,
                    delay: reducedMotion ? 0 : i * 0.07,
                    ease: "easeOut",
                  }}
                >
                  ↓ {f}
                </motion.span>
              ))}
            </div>
          </div>
        )}

        {/* Component scores — exact values from backend */}
        <div className="divider" />
        <div
          style={{
            fontSize: 9.5,
            fontWeight: 700,
            letterSpacing: "0.5px",
            textTransform: "uppercase",
            color: "var(--col-text-4)",
            marginBottom: 8,
            display: "flex",
            alignItems: "center",
            gap: 5,
          }}
        >
          Component Scores
          <span
            title="Individual factor contributions to the agronomic suitability score (0–100). These are model-derived, not measured field values."
            style={{
              fontSize: 9,
              cursor: "help",
              opacity: 0.7,
              background: "var(--col-surface)",
              padding: "1px 5px",
              borderRadius: 4,
              border: "1px solid var(--col-border-light)",
            }}
          >
            ⓘ model-derived
          </span>
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          {Object.entries(data.component_scores).map(([name, score], i) => {
            const pct = Math.round((score ?? 0) * 100);
            const color = COMP_COLOR[name] || "green";
            return (
              <motion.div
                key={name}
                initial={reducedMotion ? {} : { opacity: 0, x: -8 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{
                  duration: reducedMotion ? 0 : 0.25,
                  delay: reducedMotion ? 0 : i * 0.07,
                  ease: "easeOut",
                }}
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    marginBottom: 4,
                  }}
                >
                  <span
                    style={{
                      fontSize: 12,
                      color: "var(--col-text-2)",
                      fontWeight: 600,
                      cursor: "help",
                    }}
                    title={TOOLTIP_TEXT[name] || name}
                  >
                    {name}
                  </span>
                  <span
                    style={{
                      fontSize: 12,
                      fontWeight: 800,
                      fontFamily: "var(--font-mono)",
                      color:
                        pct >= 70
                          ? STRONG_COLOR
                          : pct >= 45
                          ? "var(--col-text-2)"
                          : LIMIT_COLOR,
                    }}
                  >
                    {pct}
                  </span>
                </div>
                <div className="score-bar-wrap" style={{ gap: 0 }}>
                  <div className="score-bar-track">
                    <motion.div
                      className={`score-bar-fill ${color}`}
                      initial={{ width: "0%" }}
                      animate={{ width: `${pct}%` }}
                      transition={{
                        duration: reducedMotion ? 0 : 0.65,
                        delay: reducedMotion ? 0 : 0.12 + i * 0.07,
                        ease: [0.25, 0.46, 0.45, 0.94],
                      }}
                    />
                  </div>
                </div>
              </motion.div>
            );
          })}
        </div>
      </motion.div>
    </AnimatePresence>
  );
}
