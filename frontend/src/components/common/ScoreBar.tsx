export function ScoreBar({ score, label, color = "emerald" }: { score: number; label?: string; color?: string }) {
  const pct = Math.round(score * 100);
  const colorMap: Record<string, string> = {
    emerald: "bg-emerald-500",
    blue: "bg-blue-500",
    amber: "bg-amber-500",
    red: "bg-red-400",
    purple: "bg-purple-500",
  };
  const barColor = colorMap[color] || colorMap.emerald;
  return (
    <div className="w-full">
      {label && <div className="text-xs text-slate-500 mb-0.5">{label}</div>}
      <div className="flex items-center gap-2">
        <div className="flex-1 h-2 bg-slate-100 rounded-full overflow-hidden">
          <div className={`h-full ${barColor} rounded-full transition-all duration-300`} style={{ width: `${pct}%` }} />
        </div>
        <span className="text-xs font-medium text-slate-700 w-9 text-right">{pct}</span>
      </div>
    </div>
  );
}
