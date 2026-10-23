const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(body.detail || `HTTP ${res.status}`);
  }
  return res.json();
}

export const api = {
  health: () => apiFetch<{ status: string; data_ready: boolean; supported_crops: string[] }>("/api/v1/health"),

  getSelection: (sessionId: string) =>
    apiFetch<{ session_id: string; cell_id: number; latitude: number; longitude: number; selected_at: number }>(
      `/api/v1/selection/${sessionId}`
    ),

  setSelection: (sessionId: string, latitude: number, longitude: number) =>
    apiFetch<{ session_id: string; cell_id: number; latitude: number; longitude: number; selected_at: number }>(
      "/api/v1/selection",
      { method: "POST", body: JSON.stringify({ session_id: sessionId, latitude, longitude }) }
    ),

  resolveLocation: (latitude: number, longitude: number) =>
    apiFetch<{ cell_id: number; latitude: number; longitude: number; inside_study_area: boolean; x_utm: number; y_utm: number }>(
      "/api/v1/location/resolve",
      { method: "POST", body: JSON.stringify({ latitude, longitude }) }
    ),

  getCellSummary: (cellId: number) =>
    apiFetch<import("../types/api").CellSummary>(`/api/v1/cells/${cellId}`),

  recommend: (cellId: number) =>
    apiFetch<import("../types/api").RecommendationResponse>(
      "/api/v1/recommend",
      { method: "POST", body: JSON.stringify({ cell_id: cellId }) }
    ),

  explain: (cellId: number, mode: string = "why_best_crop") =>
    apiFetch<{ explanation: import("../types/api").Explanation; maize_ml?: unknown }>(
      "/api/v1/explain",
      { method: "POST", body: JSON.stringify({ cell_id: cellId, mode }) }
    ),

  compareCrops: (cellId: number, cropA: string, cropB: string) =>
    apiFetch<import("../types/api").CropComparisonResponse>(
      "/api/v1/compare-crops",
      { method: "POST", body: JSON.stringify({ cell_id: cellId, crop_a: cropA, crop_b: cropB }) }
    ),

  whatIf: (cellId: number, crop: string, overrides: Record<string, number>) =>
    apiFetch<import("../types/api").WhatIfResponse>(
      "/api/v1/what-if",
      { method: "POST", body: JSON.stringify({ cell_id: cellId, crop, overrides }) }
    ),

  improvements: (cellId: number, crop: string) =>
    apiFetch<import("../types/api").ImprovementResponse>(
      "/api/v1/improvements",
      { method: "POST", body: JSON.stringify({ cell_id: cellId, crop }) }
    ),

  cropbotChat: (sessionId: string, message: string) =>
    apiFetch<import("../types/api").CropBotResponse>(
      "/api/v1/cropbot/chat",
      { method: "POST", body: JSON.stringify({ session_id: sessionId, message }) }
    ),

  cropbotClear: (sessionId: string) =>
    apiFetch<{ session_id: string; status: string }>(
      "/api/v1/cropbot/clear",
      { method: "POST", body: JSON.stringify({ session_id: sessionId }) }
    ),
};

export const WS_BASE_URL = BASE_URL.replace("http", "ws");
