import { FIRMinOut } from "./fir";

export interface BriefingRequest {
  options?: Record<string, any>;
}

export interface FIRIdRequest {
  fir_id: number;
}

export interface NLSearchRequest {
  query: string;
}

export interface BriefingResponse {
  success: boolean;
  briefing: string;
}

export interface CaseSummaryResponse {
  success: boolean;
  summary: string;
}

export interface NLSearchResponse {
  success: boolean;
  filters: Record<string, any>;
  results: FIRMinOut[];
}

export interface SimilarCaseDetail {
  fir: FIRMinOut;
  similarity_score: number;
  connection_strength: number;
  shared_attributes: string[];
  reasons: string[];
}

export interface SimilarCasesResponse {
  success: boolean;
  explanation: string;
  cases: SimilarCaseDetail[];
}

export interface InvestigationInsightsResponse {
  success: boolean;
  insights: string;
}

export interface SystemInsightsResponse {
  success: boolean;
  insights: string;
}
