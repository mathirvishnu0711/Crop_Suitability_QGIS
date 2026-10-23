import { motion } from "framer-motion";
import type { LongTermRecommendation } from "../../types/api";
import { useReducedMotion } from "../../hooks/useReducedMotion";

const EASE_OUT = [0.25, 0.46, 0.45, 0.94] as [number, number, number, number];

interface Props { data: LongTermRecommendation }

const CROP_COLOR: Record<string, string> = {
  maize:     "green",
  coconut:   "purple",
  rice:      "blue",
  sorghum:   "amber",
  groundnut: "amber",
  cotton:    "soil",
};

export function CropRankingCard({ data }: Props) {
  const reducedMotion = useReducedMotion();

  const ranking = [
    { crop: data.best_crop,   score: data.best_score,   rank: 1 },
    { crop: data.second_crop, score: data.second_score, rank: 2 },
    { crop: data.third_crop,  score: data.third_score,  rank: 3 },
  ];

  return (
    <motion.div
      className="card"
      initial={reducedMotion ? {} : { opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: reducedMotion ? 0 : 0.28, ease: EASE_OUT }}
    >
      <div className="card-header">
        <div className="card-title-section">
          <div className="card-title-icon green">🌾</div>
          <span className="card-title">Long-term Suitability Ranking</span>
        </div>
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: 2 }}>
        {ranking.map((r, i) => {
          const pct = Math.round(r.score * 100);
          const color = CROP_COLOR[r.crop] || "green";
          const staggerDelay = reducedMotion ? 0 : i * 0.1;

          return (
            <motion.div
              key={r.crop}
              className="rank-item"
              style={{ borderBottom: r.rank < 3 ? "1px solid var(--col-border-light)" : "none" }}
              initial={reducedMotion ? {} : { opacity: 0, x: -8 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: reducedMotion ? 0 : 0.3, delay: staggerDelay, ease: EASE_OUT }}
            >
              <div className={`rank-badge r${r.rank}`}>{r.rank}</div>
              <div style={{ flex: 1 }}>
                <div style={{
                  display: "flex", alignItems: "center",
                  justifyContent: "space-between", marginBottom: 5,
                }}>
                  <span className="rank-crop-name">{r.crop}</span>
                  <span style={{
                    fontSize: 11, fontWeight: 700,
                    fontFamily: "var(--font-mono)", color: "var(--col-text-2)",
                  }}>
                    {pct}/100
                  </span>
                </div>

                {/* Animated score bar: width transitions from 0 to actual % */}
                <div className="score-bar-wrap" style={{ gap: 0 }}>
                  <div className="score-bar-track">
                    <motion.div
                      className={`score-bar-fill ${color}`}
                      initial={{ width: "0%" }}
                      animate={{ width: `${pct}%` }}
                      transition={{
                        duration: reducedMotion ? 0 : 0.65,
                        delay: reducedMotion ? 0 : 0.08 + staggerDelay,
                        ease: [0.25, 0.46, 0.45, 0.94],
                      }}
                    />
                  </div>
                </div>
              </div>
            </motion.div>
          );
        })}
      </div>
    </motion.div>
  );
}
