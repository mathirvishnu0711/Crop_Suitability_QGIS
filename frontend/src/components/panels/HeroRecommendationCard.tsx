/**
 * HeroRecommendationCard — Phase 13C upgrade.
 * Premium command-center style crop recommendation hero.
 * Crop-specific color, large score ring, animated alternatives.
 * All displayed values remain identical to backend data.
 */
import { motion, AnimatePresence, type Transition } from "framer-motion";
import type { CellSummary } from "../../types/api";
import { useReducedMotion } from "../../hooks/useReducedMotion";
import { useCountUp } from "../../hooks/useCountUp";
import { getCropIdentity } from "../../data/cropIdentity";
import { CropIcon } from "../common/CropIcon";

interface Props {
  data: CellSummary;
}

const CERTAINTY_LABEL: Record<string, string> = {
  high:     "High Certainty",
  moderate: "Moderate Certainty",
  low:      "Low Certainty",
  very_low: "Very Low Certainty",
};

const EASE_OUT = [0.25, 0.46, 0.45, 0.94] as [number, number, number, number];

const CERTAINTY_TOOLTIP: Record<string, string> = {
  high:     "Top crop leads clearly — scores are well-separated.",
  moderate: "Top crop has a moderate lead over alternatives.",
  low:      "Top crops have similar scores — not model uncertainty.",
  very_low: "Multiple crops are nearly equivalent for this location.",
};

// Animated SVG score ring — Phase 13C: larger, with glow track
function ScoreRing({
  score,
  color,
  reducedMotion,
}: {
  score: number;
  color: string;
  reducedMotion: boolean;
}) {
  const r = 34;
  const circumference = 2 * Math.PI * r;
  const filled = Math.round((score / 100) * circumference);

  return (
    <div style={{ position: "relative", width: 80, height: 80, flexShrink: 0 }}>
      <svg
        width="80"
        height="80"
        viewBox="0 0 80 80"
        style={{ transform: "rotate(-90deg)" }}
        aria-hidden="true"
      >
        {/* Outer glow track */}
        <circle
          cx="40" cy="40" r={r + 4}
          fill="none"
          stroke={`${color}15`}
          strokeWidth="10"
        />
        {/* Base track */}
        <circle
          cx="40" cy="40" r={r}
          fill="none"
          stroke="rgba(255,255,255,0.08)"
          strokeWidth="6"
        />
        {/* Animated fill arc */}
        <motion.circle
          cx="40" cy="40" r={r}
          fill="none"
          stroke={color}
          strokeWidth="6"
          strokeLinecap="round"
          strokeDasharray={circumference}
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset: circumference - filled }}
          transition={{
            duration: reducedMotion ? 0 : 1.1,
            delay: reducedMotion ? 0 : 0.2,
            ease: [0.25, 0.46, 0.45, 0.94],
          }}
          style={{ filter: `drop-shadow(0 0 6px ${color}99)` }}
        />
        {/* Secondary inner ring decoration */}
        <circle
          cx="40" cy="40" r={r - 8}
          fill="none"
          stroke={`${color}20`}
          strokeWidth="1"
        />
      </svg>
      {/* Center score text */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        <div
          style={{
            fontSize: 22,
            fontWeight: 800,
            color: "#fff",
            lineHeight: 1,
            fontFamily: "var(--font-mono)",
            letterSpacing: "-0.5px",
          }}
        >
          {score}
        </div>
        <div
          style={{
            fontSize: 8.5,
            color: "rgba(255,255,255,0.4)",
            letterSpacing: "0.3px",
            fontWeight: 600,
          }}
        >
          /100
        </div>
      </div>
    </div>
  );
}

// Inline compact score bar for alternatives
function MiniScoreBar({
  pct,
  color,
  reducedMotion,
  delay,
}: {
  pct: number;
  color: string;
  reducedMotion: boolean;
  delay: number;
}) {
  return (
    <div
      style={{
        height: 3,
        borderRadius: 99,
        background: "rgba(255,255,255,0.1)",
        overflow: "hidden",
        marginTop: 3,
      }}
    >
      <motion.div
        initial={{ width: "0%" }}
        animate={{ width: `${pct}%` }}
        transition={{
          duration: reducedMotion ? 0 : 0.5,
          delay: reducedMotion ? 0 : delay,
          ease: EASE_OUT,
        }}
        style={{
          height: "100%",
          borderRadius: 99,
          background: `linear-gradient(90deg, ${color}88, ${color})`,
        }}
      />
    </div>
  );
}

export function HeroRecommendationCard({ data }: Props) {
  const lt = data.long_term;
  const pct = Math.round(lt.best_score * 100);
  const conf = lt.ranking_confidence || "low";
  const reducedMotion = useReducedMotion();
  const cropId = getCropIdentity(lt.best_crop);

  const animatedScore = useCountUp(pct, 900, reducedMotion);
  const fadeSlideTransition: Transition = {
    duration: reducedMotion ? 0 : 0.32,
    ease: EASE_OUT,
  };

  return (
    <div
      className="hero-card"
      style={{
        background: `linear-gradient(140deg,
          ${cropId.color}28 0%,
          var(--col-forest) 30%,
          var(--col-forest-mid) 70%,
          ${cropId.color}18 100%)`,
        borderColor: `${cropId.color}40`,
        position: "relative",
        overflow: "hidden",
      }}
    >
      {/* Ambient radial glow — top right */}
      <div
        style={{
          position: "absolute",
          top: -30,
          right: -30,
          width: 140,
          height: 140,
          borderRadius: "50%",
          background: `radial-gradient(circle, ${cropId.color}30 0%, transparent 70%)`,
          pointerEvents: "none",
        }}
      />
      {/* Bottom-left subtle glow */}
      <div
        style={{
          position: "absolute",
          bottom: -20,
          left: -10,
          width: 80,
          height: 80,
          borderRadius: "50%",
          background: `radial-gradient(circle, ${cropId.color}15 0%, transparent 70%)`,
          pointerEvents: "none",
        }}
      />

      {/* ── Top Row: Crop identity + Score ring ── */}
      <div
        style={{
          display: "flex",
          alignItems: "flex-start",
          justifyContent: "space-between",
          gap: 12,
          position: "relative",
        }}
      >
        <div style={{ flex: 1, minWidth: 0 }}>
          {/* Label row */}
          <div
            style={{
              fontSize: 9.5,
              fontWeight: 700,
              letterSpacing: "1.2px",
              textTransform: "uppercase",
              color: "rgba(255,255,255,0.4)",
              marginBottom: 6,
              display: "flex",
              alignItems: "center",
              gap: 6,
            }}
          >
            <div
              className="hud-scan-dot"
              style={{
                width: 6,
                height: 6,
                borderRadius: "50%",
                background: cropId.color,
                boxShadow: `0 0 6px ${cropId.color}`,
                flexShrink: 0,
              }}
            />
            Primary Recommendation
          </div>

          {/* Crop icon + name — animate together on cell change */}
          <AnimatePresence mode="wait">
            <motion.div
              key={lt.best_crop}
              initial={reducedMotion ? {} : { opacity: 0, x: -14 }}
              animate={{ opacity: 1, x: 0 }}
              exit={reducedMotion ? {} : { opacity: 0, x: 14 }}
              transition={{ duration: reducedMotion ? 0 : 0.3, ease: EASE_OUT }}
              style={{ display: "flex", alignItems: "center", gap: 10 }}
            >
              {/* Premium crop icon badge */}
              <div
                className="crop-icon-badge"
                style={{
                  width: 42,
                  height: 42,
                  borderRadius: 11,
                  flexShrink: 0,
                  background: `linear-gradient(135deg, ${cropId.color}40 0%, ${cropId.color}20 100%)`,
                  border: `1.5px solid ${cropId.color}55`,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  boxShadow: `0 0 12px ${cropId.color}33, inset 0 1px 0 rgba(255,255,255,0.1)`,
                }}
              >
                <CropIcon crop={lt.best_crop} size={24} strokeWidth={1.8} />
              </div>
              <div>
                <div
                  className="hero-crop-name"
                  style={{ color: "#fff", textShadow: `0 0 20px ${cropId.color}44` }}
                >
                  {lt.best_crop}
                </div>
                <div
                  style={{
                    fontSize: 10,
                    color: cropId.color,
                    opacity: 0.9,
                    fontWeight: 600,
                    letterSpacing: "0.3px",
                    marginTop: 1,
                  }}
                >
                  {cropId.note}
                </div>
              </div>
            </motion.div>
          </AnimatePresence>

          <div className="hero-crop-score" style={{ marginTop: 5, fontSize: 10.5 }}>
            Long-term Agronomic Suitability
          </div>
        </div>

        {/* Animated score ring */}
        <AnimatePresence mode="wait">
          <motion.div
            key={`ring-${lt.best_crop}`}
            initial={reducedMotion ? {} : { scale: 0.6, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            exit={reducedMotion ? {} : { scale: 0.8, opacity: 0 }}
            transition={{
              duration: reducedMotion ? 0 : 0.5,
              delay: reducedMotion ? 0 : 0.08,
              ease: [0.34, 1.4, 0.64, 1] as [number, number, number, number],
            }}
          >
            <ScoreRing
              score={animatedScore}
              color={cropId.color}
              reducedMotion={reducedMotion}
            />
          </motion.div>
        </AnimatePresence>
      </div>

      {/* ── Certainty badge + note ── */}
      <motion.div
        style={{ marginTop: 10, display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}
        initial={reducedMotion ? {} : { opacity: 0, y: 6 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ ...fadeSlideTransition, delay: reducedMotion ? 0 : 0.15 }}
      >
        <AnimatePresence mode="wait">
          <motion.span
            key={conf}
            className={`certainty-badge ${conf}`}
            initial={reducedMotion ? {} : { opacity: 0, scale: 0.88 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={reducedMotion ? {} : { opacity: 0, scale: 0.88 }}
            transition={{ duration: reducedMotion ? 0 : 0.22, ease: EASE_OUT }}
            title={CERTAINTY_TOOLTIP[conf] || ""}
            style={{
              background: "rgba(255,255,255,0.08)",
              color:
                conf === "high"
                  ? "#3dba72"
                  : conf === "moderate"
                  ? "#60b0f0"
                  : conf === "low"
                  ? "#fbbf24"
                  : "#f87171",
              border: "1px solid rgba(255,255,255,0.12)",
              cursor: "help",
            }}
          >
            <span style={{ fontSize: 10 }}>
              {conf === "high" ? "●" : conf === "moderate" ? "◑" : "○"}
            </span>
            {CERTAINTY_LABEL[conf] || conf}
            <span style={{ fontSize: 9, opacity: 0.6, marginLeft: 2 }}>ⓘ</span>
          </motion.span>
        </AnimatePresence>
        {lt.ranking_margin < 0.05 && (
          <span style={{ fontSize: 9.5, color: "#fbbf24", opacity: 0.85 }}>
            · Top crops closely matched
          </span>
        )}
      </motion.div>

      {/* Certainty explanation */}
      <motion.div
        style={{
          marginTop: 5,
          fontSize: 10,
          color: "rgba(255,255,255,0.38)",
          lineHeight: 1.45,
        }}
        initial={reducedMotion ? {} : { opacity: 0, y: 6 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ ...fadeSlideTransition, delay: reducedMotion ? 0 : 0.2 }}
      >
        {conf === "low" || conf === "very_low"
          ? "Low certainty = similar suitability scores across top crops — not model unreliability."
          : "Scores reflect multi-factor agronomic suitability: soil, rainfall, slope, and temperature."}
      </motion.div>

      {/* ── Divider ── */}
      <div
        style={{
          height: 1,
          margin: "10px 0 8px",
          background: `linear-gradient(90deg, ${cropId.color}30, rgba(255,255,255,0.06), transparent)`,
        }}
      />

      {/* ── Alternatives comparison — staggered with mini score bars ── */}
      <div
        className="hero-alternatives"
        style={{ marginTop: 0, gap: 6, alignItems: "stretch" }}
      >
        {[
          { rank: 2, crop: lt.second_crop, score: lt.second_score },
          { rank: 3, crop: lt.third_crop, score: lt.third_score },
        ].map((alt, i) => {
          const altId = getCropIdentity(alt.crop);
          const altPct = Math.round(alt.score * 100);
          return (
            <motion.div
              key={alt.crop}
              className="hero-alt-chip"
              initial={reducedMotion ? {} : { opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{
                duration: reducedMotion ? 0 : 0.3,
                delay: reducedMotion ? 0 : 0.26 + i * 0.09,
                ease: EASE_OUT,
              }}
              style={{
                display: "flex",
                flexDirection: "column",
                gap: 2,
                flex: 1,
                background: `linear-gradient(135deg, ${altId.color}15, rgba(255,255,255,0.06))`,
                border: `1px solid ${altId.color}25`,
                padding: "6px 10px",
              }}
            >
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 5,
                }}
              >
                <CropIcon crop={alt.crop} size={12} strokeWidth={2.2} />
                <span className="hero-alt-rank">#{alt.rank}</span>
                <span
                  style={{
                    textTransform: "capitalize",
                    color: "rgba(255,255,255,0.78)",
                    fontSize: 11,
                    flex: 1,
                  }}
                >
                  {alt.crop}
                </span>
                <span
                  style={{
                    fontSize: 11,
                    fontFamily: "var(--font-mono)",
                    color: altId.color,
                    fontWeight: 700,
                  }}
                >
                  {altPct}
                </span>
              </div>
              <MiniScoreBar
                pct={altPct}
                color={altId.color}
                reducedMotion={reducedMotion}
                delay={0.32 + i * 0.09}
              />
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}
