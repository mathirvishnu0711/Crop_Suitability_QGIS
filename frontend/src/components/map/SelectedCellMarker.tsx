import { Marker, Popup } from "react-leaflet";
import L from "leaflet";

const markerIcon = new L.Icon({
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  iconRetinaUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});

interface Props {
  latitude: number;
  longitude: number;
  cellId: number;
}

export function SelectedCellMarker({ latitude, longitude, cellId }: Props) {
  return (
    <Marker position={[latitude, longitude]} icon={markerIcon}>
      <Popup>
        <div className="text-sm">
          <strong>Cell {cellId}</strong>
          <br />
          {latitude.toFixed(4)}N, {longitude.toFixed(4)}E
        </div>
      </Popup>
    </Marker>
  );
}
