export interface CrimeStatistics {
  totalFIRs: number;
  activeInvestigations: number;
  closedCases: number;
  crimeTypeDistribution: Record<string, number>;
  monthlyTrends: Array<{
    month: string;
    registered: number;
    resolved: number;
  }>;
  policeStationStats: Array<{
    policeStationId: string;
    policeStationName: string;
    totalCases: number;
    resolvedCases: number;
  }>;
}
