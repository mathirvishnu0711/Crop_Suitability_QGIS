import type { EnvironmentData } from "../../types/api";

interface Props { data: EnvironmentData; }

export function EnvironmentPanel({ data }: Props) {
  const scoring = [
    { label: "Soil pH", value: data.soil_ph },
    { label: "Rainfall (mm/yr)", value: data.rainfall_annual_mean },
    { label: "Slope (deg)", value: data.slope_mean },
  ];
  const context = [
    { label: "Elevation (m)", value: data.elevation_mean },
    { label: "Sand (%)", value: data.soil_sand },
    { label: "Clay (%)", value: data.soil_clay },
    { label: "Silt (%)", value: data.soil_silt },
    { label: "Nitrogen", value: data.soil_nitrogen },
    { label: "SOC", value: data.soil_soc },
    { label: "CEC", value: data.soil_cec },
    { label: "Bulk Density", value: data.soil_bulk_density },
  ];

  const renderRow = (item: { label: string; value: number | null }) => (
    <div key={item.label} className="flex justify-between text-xs py-0.5">
      <span className="text-slate-500">{item.label}</span>
      <span className="font-medium">{item.value !== null ? (item.value < 9000 ? item.value.toFixed(2) : "N/A") : "N/A"}</span>
    </div>
  );

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4">
      <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">Environment</h3>
      <div className="text-xs font-medium text-slate-600 mb-1">Used in Suitability Score</div>
      <div className="mb-2">{scoring.map(renderRow)}</div>
      <div className="text-xs font-medium text-slate-600 mb-1 border-t border-slate-100 pt-2">Context Information</div>
      <div>{context.map(renderRow)}</div>
    </div>
  );
}
