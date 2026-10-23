import { useEffect, useRef, useState, useCallback } from "react";
import { WS_BASE_URL } from "../api/client";
import type { WebSocketEvent } from "../types/api";

export function useSelectionWebSocket(
  sessionId: string,
  onEvent: (event: WebSocketEvent) => void,
  onReconnect?: () => void
) {
  const [connected, setConnected] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeout = useRef<number | null>(null);
  const retryCount = useRef(0);
  const onEventRef = useRef(onEvent);
  const onReconnectRef = useRef(onReconnect);
  onEventRef.current = onEvent;
  onReconnectRef.current = onReconnect;

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;
    const ws = new WebSocket(`${WS_BASE_URL}/ws/selection/${sessionId}`);
    wsRef.current = ws;

    ws.onopen = () => {
      setConnected(true);
      retryCount.current = 0;
      if (onReconnectRef.current) {
        onReconnectRef.current();
      }
    };

    ws.onmessage = (e) => {
      try {
        const data: WebSocketEvent = JSON.parse(e.data);
        if (data.event === "location_selected") {
          onEventRef.current(data);
        }
      } catch { /* ignore parse errors */ }
    };

    ws.onclose = () => {
      setConnected(false);
      wsRef.current = null;
      const delay = Math.min(1000 * 2 ** retryCount.current, 10000);
      retryCount.current++;
      reconnectTimeout.current = window.setTimeout(connect, delay);
    };

    ws.onerror = () => ws.close();
  }, [sessionId]);

  useEffect(() => {
    connect();
    return () => {
      if (reconnectTimeout.current) clearTimeout(reconnectTimeout.current);
      wsRef.current?.close();
    };
  }, [connect]);

  return { connected };
}
