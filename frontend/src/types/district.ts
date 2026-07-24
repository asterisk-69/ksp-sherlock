export interface DistrictOut {
  id: number;
  name: string;
}

export interface DistrictStats {
  district_id: number;
  district_name: string;
  total_firs: number;
  solved_firs: number;
  solve_rate: number;
  police_stations_count: number;
  officers_count: number;
  status_counts: Record<string, number>;
  crime_category_counts: Record<string, number>;
}

export type District = DistrictOut;
