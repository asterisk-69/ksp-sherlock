import { PaginationMeta } from "./fir";

export interface OfficerOut {
  id: number;
  badge_number: string;
  full_name: string;
  rank: string;
  station_id: number | null;
  station_name: string | null;
  district_name: string | null;
}

export interface OfficerCaseStats {
  total_cases: number;
  active_cases: number;
  solved_cases: number;
  untraced_cases: number;
}

export interface OfficerRecentFIR {
  id: number;
  fir_number: string;
  title: string;
  status: string;
  incident_date: string;
}

export interface OfficerStationInfo {
  id: number;
  name: string;
  district_name: string;
}

export interface OfficerDetailOut {
  id: number;
  badge_number: string;
  full_name: string;
  rank: string;
  station: OfficerStationInfo | null;
  case_stats: OfficerCaseStats;
  recent_firs: OfficerRecentFIR[];
}

export interface OfficerListResponse {
  items: OfficerOut[];
  meta: PaginationMeta;
}

export type Officer = OfficerOut;
