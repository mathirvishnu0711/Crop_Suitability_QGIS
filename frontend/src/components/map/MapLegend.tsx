export function MapLegend() {
  return (
    <div className="absolute bottom-2 left-2 bg-white/90 backdrop-blur-sm rounded-lg shadow-md px-3 py-2 text-xs z-[1000]">
      <div className="font-medium text-slate-700 mb-1">Legend</div>
      <div className="flex items-center gap-1.5 mb-0.5">
        <div className="w-3 h-3 rounded-full bg-emerald-500" />
        <span>Coimbatore District</span>
      </div>
      <div className="flex items-center gap-1.5">
        <div className="w-3 h-3 rounded-full bg-blue-600" />
        <span>Selected Cell</span>
      </div>
    </div>
  );
}
