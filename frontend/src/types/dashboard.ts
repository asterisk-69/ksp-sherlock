export interface DashboardSummaryResponse {
  total_firs: number;
  status_counts: Record<string, number>;
  total_districts: number;
  total_police_stations: number;
  total_officers: number;
  total_suspects: number;
  suspect_status_counts: Record<string, number>;
  total_victims: number;
  total_evidence: number;
}

export interface DashboardTrendItem {
  month: string;
  count: number;
}

export interface DashboardCrimeDistributionItem {
  category: string;
  count: number;
  percentage: number;
}

export interface TopCrimeTypeItem {
  name: string;
  category: string;
  count: number;
}

export interface DashboardCrimeDistribution {
  by_category: DashboardCrimeDistributionItem[];
  top_crime_types: TopCrimeTypeItem[];
}

export interface DashboardRecentFIR {
  id: number;
  fir_number: string;
  title: string;
  incident_date: string;
  status: string;
  district: string;
  station: string;
  crime_type: string;
}

export interface DistrictHeatmapItem {
  district: string;
  crime_count: number;
}

