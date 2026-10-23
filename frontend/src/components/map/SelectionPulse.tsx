import { useEffect, useRef } from "react";
import { useMap } from "react-leaflet";
import L from "leaflet";

interface Props {
  latitude: number;
  longitude: number;
  /** Re-triggers the pulse animation whenever this key changes */
  pulseKey: number;
}

/**
 * Renders a CSS-animated expanding ring at the selected cell centre.
 * Uses a plain DOM div overlaid via a Leaflet DivOverlay so it follows
 * the map's coordinate system, avoiding any direct Leaflet mutation.
 * The ring expands and fades out 3 times then stops — no infinite loop.
 */
export function SelectionPulse({ latitude, longitude, pulseKey }: Props) {
  const map = useMap();
  const containerRef = useRef<L.Marker | null>(null);

  useEffect(() => {
    // Create a transparent marker to anchor the HTML overlay to the lat/lon
    const icon = L.divIcon({
      className: "",
      iconSize: [0, 0],
      iconAnchor: [0, 0],
      html: `
        <div class="selection-pulse-root" key="${pulseKey}" aria-hidden="true">
          <div class="pulse-ring r1"></div>
          <div class="pulse-ring r2"></div>
          <div class="pulse-crosshair"></div>
        </div>
      `,
    });

    const marker = L.marker([latitude, longitude], {
      icon,
      interactive: false,
      keyboard: false,
      zIndexOffset: -10,
    });

    marker.addTo(map);
    containerRef.current = marker;

    return () => {
      marker.remove();
    };
    // We want to re-create this marker when pulseKey changes (new selection)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [latitude, longitude, pulseKey, map]);

  return null;
}
