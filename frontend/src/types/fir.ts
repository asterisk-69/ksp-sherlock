import { DistrictOut } from "./district";
import { CrimeTypeOut } from "./crimeType";

export interface PaginationMeta {
  page: number;
  page_size: number;
  total_items: number;
  total_pages: number;
}

export interface FIRMinOut {
  id: number;
  fir_number: string;
  title: string;
  incident_date: string;
  incident_time: string;
  status: string;
  district_name: string;
  station_name: string;
  crime_type_name: string;
  officer_name: string | null;
}

export interface FIRListResponse {
  items: FIRMinOut[];
  meta: PaginationMeta;
}

export interface VictimOut {
  id: number;
  name: string;
  gender: string;
  age: number | null;
}

export interface SuspectOut {
  id: number;
  name: string;
  gender: string;
  age: number | null;
  status: string;
}

export interface EvidenceOut {
  id: number;
  type: string;
  description: string;
  collected_at: string;
}

export interface FIRStationInfo {
  id: number;
  name: string;
  latitude: number;
  longitude: number;
}

export interface FIROfficerInfo {
  id: number;
  full_name: string;
  badge_number: string;
  rank: string;
}

export interface FIRDetailOut {
  id: number;
  fir_number: string;
  title: string;
  description: string;
  incident_date: string;
  incident_time: string;
  latitude: number;
  longitude: number;
  status: string;
  created_at: string;
  district: DistrictOut;
  station: FIRStationInfo;
  crime_type: CrimeTypeOut;
  officer: FIROfficerInfo | null;
  victims: VictimOut[];
  suspects: SuspectOut[];
  evidences: EvidenceOut[];
}
export type FIR = FIRDetailOut;
