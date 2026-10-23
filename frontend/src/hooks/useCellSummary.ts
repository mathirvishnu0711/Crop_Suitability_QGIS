import { useState, useCallback, useRef } from "react";
import { api } from "../api/client";
import type { CellSummary } from "../types/api";

export function useCellSummary() {
  const [summary, setSummary] = useState<CellSummary | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const requestId = useRef(0);

  const fetchSummary = useCallback(async (cellId: number) => {
    const reqId = ++requestId.current;
    setLoading(true);
    setError(null);
    try {
      const data = await api.getCellSummary(cellId);
      if (reqId === requestId.current) {
        setSummary(data);
      }
    } catch (e) {
      if (reqId === requestId.current) {
        setError(e instanceof Error ? e.message : "Failed to load cell data");
        setSummary(null);
      }
    } finally {
      if (reqId === requestId.current) {
        setLoading(false);
      }
    }
  }, []);

  const clear = useCallback(() => { setSummary(null); setError(null); }, []);
  return { summary, loading, error, fetchSummary, clear };
}
