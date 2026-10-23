import { MapContainer, TileLayer, useMap, useMapEvents } from "react-leaflet";
import { SelectedCellMarker } from "./SelectedCellMarker";
import { SelectionPulse } from "./SelectionPulse";
import { MapLegend } from "./MapLegend";
import { AgricultureHUD } from "./AgricultureHUD";
import { useEffect, useRef, useState } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";

const COIMBATORE_CENTER: [number, number] = [10.95, 76.96];
const DISTRICT_BOUNDS: L.LatLngBoundsExpression = [
  [10.35, 76.65],
  [11.35, 77.25],
];

// Basemap configurations — only publicly documented, attribution-compliant sources
const BASEMAPS = {
  street: {
    label: "Street",
    url: "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
  },
  satellite: {
    label: "Satellite",
    url: "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
    attribution: "Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community",
  },
} as const;

type BasemapKey = keyof typeof BASEMAPS;

function RecenterMap({ lat, lon }: { lat: number; lon: number }) {
  const map = useMap();
  useEffect(() => {
    // Phase 13D: Restrained pan. Do not force setView zoom on every click.
    // If the point is already visible, we don't necessarily need to snap it to dead center,
    // but if we do pan, use smooth panTo.
    map.panTo([lat, lon], { animate: true, duration: 0.6, easeLinearity: 0.25 });
  }, [lat, lon, map]);
  return null;
}

function ClickHandler({ onClick }: { onClick: (lat: number, lon: number) => void }) {
  useMapEvents({ click(e) { onClick(e.latlng.lat, e.latlng.lng); } });
  return null;
}

interface Props {
  selectedLat: number | null;
  selectedLon: number | null;
  selectedCellId: number | null;
  onMapClick: (lat: number, lon: number) => void;
  /** HUD data — from existing backend recommendation, do not compute here */
  bestCrop?: string | null;
  bestScore?: number | null;
  resolution?: number | null;
}

export function CropMap({ selectedLat, selectedLon, selectedCellId, onMapClick, bestCrop, bestScore, resolution }: Props) {
  const pulseKey = useRef(0);
  const prevCellId = useRef<number | null>(null);
  const [basemap, setBasemap] = useState<BasemapKey>("street");

  if (selectedCellId !== prevCellId.current) {
    pulseKey.current += 1;
    prevCellId.current = selectedCellId;
  }

  const hasSelection = selectedLat !== null && selectedLon !== null && selectedCellId !== null;
  const currentBasemap = BASEMAPS[basemap];

  return (
    <div style={{ position: "relative", width: "100%", height: "100%" }}>
      <MapContainer
        center={COIMBATORE_CENTER}
        zoom={9}
        style={{ width: "100%", height: "100%" }}
        zoomControl={true}
        maxBounds={DISTRICT_BOUNDS}
        maxBoundsViscosity={0.8}
      >
        <TileLayer
          key={basemap}
          attribution={currentBasemap.attribution}
          url={currentBasemap.url}
          maxZoom={19}
        />
        <ClickHandler onClick={onMapClick} />

        {hasSelection && (
          <>
            <RecenterMap lat={selectedLat!} lon={selectedLon!} />
            <SelectedCellMarker
              latitude={selectedLat!}
              longitude={selectedLon!}
              cellId={selectedCellId!}
            />
            <SelectionPulse
              latitude={selectedLat!}
              longitude={selectedLon!}
              pulseKey={pulseKey.current}
            />
          </>
        )}
      </MapContainer>

      {/* Agriculture HUD overlay — pointer-events:none, safe over Leaflet */}
      <AgricultureHUD
        cellId={selectedCellId}
        lat={selectedLat}
        lon={selectedLon}
        bestCrop={bestCrop ?? null}
        bestScore={bestScore ?? null}
        resolution={resolution ?? null}
      />

      {/* Basemap selector */}
      <div className="basemap-selector" aria-label="Basemap selector">
        {(Object.keys(BASEMAPS) as BasemapKey[]).map((key) => (
          <button
            key={key}
            className={`basemap-btn${basemap === key ? " active" : ""}`}
            onClick={() => setBasemap(key)}
            aria-pressed={basemap === key}
            title={`Switch to ${BASEMAPS[key].label} basemap`}
          >
            {key === "street" ? "🗺" : "🛰"} {BASEMAPS[key].label}
          </button>
        ))}
      </div>

      <MapLegend />
    </div>
  );
}
