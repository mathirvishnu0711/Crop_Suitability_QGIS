export interface LocationSelection {
  cell_id: number;
  latitude: number;
  longitude: number;
  x_utm: number;
  y_utm: number;
  inside_study_area: boolean;
  valid_environmental_cell: boolean;
  grid_resolution_m: number;
}

export interface EnvironmentData {
  soil_ph: number | null;
  soil_sand: number | null;
  soil_clay: number | null;
  soil_silt: number | null;
  slope_mean: number | null;
  elevation_mean: number | null;
  rainfall_annual_mean: number | null;
  soil_nitrogen: number | null;
  soil_soc: number | null;
  soil_cec: number | null;
  soil_bulk_density: number | null;
}

export interface CropRankingItem {
  crop: string;
  score: number;
}

export interface LongTermRecommendation {
  best_crop: string;
  best_score: number;
  second_crop: string;
  second_score: number;
  third_crop: string;
  third_score: number;
  ranking_margin: number;
  ranking_confidence: string;
  all_scores: Record<string, number>;
}

export interface SeasonalCropInfo {
  seasonal_score: number | null;
  plant_now_eligible: boolean;
  planting_status: string;
  next_window: string;
  next_window_year: number | null;
  next_season: string | null;
}

export interface SeasonalRecommendation {
  best_seasonal_crop: string;
  best_seasonal_score: number | null;
  crops: Record<string, SeasonalCropInfo>;
}

export interface PlantNowRecommendation {
  annual_crop_available_now: string | null;
  perennial_option: string | null;
  recommendation: string;
  next_windows: Record<string, string>;
}

export interface Explanation {
  best_crop: string;
  component_scores: Record<string, number | null>;
  strongest_factors: string[];
  limiting_factors: string[];
}

export interface CellSummary {
  location: {
    cell_id: number;
    latitude: number;
    longitude: number;
    x_utm: number;
    y_utm: number;
    resolution_m: number;
  };
  environment: EnvironmentData;
  long_term: LongTermRecommendation;
  seasonal: SeasonalRecommendation;
  plant_now: PlantNowRecommendation;
  explanation: Explanation;
  maize_ml: {
    available: boolean;
    evidence: number | null;
    model_quality: string;
    warning: string;
  };
  temporal_metadata: {
    reference_year: number;
    reference_month: number;
    rainfall_observed: string;
    temperature_observed: string;
    assessment_basis: string;
    note: string;
  };
  provenance: Record<string, string>;
}

export interface RecommendationResponse {
  cell_id: number;
  long_term_recommendation: {
    best_crop: string;
    score: number;
    alternatives: CropRankingItem[];
    confidence: string;
    margin: number;
  };
  seasonal_recommendation: SeasonalRecommendation | null;
  plant_now_recommendation: PlantNowRecommendation | null;
  explanation: Explanation | null;
  limitations: string;
  provenance: Record<string, string>;
}

export interface ComponentComparison {
  crop_a: number;
  crop_b: number;
}

export interface CropComparisonResponse {
  cell_id: number;
  crop_a: string;
  crop_b: string;
  score_a: number;
  score_b: number;
  difference: number;
  favors: string;
  component_comparison: Record<string, ComponentComparison>;
  factors_favoring_a: string[];
  factors_favoring_b: string[];
  shared_limitations: string[];
}

export interface WhatIfComponentChange {
  original: number;
  scenario: number;
  delta: number;
}

export interface WhatIfResponse {
  cell_id: number;
  crop: string;
  overrides: Record<string, number>;
  original: {
    agronomic_score: number;
    components: Record<string, WhatIfComponentChange>;
  };
  scenario: {
    agronomic_score: number;
  };
  difference: number;
  changed_components: string[];
  unchanged_components: string[];
  interpretation: string;
  warning: string;
}

export interface ImprovementPotential {
  component: string;
  component_key: string;
  current_score: number;
  theoretical_gain: number;
  category: string;
  practical_action: string;
  source: string;
}

export interface ImprovementResponse {
  cell_id: number;
  crop: string;
  current_agro_score: number;
  improvement_potential: ImprovementPotential[];
  total_manageable_gain: number;
  assessment: string;
  warning: string;
}

export interface HealthResponse {
  status: string;
  data_ready: boolean;
  supported_crops: string[];
}

export interface SelectionState {
  session_id: string;
  cell_id: number;
  latitude: number;
  longitude: number;
  selected_at: number;
}

export interface WebSocketEvent {
  event: string;
  session_id: string;
  cell_id: number;
  latitude: number;
  longitude: number;
}

export interface CropBotMessage {
  role: "user" | "assistant";
  content: string;
  cell_id?: number;
  intent?: string;
  facts?: Record<string, unknown>;
  basis?: string[];
  suggested_questions?: string[];
  timestamp: number;
}

export interface CropBotResponse {
  session_id: string;
  cell_id: number | null;
  intent: string;
  answer: string;
  facts: Record<string, unknown>;
  basis: string[];
  suggested_questions: string[];
  context_cell_id: number | null;
}
