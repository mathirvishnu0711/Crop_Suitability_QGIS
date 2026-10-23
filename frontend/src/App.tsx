import { useEffect, useState, useCallback } from "react";
import { CropMap } from "./components/map/CropMap";
import { TopBar } from "./components/shell/TopBar";
import { NavRail } from "./components/shell/NavRail";
import { IntelligencePanel } from "./components/panels/IntelligencePanel";
import { CropBotPanel } from "./components/cropbot/CropBotPanel";
import { CinematicIntro } from "./components/intro/CinematicIntro";
import { useSelection } from "./hooks/useSelection";
import { useCellSummary } from "./hooks/useCellSummary";
import { useSelectionWebSocket } from "./hooks/useSelectionWebSocket";
import { api } from "./api/client";
import { AnimatePresence, motion } from "framer-motion";
import { useReducedMotion } from "./hooks/useReducedMotion";

// Nav section → panel tab mapping
const NAV_TO_TAB: Record<string, string> = {
  overview: "overview",
  map:      "overview",
  season:   "season",
  explain:  "explain",
  decision: "decision",
  research: "research",
};

export default function App() {
  const reduced = useReducedMotion();

  const {
    cellId, lat, lon,
    loading: selLoading, error: selError,
    select, restore, setFromEvent,
  } = useSelection();

  const {
    summary, loading: sumLoading, error: sumError,
    fetchSummary,
  } = useCellSummary();

  const [backendOk, setBackendOk] = useState<boolean | null>(null);
  const [noSelection, setNoSelection] = useState(false);
  const [activeNav, setActiveNav] = useState("overview");
  const [activeTab, setActiveTab] = useState("overview");

  /* ── Phase 13E: UI mode state ── */
  const [showIntro, setShowIntro] = useState(true);
  const [dashboardVisible, setDashboardVisible] = useState(false);
  const [presentationMode, setPresentationMode] = useState(false);

  const handleEnterCommandCenter = useCallback(() => {
    setShowIntro(false);
    setTimeout(() => setDashboardVisible(true), reduced ? 40 : 100);
  }, [reduced]);

  const handleReturnToIntro = useCallback(() => {
    setPresentationMode(false);
    setDashboardVisible(false);
    setTimeout(() => setShowIntro(true), 150);
  }, []);

  /* ── Nav → Tab sync ── */
  const handleNavChange = (section: string) => {
    setActiveNav(section);
    setActiveTab(NAV_TO_TAB[section] || "overview");
  };

  /* ── Tab → Nav sync (partial) ── */
  const handleTabChange = (tab: string) => {
    setActiveTab(tab);
    const navEntry = Object.entries(NAV_TO_TAB).find(([, v]) => v === tab);
    if (navEntry) setActiveNav(navEntry[0]);
  };

  /* ── WebSocket events from QGIS ── */
  const handleWsEvent = useCallback(
    (event: { cell_id: number; latitude: number; longitude: number }) => {
      setFromEvent(event);
      setNoSelection(false);
      fetchSummary(event.cell_id);
    },
    [setFromEvent, fetchSummary]
  );

  const handleWsReconnect = useCallback(() => {
    restore().then((cid) => {
      if (cid) {
        fetchSummary(cid);
        setNoSelection(false);
      }
    });
  }, [restore, fetchSummary]);

  const { connected: wsConnected } = useSelectionWebSocket(
    "demo",
    handleWsEvent,
    handleWsReconnect
  );

  /* ── Backend health check ── */
  useEffect(() => {
    api.health().then(() => setBackendOk(true)).catch(() => setBackendOk(false));
  }, []);

  /* ── Restore previous selection on mount ── */
  useEffect(() => {
    restore().then((cid) => {
      if (cid) {
        fetchSummary(cid);
        setNoSelection(false);
      } else {
        setNoSelection(true);
      }
    });
  }, [restore, fetchSummary]);

  /* ── Map click handler ── */
  const handleMapClick = async (latitude: number, longitude: number) => {
    const cid = await select(latitude, longitude);
    if (cid) {
      setNoSelection(false);
      fetchSummary(cid);
    }
  };

  const isLoading = selLoading || sumLoading;
  const hasError = selError || sumError;

  const dashboardVariants = {
    hidden:  { opacity: 0, scale: reduced ? 1 : 1.015 },
    visible: {
      opacity: 1, scale: 1,
      transition: { duration: reduced ? 0.1 : 0.65, ease: [0.25, 0.46, 0.45, 0.94] as [number,number,number,number] },
    },
    exit: { opacity: 0, transition: { duration: reduced ? 0.05 : 0.3 } },
  };

  return (
    <>
      {/* ── Cinematic Intro ── */}
      <AnimatePresence>
        {showIntro && <CinematicIntro onEnter={handleEnterCommandCenter} />}
      </AnimatePresence>

      {/* ── Dashboard ── */}
      <AnimatePresence>
        {dashboardVisible && (
          <motion.div
            key="dashboard"
            variants={dashboardVariants}
            initial="hidden"
            animate="visible"
            exit="exit"
            style={{ height: "100vh", width: "100vw", position: "relative" }}
          >
            <div className={`app-shell${presentationMode ? " presentation-mode" : ""}`}>
              <div className="field-contour-bg" aria-hidden="true" />

              <TopBar
                backendOk={backendOk}
                wsConnected={wsConnected}
                presentationMode={presentationMode}
                onTogglePresentation={() => setPresentationMode((p) => !p)}
                onReturnToIntro={handleReturnToIntro}
              />

              <NavRail activeSection={activeNav} onSectionChange={handleNavChange} />

              <div className="map-zone">
                <div className="map-container-wrapper">
                  <CropMap
                    selectedLat={lat}
                    selectedLon={lon}
                    selectedCellId={cellId}
                    onMapClick={handleMapClick}
                    bestCrop={summary?.long_term?.best_crop ?? null}
                    bestScore={summary?.long_term?.best_score ?? null}
                    resolution={summary?.location?.resolution_m ?? null}
                  />
                </div>
              </div>

              <div className="right-panel">
                {isLoading && !summary && (
                  <div style={{ padding: 16 }}>
                    <div className="loading-pulse">
                      <div className="loading-spinner" />
                      {selLoading ? "Resolving location…" : "Loading cell data…"}
                    </div>
                  </div>
                )}

                {hasError && !isLoading && (
                  <div style={{ padding: 16 }}>
                    <div className="alert-strip red">
                      {selError || sumError}
                      {sumError && cellId && (
                        <button
                          onClick={() => fetchSummary(cellId)}
                          style={{ display: "block", marginTop: 6, fontSize: 11, fontWeight: 700, color: "var(--col-irrigation)", background: "none", border: "none", cursor: "pointer", padding: 0 }}
                        >
                          ↺ Retry
                        </button>
                      )}
                    </div>
                  </div>
                )}

                {noSelection && !isLoading && !hasError && (
                  <div className="empty-state">
                    <div className="empty-state-icon">🗺</div>
                    <div className="empty-state-title">No Location Selected</div>
                    <div className="empty-state-desc">
                      Click anywhere on the map to view crop suitability analysis for that cell,
                      or select a point in QGIS to synchronize automatically.
                    </div>
                  </div>
                )}

                {summary && (
                  <IntelligencePanel
                    summary={summary}
                    cellId={cellId!}
                    activeTab={activeTab}
                    onTabChange={handleTabChange}
                  />
                )}
              </div>

              <CropBotPanel cellId={cellId} lat={lat} lon={lon} />
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
}
