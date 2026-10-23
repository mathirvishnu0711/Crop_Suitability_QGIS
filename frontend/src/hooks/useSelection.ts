import { useState, useCallback } from "react";
import { api } from "../api/client";

export function useSelection() {
  const [cellId, setCellId] = useState<number | null>(null);
  const [lat, setLat] = useState<number | null>(null);
  const [lon, setLon] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const select = useCallback(async (latitude: number, longitude: number) => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.setSelection("demo", latitude, longitude);
      setCellId(res.cell_id);
      setLat(res.latitude);
      setLon(res.longitude);
      return res.cell_id;
    } catch (e) {
      const msg = e instanceof Error ? e.message : "Selection failed";
      if (msg.includes("outside")) {
        setError("Selected point is outside the Coimbatore study area.");
      } else {
        setError(msg);
      }
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const restore = useCallback(async () => {
    try {
      const res = await api.getSelection("demo");
      setCellId(res.cell_id);
      setLat(res.latitude);
      setLon(res.longitude);
      return res.cell_id;
    } catch {
      return null;
    }
  }, []);

  const setFromEvent = useCallback((event: { cell_id: number; latitude: number; longitude: number }) => {
    setCellId(event.cell_id);
    setLat(event.latitude);
    setLon(event.longitude);
    setError(null);
    return event.cell_id;
  }, []);

  const clear = useCallback(() => { setCellId(null); setLat(null); setLon(null); setError(null); }, []);
  return { cellId, lat, lon, loading, error, select, restore, setFromEvent, clear };
}
