interface TopBarProps {
  backendOk: boolean | null;
  wsConnected: boolean;
  presentationMode?: boolean;
  onTogglePresentation?: () => void;
  onReturnToIntro?: () => void;
}

export function TopBar({ backendOk, wsConnected, presentationMode, onTogglePresentation, onReturnToIntro }: TopBarProps) {
  return (
    <header className="topbar">
      <div className="topbar-brand">
        <div className="topbar-logo">AG</div>
      </div>

      <div className="topbar-title" style={{ paddingLeft: 12 }}>
        <h1>Coimbatore Crop Suitability · Command Center</h1>
        <p>Precision Agriculture Decision Support &middot; ML-Based Spatial System &middot; 6 Crops &middot; 250m Grid</p>
      </div>

      <div className="topbar-status">
        <div className="status-indicator">
          <div
            className={`status-dot${
              backendOk === true
                ? " ok"
                : backendOk === false
                ? " fail"
                : " idle"
            }`}
          />
          {backendOk === true
            ? "Backend Connected"
            : backendOk === false
            ? "Backend Offline"
            : "Connecting…"}
        </div>

        <div className="status-indicator">
          <div className={`status-dot${wsConnected ? " ok" : " pulse"}`} />
          QGIS Sync {wsConnected ? "Live" : "Reconnecting"}
        </div>

        {/* Presentation mode toggle */}
        <button
          id="topbar-presentation-btn"
          onClick={onTogglePresentation}
          className={`topbar-presentation-btn${presentationMode ? " active" : ""}`}
          title={presentationMode ? "Exit presentation mode" : "Enter presentation mode"}
          aria-pressed={presentationMode}
        >
          {presentationMode ? "✕ Exit Demo" : "▶ Demo"}
        </button>

        {/* Return to intro */}
        <button
          id="topbar-home-btn"
          onClick={onReturnToIntro}
          className="topbar-home-btn"
          title="Return to intro"
          aria-label="Return to intro"
        >
          ⌂
        </button>
      </div>
    </header>
  );
}
