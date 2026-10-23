import { useEffect, useState, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useReducedMotion } from "../../hooks/useReducedMotion";

interface Props {
  onEnter: () => void;
}

const CHIPS = [
  { label: "6 Crops", icon: "🌾", delay: 0.5 },
  { label: "250 m Grid", icon: "◫", delay: 0.65 },
  { label: "Coimbatore District", icon: "📍", delay: 0.8 },
  { label: "Seasonal Intelligence", icon: "🌤", delay: 0.95 },
  { label: "Explainable Decisions", icon: "⚡", delay: 1.1 },
];

function AgriVisual({ reduced }: { reduced: boolean }) {
  const [angle, setAngle] = useState(0);
  const [hoverX, setHoverX] = useState(0);
  const [hoverY, setHoverY] = useState(0);
  const animRef = useRef<number | null>(null);
  const startRef = useRef(performance.now());

  useEffect(() => {
    if (reduced) return;
    const loop = () => {
      const t = (performance.now() - startRef.current) / 1000;
      setAngle(t * 6);
      animRef.current = requestAnimationFrame(loop);
    };
    animRef.current = requestAnimationFrame(loop);
    return () => { if (animRef.current) cancelAnimationFrame(animRef.current); };
  }, [reduced]);

  const handleMouseMove = (e: React.MouseEvent<SVGSVGElement>) => {
    if (reduced) return;
    const rect = e.currentTarget.getBoundingClientRect();
    setHoverX(((e.clientX - rect.left - rect.width / 2) / (rect.width / 2)) * 12);
    setHoverY(((e.clientY - rect.top - rect.height / 2) / (rect.height / 2)) * 12);
  };

  const breathe = reduced ? 1 : 1 + 0.018 * Math.sin((performance.now() - startRef.current) / 1250);

  return (
    <svg
      viewBox="0 0 360 360"
      width="320"
      height="320"
      onMouseMove={handleMouseMove}
      onMouseLeave={() => { setHoverX(0); setHoverY(0); }}
      style={{
        display: "block",
        transform: `translate(${hoverX * 0.5}px, ${hoverY * 0.5}px)`,
        transition: reduced ? "none" : "transform 0.4s ease",
        filter: "drop-shadow(0 0 32px rgba(45,154,95,0.28))",
      }}
      aria-hidden="true"
    >
      {/* Outer grid rings */}
      {[110, 130, 155, 178].map((r, i) => (
        <circle
          key={r} cx="180" cy="180" r={r}
          fill="none"
          stroke={i % 2 === 0 ? "rgba(45,154,95,0.13)" : "rgba(29,111,164,0.09)"}
          strokeWidth={i === 0 ? 1.5 : 1}
          strokeDasharray={i % 2 === 0 ? "4 8" : "2 12"}
          style={reduced ? {} : {
            transformOrigin: "180px 180px",
            animation: `agri-ring-spin ${18 + i * 6}s linear ${i % 2 === 0 ? "normal" : "reverse"} infinite`,
          }}
        />
      ))}

      {/* Topographic contour arcs */}
      {[40, 60, 80].map((d, i) => (
        <path
          key={d}
          d={`M ${180 - d} 180 Q 180 ${180 - d * 1.2} ${180 + d} 180 Q 180 ${180 + d * 0.7} ${180 - d} 180`}
          fill="none"
          stroke={`rgba(45,154,95,${0.12 - i * 0.03})`}
          strokeWidth="1"
        />
      ))}

      {/* Cardinal irrigation lines */}
      {[0, 90, 180, 270].map((deg) => {
        const rad = (deg * Math.PI) / 180;
        return (
          <line
            key={deg}
            x1={180 + Math.cos(rad) * 80} y1={180 + Math.sin(rad) * 80}
            x2={180 + Math.cos(rad) * 108} y2={180 + Math.sin(rad) * 108}
            stroke="rgba(29,111,164,0.38)"
            strokeWidth="1"
            strokeDasharray="3 4"
            style={reduced ? {} : { animation: "agri-dash-flow 2.5s linear infinite" }}
          />
        );
      })}

      {/* 8 radial terrain spokes */}
      {Array.from({ length: 8 }, (_, i) => {
        const rad = (i * 45 * Math.PI) / 180;
        return (
          <line
            key={i}
            x1="180" y1="180"
            x2={180 + Math.cos(rad) * 76} y2={180 + Math.sin(rad) * 76}
            stroke="rgba(45,154,95,0.15)" strokeWidth="0.75"
          />
        );
      })}

      {/* Central rotating group */}
      <g style={{
        transformOrigin: "180px 180px",
        transform: `rotate(${angle}deg) scale(${breathe})`,
      }}>
        {/* 6-petal leaf silhouette */}
        {Array.from({ length: 6 }, (_, i) => {
          const rad = (i * 60 * Math.PI) / 180;
          const cx = 180 + Math.cos(rad) * 30;
          const cy = 180 + Math.sin(rad) * 30;
          return (
            <ellipse
              key={i} cx={cx} cy={cy} rx="18" ry="9"
              fill={i % 2 === 0 ? "rgba(45,154,95,0.28)" : "rgba(29,111,164,0.18)"}
              stroke={i % 2 === 0 ? "rgba(45,154,95,0.55)" : "rgba(29,111,164,0.4)"}
              strokeWidth="0.75"
              style={{ transformOrigin: `${cx}px ${cy}px`, transform: `rotate(${i * 60}deg)` }}
            />
          );
        })}
        {/* Hexagonal precision grid */}
        <polygon
          points="180,154 200,165 200,187 180,198 160,187 160,165"
          fill="rgba(45,154,95,0.08)" stroke="rgba(45,154,95,0.6)" strokeWidth="1"
        />
        {/* Core seed */}
        <circle cx="180" cy="180" r="16" fill="rgba(13,51,33,0.9)" stroke="rgba(45,154,95,0.95)" strokeWidth="1.5" />
        <circle cx="180" cy="180" r="7" fill="rgba(61,186,114,0.75)" />
        <circle cx="180" cy="180" r="3" fill="#3dba72" />
      </g>

      {/* Corner accent dots */}
      {[[100, 100], [260, 100], [100, 260], [260, 260]].map(([x, y]) => (
        <circle key={`${x}-${y}`} cx={x} cy={y} r="2" fill="rgba(45,154,95,0.3)" />
      ))}
    </svg>
  );
}

function FieldContourBg() {
  return (
    <svg
      aria-hidden="true"
      style={{
        position: "absolute", inset: 0, width: "100%", height: "100%",
        opacity: 0.45, pointerEvents: "none", zIndex: 0,
      }}
      preserveAspectRatio="xMidYMid slice"
    >
      <defs>
        <pattern id="intro-field-grid" x="0" y="0" width="40" height="40" patternUnits="userSpaceOnUse">
          <path d="M 40 0 L 0 0 0 40" fill="none" stroke="rgba(45,154,95,0.07)" strokeWidth="0.5" />
        </pattern>
        <pattern id="intro-crop-rows" x="0" y="0" width="80" height="14" patternUnits="userSpaceOnUse">
          <line x1="0" y1="7" x2="80" y2="7" stroke="rgba(45,154,95,0.045)" strokeWidth="1" strokeDasharray="6 6" />
        </pattern>
      </defs>
      <rect width="100%" height="100%" fill="url(#intro-field-grid)" />
      <rect width="100%" height="100%" fill="url(#intro-crop-rows)" />
      {[35, 45, 55, 65].map((r) => (
        <ellipse key={r} cx="50%" cy="48%" rx={`${r}%`} ry={`${r * 0.6}%`}
          fill="none" stroke="rgba(45,154,95,0.04)" strokeWidth="1" />
      ))}
    </svg>
  );
}

export function CinematicIntro({ onEnter }: Props) {
  const reduced = useReducedMotion();
  const [exiting, setExiting] = useState(false);

  const handleEnter = () => {
    if (exiting) return;
    setExiting(true);
    setTimeout(onEnter, reduced ? 80 : 850);
  };

  // Keyboard shortcut: Space / Enter
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.code === "Space" || e.code === "Enter") handleEnter();
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  });

  const easeOut = [0.25, 0.46, 0.45, 0.94] as [number, number, number, number];
  const easeIn  = [0.4,  0,    0.2,  1   ] as [number, number, number, number];

  const containerAnim = {
    hidden:  { opacity: 0 },
    visible: { opacity: 1, transition: { duration: reduced ? 0.1 : 0.55, ease: easeOut } },
    exit:    { opacity: 0, scale: reduced ? 1 : 1.03, transition: { duration: reduced ? 0.08 : 0.7, ease: easeIn } },
  };

  const headerAnim = {
    hidden:  { opacity: 0, y: reduced ? 0 : -22 },
    visible: { opacity: 1, y: 0, transition: { duration: reduced ? 0.1 : 0.65, delay: 0.15, ease: easeOut } },
    exit:    { opacity: 0, y: reduced ? 0 : -14, transition: { duration: reduced ? 0.05 : 0.4 } },
  };

  const visualAnim = {
    hidden:  { opacity: 0, scale: reduced ? 1 : 0.84 },
    visible: { opacity: 1, scale: 1, transition: { duration: reduced ? 0.1 : 0.85, delay: 0.08, ease: [0.2, 0.8, 0.2, 1] as [number,number,number,number] } },
    exit:    { opacity: 0, scale: reduced ? 1 : 1.12, y: reduced ? 0 : -36, transition: { duration: reduced ? 0.05 : 0.6, ease: easeIn } },
  };

  const ctaAnim = {
    hidden:  { opacity: 0, y: reduced ? 0 : 18 },
    visible: { opacity: 1, y: 0, transition: { duration: reduced ? 0.1 : 0.6, delay: 1.35, ease: easeOut } },
    exit:    { opacity: 0, y: reduced ? 0 : 20, transition: { duration: reduced ? 0.05 : 0.32 } },
  };

  return (
    <AnimatePresence mode="wait">
      {!exiting && (
        <motion.div
          key="cinematic-intro"
          variants={containerAnim}
          initial="hidden"
          animate="visible"
          exit="exit"
          style={{
            position: "fixed", inset: 0, zIndex: 9000,
            display: "flex", flexDirection: "column",
            alignItems: "center", justifyContent: "center",
            background: "linear-gradient(160deg, #061a0e 0%, #0d3321 35%, #0f2d1e 65%, #071610 100%)",
            overflow: "hidden",
          }}
        >
          <FieldContourBg />

          {/* Skip */}
          <button
            onClick={handleEnter}
            className="intro-skip-btn"
            aria-label="Skip intro"
          >
            Skip
          </button>

          {/* Header */}
          <motion.div variants={headerAnim} initial="hidden" animate="visible" exit="exit"
            style={{ textAlign: "center", marginBottom: 36, zIndex: 2, position: "relative" }}
          >
            <div className="intro-eyebrow-badge">
              <div className="intro-eyebrow-dot" />
              <span>Precision Agriculture Intelligence</span>
            </div>
            <h1 className="intro-headline">
              <span className="intro-headline-primary">AGRISPATIAL</span>
              <span className="intro-headline-secondary">INTELLIGENCE</span>
            </h1>
            <p className="intro-subtext">
              250 m spatial crop suitability · seasonal decision support · Coimbatore District
            </p>
          </motion.div>

          {/* Central visual + chips */}
          <motion.div variants={visualAnim} initial="hidden" animate="visible" exit="exit"
            style={{ position: "relative", zIndex: 2 }}
          >
            <AgriVisual reduced={reduced} />

            {CHIPS.map((chip, i) => {
              const angles = [-62, -22, 18, 58, 112];
              const radii  = [172, 168, 168, 172, 162];
              const rad = (angles[i] * Math.PI) / 180;
              return (
                <motion.div
                  key={chip.label}
                  initial={{ opacity: 0, scale: 0.65 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.65 }}
                  transition={{ delay: chip.delay, duration: reduced ? 0.1 : 0.42, ease: easeOut }}
                  className="intro-chip"
                  style={{
                    position: "absolute",
                    left: 160 + Math.cos(rad) * radii[i],
                    top:  160 + Math.sin(rad) * radii[i],
                    transform: "translate(-50%,-50%)",
                  }}
                >
                  <span>{chip.icon}</span>
                  <span>{chip.label}</span>
                </motion.div>
              );
            })}
          </motion.div>

          {/* CTA */}
          <motion.div variants={ctaAnim} initial="hidden" animate="visible" exit="exit"
            style={{ marginTop: 48, zIndex: 2, textAlign: "center" }}
          >
            <button onClick={handleEnter} className="intro-enter-btn" id="intro-enter-btn">
              <span>ENTER COMMAND CENTER</span>
              <span className="intro-enter-arrow">→</span>
            </button>
            <div className="intro-cta-hint">
              or press&nbsp;
              <kbd className="intro-kbd">Space</kbd>
              &nbsp;/&nbsp;
              <kbd className="intro-kbd">↵</kbd>
              &nbsp;to enter
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
