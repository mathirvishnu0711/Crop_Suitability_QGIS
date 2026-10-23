import { AnimatePresence, motion, type Transition } from "framer-motion";
import type { CellSummary } from "../../types/api";
import { HeroRecommendationCard } from "./HeroRecommendationCard";
import { LocationInfoCard } from "./LocationInfoCard";
import { CropRankingCard } from "./CropRankingCard";
import { SeasonalCard } from "./SeasonalCard";
import { EnvironmentCard } from "./EnvironmentCard";
import { ExplainCard } from "./ExplainCard";
import { ComparisonCard } from "./ComparisonCard";
import { WhatIfCard } from "./WhatIfCard";
import { ImprovementCard } from "./ImprovementCard";
import { ResearchCard } from "./ResearchCard";
import { useReducedMotion } from "../../hooks/useReducedMotion";

interface Props {
  summary: CellSummary;
  cellId: number;
  activeTab: string;
  onTabChange: (tab: string) => void;
}

const TABS = [
  { id: "overview",  label: "Overview",    tooltip: "Crop ranking, location details, and environment" },
  { id: "season",    label: "Season",      tooltip: "Seasonal suitability and planting calendar for Sept 2026" },
  { id: "explain",   label: "Explain",     tooltip: "Why this crop? Factor analysis and component scores" },
  { id: "decision",  label: "Decision Lab", tooltip: "Compare crops, run what-if scenarios, explore improvement potential" },
  { id: "research",  label: "Research",    tooltip: "Experimental maize ML evidence — not used for primary recommendation" },
];

// easeOut bezier — avoids string literal "easeOut" which isn't in Framer's Easing type
const EASE_OUT = [0.25, 0.46, 0.45, 0.94] as [number, number, number, number];

export function IntelligencePanel({ summary, cellId, activeTab, onTabChange }: Props) {
  const bestCrop = summary.long_term?.best_crop || "";
  const reducedMotion = useReducedMotion();

  // Shared content-area transition
  const contentTransition: Transition = {
    duration: reducedMotion ? 0 : 0.22,
    ease: reducedMotion ? [1, 0, 0, 1] as [number, number, number, number] : EASE_OUT,
  };

  const initial = reducedMotion ? {} : { opacity: 0, y: 10 };
  const exit    = reducedMotion ? {} : { opacity: 0, y: -6 };

  return (
    <>
      {/* Panel header: Hero card + location + tabs */}
      <div className="right-panel-header">
        {/* Hero recommendation */}
        <HeroRecommendationCard data={summary} />

        {/* Tab strip */}
        <div className="right-panel-tabs">
          {TABS.map((tab) => (
            <button
              key={tab.id}
              id={`tab-${tab.id}`}
              className={`panel-tab${activeTab === tab.id ? " active" : ""}`}
              onClick={() => onTabChange(tab.id)}
              title={tab.tooltip}
            >
              {tab.label}
              {tab.id === "research" && (
                <span style={{ fontSize: 8, verticalAlign: "super", opacity: 0.6, marginLeft: 2 }}>⚗</span>
              )}
            </button>
          ))}
        </div>
      </div>

      {/* Scrollable content — tab content fades/slides in */}
      <div className="right-panel-content">
        <AnimatePresence mode="wait" initial={false}>
          {activeTab === "overview" && (
            <motion.div
              key="tab-overview"
              initial={initial}
              animate={{ opacity: 1, y: 0 }}
              exit={exit}
              transition={contentTransition}
              style={{ display: "flex", flexDirection: "column", gap: 10 }}
            >
              <LocationInfoCard data={summary} />
              <CropRankingCard data={summary.long_term} />
              <EnvironmentCard data={summary.environment} />
            </motion.div>
          )}

          {activeTab === "season" && (
            <motion.div
              key="tab-season"
              initial={initial}
              animate={{ opacity: 1, y: 0 }}
              exit={exit}
              transition={contentTransition}
            >
              <SeasonalCard seasonal={summary.seasonal} plantNow={summary.plant_now} />
            </motion.div>
          )}

          {activeTab === "explain" && (
            <motion.div
              key="tab-explain"
              initial={initial}
              animate={{ opacity: 1, y: 0 }}
              exit={exit}
              transition={contentTransition}
            >
              <ExplainCard data={summary.explanation} />
            </motion.div>
          )}

          {activeTab === "decision" && (
            <motion.div
              key="tab-decision"
              initial={initial}
              animate={{ opacity: 1, y: 0 }}
              exit={exit}
              transition={contentTransition}
              style={{ display: "flex", flexDirection: "column", gap: 10 }}
            >
              <ComparisonCard data={summary.long_term} cellId={cellId} />
              <WhatIfCard cellId={cellId} currentCrop={bestCrop} environment={summary.environment} />
              <ImprovementCard cellId={cellId} currentCrop={bestCrop} />
            </motion.div>
          )}

          {activeTab === "research" && (
            <motion.div
              key="tab-research"
              initial={initial}
              animate={{ opacity: 1, y: 0 }}
              exit={exit}
              transition={contentTransition}
            >
              <ResearchCard data={summary.maize_ml} />
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </>
  );
}
