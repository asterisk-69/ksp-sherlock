import axios from "axios";
import { 
  DashboardSummaryResponse, 
  DashboardTrendItem, 
  DashboardCrimeDistribution, 
  DashboardRecentFIR,
  DistrictHeatmapItem 
} from "../types/dashboard";
import { FIRListResponse, FIRDetailOut } from "../types/fir";
import { DistrictOut, DistrictStats } from "../types/district";
import { CrimeTypeOut, CrimeTypeStats } from "../types/crimeType";
import { OfficerListResponse, OfficerDetailOut } from "../types/officer";
import { 
  BriefingResponse, 
  CaseSummaryResponse, 
  SimilarCasesResponse, 
  InvestigationInsightsResponse, 
  SystemInsightsResponse,
  NLSearchResponse 
} from "../types/ai";

const API_BASE_URL = (import.meta.env.VITE_API_URL as string) || "http://localhost:8000/api/v1";

const client = axios.create({
  baseURL: API_BASE_URL,
  timeout: 45000, // Extend timeout for LLM operations which might take longer
  headers: {
    "Content-Type": "application/json",
    Accept: "application/json",
  },
});

// Response interceptor to extract data directly and format errors consistently
client.interceptors.response.use(
  (response) => response.data,
  (error) => {
    // Read the structured backend API error if available
    const errorMsg = error.response?.data?.error?.message || error.message || "API Connection Error";
    return Promise.reject(new Error(errorMsg));
  }
);

// 1. Dashboard API requests
export const getDashboardSummary = (): Promise<DashboardSummaryResponse> => {
  return client.get("/dashboard/summary");
};

export const getDashboardTrends = (): Promise<DashboardTrendItem[]> => {
  return client.get("/dashboard/trends");
};

export const getCrimeDistribution = (): Promise<DashboardCrimeDistribution> => {
  return client.get("/dashboard/crime-distribution");
};

export const getRecentFIRs = (): Promise<DashboardRecentFIR[]> => {
  return client.get("/dashboard/recent-firs");
};

export const getDistrictHeatmap = (): Promise<DistrictHeatmapItem[]> => {
  return client.get("/dashboard/district-heatmap");
};

// 2. FIR API requests
export interface FIRListParams {
  page?: number;
  page_size?: number;
  district_id?: number | null;
  station_id?: number | null;
  crime_type_id?: number | null;
  status?: string | null;
  start_date?: string | null;
  end_date?: string | null;
  q?: string | null;
  sort_by?: string;
  sort_order?: string;
}

export const getFIRs = (params: FIRListParams): Promise<FIRListResponse> => {
  const cleanParams: Record<string, any> = {};
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      cleanParams[key] = value;
    }
  });
  return client.get("/firs", { params: cleanParams });
};

export const getFIRDetail = (id: number): Promise<FIRDetailOut> => {
  return client.get(`/firs/${id}`);
};

// 3. District API requests
export const getDistricts = (): Promise<DistrictOut[]> => {
  return client.get("/districts");
};

export const getAllDistrictStats = (): Promise<DistrictStats[]> => {
  return client.get("/districts/statistics");
};

export const getDistrictStats = (id: number): Promise<DistrictStats> => {
  return client.get(`/districts/${id}/statistics`);
};

// 4. Crime Type API requests
export const getCrimeTypes = (): Promise<CrimeTypeOut[]> => {
  return client.get("/crime-types");
};

export const getAllCrimeTypeStats = (): Promise<CrimeTypeStats[]> => {
  return client.get("/crime-types/statistics");
};

export const getCrimeTypeStats = (id: number): Promise<CrimeTypeStats> => {
  return client.get(`/crime-types/${id}/statistics`);
};

// 5. Officer API requests
export interface OfficerListParams {
  page?: number;
  page_size?: number;
  station_id?: number | null;
  district_id?: number | null;
  rank?: string | null;
  q?: string | null;
}

export const getOfficers = (params: OfficerListParams): Promise<OfficerListResponse> => {
  const cleanParams: Record<string, any> = {};
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      cleanParams[key] = value;
    }
  });
  return client.get("/officers", { params: cleanParams });
};

export const getOfficerDetail = (id: number): Promise<OfficerDetailOut> => {
  return client.get(`/officers/${id}`);
};

// 6. AI Copilot API requests (POST endpoints with request bodies)
export const getAIBriefing = (options: Record<string, any> = {}): Promise<BriefingResponse> => {
  return client.post("/ai/executive-briefing", { options });
};

export const getAISummary = (firId: number): Promise<CaseSummaryResponse> => {
  return client.post("/ai/summarize-fir", { fir_id: firId });
};

export const getAISimilarCases = (firId: number): Promise<SimilarCasesResponse> => {
  return client.post("/ai/similar-cases", { fir_id: firId });
};

export const getAICaseInsights = (firId: number): Promise<InvestigationInsightsResponse> => {
  return client.post("/ai/investigation-insights", { fir_id: firId });
};

export const getAISystemInsights = (): Promise<SystemInsightsResponse> => {
  return client.post("/ai/system-insights", {});
};

export const getAINLSearch = (query: string): Promise<NLSearchResponse> => {
  return client.post("/ai/nl-search", { query });
};

// 7. Extended Intelligence API requests
export const getNetworkGraph = (limit: number = 100): Promise<{ nodes: any[]; edges: any[] }> => {
  return client.get("/network/graph", { params: { limit } });
};

export const getTrendAlerts = (): Promise<any[]> => {
  return client.get("/trends/alerts");
};

export const getTimeHeatmap = (params?: { district_id?: number | null; crime_type_id?: number | null; station_id?: number | null }): Promise<any[]> => {
  const cleanParams: Record<string, any> = {};
  if (params) {
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null) {
        cleanParams[key] = value;
      }
    });
  }
  return client.get("/dashboard/time-heatmap", { params: cleanParams });
};

export const getSuspects = (q?: string, limit?: number): Promise<any[]> => {
  const params: Record<string, any> = {};
  if (q) params.q = q;
  if (limit) params.limit = limit;
  return client.get("/suspects", { params });
};

export const getSuspectDetail = (id: number): Promise<any> => {
  return client.get(`/suspects/${id}`);
};

export const getModusOperandi = (firId: number): Promise<{ success: boolean; mo_analysis: any }> => {
  return client.post("/ai/modus-operandi", { fir_id: firId });
};

export const getAllStations = (): Promise<any[]> => {
  return client.get("/districts/all-stations");
};

export const getDistrictStations = (id: number): Promise<any[]> => {
  return client.get(`/districts/${id}/stations`);
};



