export interface CrimeTypeOut {
  id: number;
  name: string;
  category: string;
}

export interface CrimeTypeStats {
  crime_type_id: number;
  crime_type_name: string;
  category: string;
  total_firs: number;
  status_counts: Record<string, number>;
  district_distribution: Record<string, number>;
}

export type CrimeType = CrimeTypeOut;
