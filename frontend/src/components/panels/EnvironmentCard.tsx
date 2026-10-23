/**
 * EnvironmentCard — Phase 13C: premium visual gauges for suitability inputs.
 * Uses ONLY existing backend EnvironmentData values.
 * Preserves the scientific distinction between scoring inputs and contextual data.
 * "Used in Suitability Score" vs "Context Information" explicitly shown.
 */
import { motion } from "framer-motion";
import type { EnvironmentData } from "../../types/api";
import { useReducedMotion } from "../../hooks/useReducedMotion";

interface Props { data: EnvironmentData }

function fmt(v: number | null): string {
  if (v === null || v === undefined) return "N/A";
  if (v > 9000) return "N/A";
  return v < 10 ? v.toFixed(2) : v.toFixed(1);
}

function normalize(v: number | null, min: number, max: number): number {
  if (v === null || v === undefined || v > 9000) return 0;
  return Math.max(0, Math.min(1, (v - min) / (max - min)));
}

// ── Rainfall Droplet Gauge ─────────────────────────────────────────────────
function RainfallGauge({
  value,
  reducedMotion,
}: {
  value: number | null;
  reducedMotion: boolean;
}) {
  const fill = normalize(value, 0, 2000);
  const fillY = 44 - Math.round(fill * 38);

  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 5 }}>
      <div style={{ position: "relative", width: 42, height: 50 }}>
        <svg width="42" height="50" viewBox="0 0 42 50" aria-hidden="true">
          <defs>
            <clipPath id="drop-clip-env">
              <rect x="0" y={fillY} width="42" height="50" />
            </clipPath>
          </defs>
          {/* Droplet outline */}
          <path
            d="M21 4 Q33 18 33 30 A12 12 0 0 1 9 30 Q9 18 21 4Z"
            fill="var(--col-irrigation-muted)"
            stroke="var(--col-irrigation-subtle)"
            strokeWidth="1.2"
          />
          {/* Animated water fill */}
          <motion.path
            d="M21 4 Q33 18 33 30 A12 12 0 0 1 9 30 Q9 18 21 4Z"
            fill="var(--col-irrigation)"
            opacity={0.55}
            clipPath="url(#drop-clip-env)"
            initial={reducedMotion ? {} : { opacity: 0 }}
            animate={{ opacity: 0.55 }}
            transition={{ duration: reducedMotion ? 0 : 0.8, delay: reducedMotion ? 0 : 0.2 }}
          />
          {/* Wave at water surface */}
          {!reducedMotion && fill > 0.05 && (
            <path
              d={`M9 ${fillY} Q15 ${fillY - 3} 21 ${fillY} Q27 ${fillY + 3} 33 ${fillY}`}
              stroke="var(--col-irrigation-light)"
              strokeWidth="1.5"
              fill="none"
              strokeLinecap="round"
              opacity="0.8"
              style={{ animation: "water-wave 2s ease-in-out infinite" }}
            />
          )}
          {/* Percent fill indicator dots */}
          {[0.25, 0.5, 0.75].map((level, i) => (
            <line
              key={i}
              x1="13"
              y1={44 - level * 38}
              x2="16"
              y2={44 - level * 38}
              stroke="rgba(255,255,255,0.3)"
              strokeWidth="0.8"
            />
          ))}
        </svg>
      </div>
      <div
        style={{
          fontSize: 13,
          fontWeight: 800,
          fontFamily: "var(--font-mono)",
          color: "var(--col-irrigation)",
          textAlign: "center",
          lineHeight: 1,
        }}
      >
        {fmt(value)}
        <span
          style={{
            fontSize: 9,
            color: "var(--col-text-4)",
            marginLeft: 2,
            fontWeight: 500,
          }}
        >
          mm
        </span>
      </div>
      <div
        style={{
          fontSize: 8.5,
          color: "var(--col-text-4)",
          textTransform: "uppercase",
          letterSpacing: "0.5px",
          fontWeight: 600,
        }}
      >
        Annual Rainfall
      </div>
    </div>
  );
}

// ── Soil pH Scale Gauge ────────────────────────────────────────────────────
function PHGauge({
  value,
  reducedMotion,
}: {
  value: number | null;
  reducedMotion: boolean;
}) {
  const fill = normalize(value, 0, 14);
  const isOptimal =
    value !== null && value >= 5.5 && value <= 7.5;
  const gaugeColor = isOptimal
    ? "var(--col-crop)"
    : value !== null && value < 5.5
    ? "var(--col-irrigation)"
    : "var(--col-harvest)";

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 5 }}>
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
        }}
      >
        <span
          style={{
            fontSize: 8.5,
            color: "var(--col-text-4)",
            textTransform: "uppercase",
            letterSpacing: "0.5px",
            fontWeight: 600,
          }}
        >
          Soil pH
        </span>
        <span
          style={{
            fontSize: 15,
            fontWeight: 800,
            fontFamily: "var(--font-mono)",
            color: gaugeColor,
          }}
        >
          {fmt(value)}
        </span>
      </div>

      {/* pH spectrum bar */}
      <div
        style={{
          position: "relative",
          height: 12,
          borderRadius: 99,
          overflow: "hidden",
          background:
            "linear-gradient(90deg, #4b7eb8 0%, #2d9a5f 40%, #d4920a 70%, #b91c1c 100%)",
        }}
      >
        {/* White overlay masks unfilled right side */}
        <div
          style={{
            position: "absolute",
            top: 0,
            right: 0,
            bottom: 0,
            width: `${(1 - fill) * 100}%`,
            background: "rgba(255,255,255,0.88)",
          }}
        />
        {/* Sliding marker */}
        {value !== null && (
          <motion.div
            style={{
              position: "absolute",
              top: -1,
              bottom: -1,
              width: 3,
              background: "#fff",
              borderRadius: 99,
              boxShadow: `0 0 6px ${gaugeColor}aa`,
            }}
            initial={reducedMotion ? {} : { left: "50%" }}
            animate={{ left: `${fill * 100}%` }}
            transition={{
              duration: reducedMotion ? 0 : 0.75,
              delay: reducedMotion ? 0 : 0.3,
              ease: [0.25, 0.46, 0.45, 0.94],
            }}
          />
        )}
      </div>

      {/* Scale labels */}
      <div style={{ display: "flex", justifyContent: "space-between" }}>
        {["Acid", "Neutral", "Alkaline"].map(l => (
          <span
            key={l}
            style={{ fontSize: 7.5, color: "var(--col-text-4)", fontWeight: 500 }}
          >
            {l}
          </span>
        ))}
      </div>

      {isOptimal && (
        <div
          style={{
            fontSize: 9,
            color: "var(--col-crop)",
            fontWeight: 700,
            display: "flex",
            alignItems: "center",
            gap: 3,
          }}
        >
          <span>✓</span>
          <span>Optimal range</span>
        </div>
      )}
    </div>
  );
}

// ── Slope Mini Terrain Gauge ───────────────────────────────────────────────
function SlopeGauge({ value }: { value: number | null }) {
  const deg = value !== null && value < 9000 ? value : null;
  const fillPct = normalize(deg, 0, 45);
  const category =
    deg === null
      ? "N/A"
      : deg < 2
      ? "Flat"
      : deg < 8
      ? "Gentle"
      : deg < 15
      ? "Moderate"
      : "Steep";
  const catColor =
    deg === null
      ? "var(--col-text-4)"
      : deg < 8
      ? "var(--col-crop)"
      : deg < 15
      ? "var(--col-harvest)"
      : "#ef4444";

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 5 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <span
          style={{
            fontSize: 8.5,
            color: "var(--col-text-4)",
            textTransform: "uppercase",
            letterSpacing: "0.5px",
            fontWeight: 600,
          }}
        >
          Slope
        </span>
        <span
          style={{
            fontSize: 14,
            fontWeight: 800,
            fontFamily: "var(--font-mono)",
            color: catColor,
          }}
        >
          {fmt(value)}
          <span
            style={{ fontSize: 9, color: "var(--col-text-4)", marginLeft: 1, fontWeight: 500 }}
          >
            °
          </span>
        </span>
      </div>

      {/* Terrain SVG */}
      <div style={{ height: 28, position: "relative" }}>
        <svg
          width="100%"
          height="28"
          viewBox="0 0 80 28"
          preserveAspectRatio="none"
          aria-hidden="true"
        >
          {/* Sky zone */}
          <rect x="0" y="0" width="80" height="28" fill="var(--col-surface-2)" rx="3" />
          {/* Ground fill */}
          <polygon
            points={`0,28 80,${28 - Math.round(fillPct * 22)} 80,28`}
            fill="var(--col-soil-subtle)"
            stroke="var(--col-soil)"
            strokeWidth="1"
          />
          {/* Flat reference dashed */}
          <line
            x1="0"
            y1="25"
            x2="80"
            y2="25"
            stroke="var(--col-border)"
            strokeWidth="0.5"
            strokeDasharray="3,3"
          />
          {/* Angle arc */}
          {deg !== null && deg > 1 && (
            <path
              d={`M 5 25 A 10 10 0 0 1 ${5 + 10 * Math.cos((deg * Math.PI) / 180)} ${25 - 10 * Math.sin((deg * Math.PI) / 180)}`}
              fill="none"
              stroke={catColor}
              strokeWidth="0.8"
              opacity="0.6"
            />
          )}
        </svg>
      </div>

      <div
        style={{
          fontSize: 9.5,
          fontWeight: 700,
          color: catColor,
          display: "flex",
          alignItems: "center",
          gap: 4,
        }}
      >
        <span>▲</span>
        {category}
      </div>
    </div>
  );
}

// ── Elevation Contour Gauge ────────────────────────────────────────────────
function ElevationGauge({ value }: { value: number | null }) {
  const m = value !== null && value < 9000 ? value : null;
  const fill = normalize(m, 0, 1500);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 5 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <span
          style={{
            fontSize: 8.5,
            color: "var(--col-text-4)",
            textTransform: "uppercase",
            letterSpacing: "0.5px",
            fontWeight: 600,
          }}
        >
          Elevation
        </span>
        <span
          style={{
            fontSize: 14,
            fontWeight: 800,
            fontFamily: "var(--font-mono)",
            color: "var(--col-soil)",
          }}
        >
          {fmt(m)}
          <span
            style={{ fontSize: 9, color: "var(--col-text-4)", marginLeft: 1, fontWeight: 500 }}
          >
            m
          </span>
        </span>
      </div>

      {/* Stacked contour lines */}
      <div
        style={{
          position: "relative",
          height: 28,
          background: "var(--col-surface-2)",
          borderRadius: 4,
          overflow: "hidden",
        }}
      >
        {/* Contour layer bands */}
        {[0.25, 0.5, 0.75, 1.0].map((level, i) => (
          <div
            key={i}
            style={{
              position: "absolute",
              bottom: 0,
              left: 0,
              right: 0,
              height: `${level * 100}%`,
              borderTop: `1px solid rgba(124,92,58,${0.15 + i * 0.08})`,
            }}
          />
        ))}
        {/* Fill indicator */}
        <motion.div
          initial={{ height: "0%" }}
          animate={{ height: `${fill * 100}%` }}
          transition={{ duration: 0.75, ease: [0.25, 0.46, 0.45, 0.94] }}
          style={{
            position: "absolute",
            bottom: 0,
            left: 0,
            right: 0,
            background:
              "linear-gradient(180deg, var(--col-soil-light)88 0%, var(--col-soil)cc 100%)",
            borderRadius: "0 0 3px 3px",
          }}
        />
        {/* Elevation label inside */}
        {m !== null && fill > 0.15 && (
          <div
            style={{
              position: "absolute",
              inset: 0,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <span
              style={{
                fontSize: 8,
                fontWeight: 700,
                color: "rgba(255,255,255,0.7)",
                fontFamily: "var(--font-mono)",
              }}
            >
              {Math.round((fill * 100))}%
            </span>
          </div>
        )}
      </div>

      <div style={{ display: "flex", justifyContent: "space-between" }}>
        {["0m", "500m", "1500m+"].map(l => (
          <span key={l} style={{ fontSize: 7.5, color: "var(--col-text-4)", fontWeight: 500 }}>
            {l}
          </span>
        ))}
      </div>
    </div>
  );
}

export function EnvironmentCard({ data }: Props) {
  const reducedMotion = useReducedMotion();

  const soil = [
    { label: "Sand",         value: data.soil_sand,         unit: "%" },
    { label: "Clay",         value: data.soil_clay,         unit: "%" },
    { label: "Silt",         value: data.soil_silt,         unit: "%" },
    { label: "Nitrogen",     value: data.soil_nitrogen },
    { label: "Org. Carbon",  value: data.soil_soc },
    { label: "CEC",          value: data.soil_cec },
    { label: "Bulk Density", value: data.soil_bulk_density, unit: "g/cm³" },
  ];

  return (
    <motion.div
      className="card"
      initial={reducedMotion ? {} : { opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{
        duration: reducedMotion ? 0 : 0.28,
        delay: reducedMotion ? 0 : 0.12,
        ease: "easeOut",
      }}
    >
      <div className="card-header">
        <div className="card-title-section">
          <div className="card-title-icon soil">🌱</div>
          <span className="card-title">Environment Data</span>
        </div>
        <span
          style={{
            fontSize: 9,
            fontWeight: 700,
            color: "var(--col-crop)",
            background: "var(--col-crop-muted)",
            padding: "2px 7px",
            borderRadius: 99,
            border: "1px solid var(--col-crop-subtle)",
          }}
          title="These factors are used in the agronomic suitability model."
        >
          Used in Suitability Score
        </span>
      </div>

      {/* ── Section label ── */}
      <div
        style={{
          fontSize: 9.5,
          fontWeight: 700,
          letterSpacing: "0.6px",
          textTransform: "uppercase",
          color: "var(--col-text-4)",
          marginBottom: 10,
          display: "flex",
          alignItems: "center",
          gap: 5,
        }}
      >
        <svg
          width="10"
          height="10"
          viewBox="0 0 24 24"
          fill="none"
          stroke="var(--col-crop)"
          strokeWidth="2"
          aria-hidden="true"
        >
          <path d="M12 22V12M12 12L8 8M12 12L16 8M3 12C3 7 7.5 3 12 3s9 4 9 9" />
        </svg>
        Suitability Inputs
      </div>

      {/* ── Rainfall + pH row ── */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "auto 1fr",
          gap: 14,
          alignItems: "start",
          marginBottom: 14,
          background: "var(--col-irrigation-muted)",
          border: "1px solid var(--col-irrigation-subtle)",
          borderRadius: 10,
          padding: "12px 14px",
        }}
      >
        <RainfallGauge value={data.rainfall_annual_mean} reducedMotion={reducedMotion} />
        <div>
          <PHGauge value={data.soil_ph} reducedMotion={reducedMotion} />
        </div>
      </div>

      {/* ── Slope + Elevation row ── */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "1fr 1fr",
          gap: 10,
          marginBottom: 14,
        }}
      >
        <div
          style={{
            background: "var(--col-soil-muted)",
            border: "1px solid var(--col-soil-subtle)",
            borderRadius: 10,
            padding: "10px 12px",
          }}
        >
          <SlopeGauge value={data.slope_mean} />
        </div>
        <div
          style={{
            background: "var(--col-surface)",
            border: "1px solid var(--col-border-light)",
            borderRadius: 10,
            padding: "10px 12px",
          }}
        >
          <ElevationGauge value={data.elevation_mean} />
        </div>
      </div>

      {/* ── Soil Profile — context section ── */}
      <div className="divider" />
      <div
        style={{
          fontSize: 9.5,
          fontWeight: 700,
          letterSpacing: "0.6px",
          textTransform: "uppercase",
          color: "var(--col-text-4)",
          margin: "8px 0 6px",
          display: "flex",
          alignItems: "center",
          gap: 6,
        }}
      >
        <span>Soil Profile</span>
        <span
          style={{
            fontSize: 8.5,
            fontWeight: 500,
            color: "var(--col-text-4)",
            background: "var(--col-surface-2)",
            padding: "1px 5px",
            borderRadius: 4,
            border: "1px solid var(--col-border-light)",
          }}
          title="These values are contextual reference data — not direct suitability inputs."
        >
          Context Information
        </span>
      </div>

      {/* Soil texture composition bar */}
      {data.soil_sand !== null &&
        data.soil_clay !== null &&
        data.soil_silt !== null && (
          <div style={{ marginBottom: 10 }}>
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                marginBottom: 5,
              }}
            >
              {[
                { label: "Sand", value: data.soil_sand, color: "#d4920a" },
                { label: "Clay", value: data.soil_clay, color: "#92400e" },
                { label: "Silt", value: data.soil_silt, color: "#4b7eb8" },
              ].map(({ label, value, color }) => (
                <div key={label} style={{ display: "flex", alignItems: "center", gap: 3 }}>
                  <div
                    style={{
                      width: 9,
                      height: 9,
                      borderRadius: 2,
                      background: color,
                      opacity: 0.75,
                    }}
                  />
                  <span
                    style={{
                      fontSize: 9.5,
                      color: "var(--col-text-3)",
                      fontWeight: 600,
                    }}
                  >
                    {label}:{" "}
                    {value !== null ? `${value.toFixed(1)}%` : "N/A"}
                  </span>
                </div>
              ))}
            </div>
            {/* Stacked bar */}
            <div
              style={{
                height: 10,
                borderRadius: 99,
                overflow: "hidden",
                display: "flex",
                background: "var(--col-surface-2)",
              }}
            >
              {[
                { value: data.soil_sand, color: "#d4920a" },
                { value: data.soil_clay, color: "#92400e" },
                { value: data.soil_silt, color: "#4b7eb8" },
              ].map(({ value, color }, i) => (
                <motion.div
                  key={i}
                  initial={{ width: "0%" }}
                  animate={{ width: `${value ?? 0}%` }}
                  transition={{
                    duration: reducedMotion ? 0 : 0.65,
                    delay: reducedMotion ? 0 : 0.1 + i * 0.09,
                    ease: [0.25, 0.46, 0.45, 0.94],
                  }}
                  style={{ background: color, height: "100%", opacity: 0.7 }}
                />
              ))}
            </div>
          </div>
        )}

      <div className="env-grid">
        {soil
          .filter(s => s.label !== "Sand" && s.label !== "Clay" && s.label !== "Silt")
          .map(item => (
            <div key={item.label} className="env-cell">
              <div className="env-cell-label">{item.label}</div>
              <div className="env-cell-value">
                {fmt(item.value)}
                {item.unit && item.value !== null ? (
                  <span
                    style={{
                      fontSize: 9.5,
                      fontWeight: 500,
                      color: "var(--col-text-4)",
                      marginLeft: 2,
                    }}
                  >
                    {item.unit}
                  </span>
                ) : (
                  ""
                )}
              </div>
            </div>
          ))}
      </div>
    </motion.div>
  );
}
