import type { CellSummary } from "../../types/api";

interface Props { data: CellSummary; }

export function LocationSummary({ data }: Props) {
  const { location } = data;
  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4">
      <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">Location</h3>
      <div className="space-y-1 text-sm">
        <div className="flex justify-between"><span className="text-slate-500">Cell ID</span><span className="font-medium">{location.cell_id}</span></div>
        <div className="flex justify-between"><span className="text-slate-500">Latitude</span><span className="font-medium">{location.latitude.toFixed(4)}N</span></div>
        <div className="flex justify-between"><span className="text-slate-500">Longitude</span><span className="font-medium">{location.longitude.toFixed(4)}E</span></div>
        <div className="flex justify-between"><span className="text-slate-500">Resolution</span><span className="font-medium">{location.resolution_m}m</span></div>
      </div>
      <div className="mt-2 flex items-center gap-1.5 text-xs text-emerald-600">
        <div className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
        Inside Coimbatore District
      </div>
    </div>
  );
}
