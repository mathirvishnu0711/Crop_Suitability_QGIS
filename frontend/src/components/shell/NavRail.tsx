interface NavRailProps {
  activeSection: string;
  onSectionChange: (section: string) => void;
}

const NAV_ITEMS = [
  { id: "overview",  icon: "⬡",  label: "Overview" },
  { id: "map",       icon: "⊕",  label: "Map" },
  { id: "season",    icon: "☀",  label: "Season" },
  { id: "explain",   icon: "◎",  label: "Explain" },
  { id: "decision",  icon: "⚖",  label: "Decision" },
  { id: "research",  icon: "⚗",  label: "Research" },
];

export function NavRail({ activeSection, onSectionChange }: NavRailProps) {
  return (
    <nav className="nav-rail">
      {NAV_ITEMS.map((item, i) => (
        <div key={item.id}>
          {i === 2 && <div className="nav-divider" />}
          <button
            className={`nav-item${activeSection === item.id ? " active" : ""}`}
            onClick={() => onSectionChange(item.id)}
            title={item.label}
            aria-label={`Navigate to ${item.label}`}
            id={`nav-${item.id}`}
          >
            <span className="nav-item-icon">{item.icon}</span>
            <span className="nav-item-label">{item.label}</span>
          </button>
        </div>
      ))}
    </nav>
  );
}
