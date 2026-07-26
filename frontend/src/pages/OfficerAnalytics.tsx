import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { getOfficers, getOfficerDetail, getDistricts } from "../api";
import { useDebounce } from "../hooks/useDebounce";
import { TableSkeleton } from "../components/common/LoadingSkeleton";
import ErrorState from "../components/common/ErrorState";
import EmptyState from "../components/common/EmptyState";
import { 
  Users, UserCheck, Award, FileText, CheckCircle2, 
  MapPin, ChevronLeft, ChevronRight, Search 
} from "lucide-react";

export const OfficerAnalytics: React.FC = () => {
  const [search, setSearch] = useState("");
  const debouncedSearch = useDebounce(search, 500);
  const [selectedDistrict, setSelectedDistrict] = useState<number | null>(null);
  const [selectedRank, setSelectedRank] = useState<string | null>(null);

  const [page, setPage] = useState(1);
  const pageSize = 12;

  const [selectedOfficerId, setSelectedOfficerId] = useState<number | null>(null);

  // Ranks listing for filter dropdown
  const ranks = [
    "Police Constable", 
    "Head Constable", 
    "Assistant Sub-Inspector", 
    "Police Sub-Inspector", 
    "Police Inspector"
  ];

  // Fetch districts list for filters
  const { data: districts = [] } = useQuery({
    queryKey: ["districtsList"],
    queryFn: getDistricts,
  });

  // Fetch officers paginated list
  const { 
    data: officerResponse, 
    isLoading: isListLoading, 
    error: listError, 
    refetch: refetchList 
  } = useQuery({
    queryKey: ["officersList", page, pageSize, selectedDistrict, selectedRank, debouncedSearch],
    queryFn: () => getOfficers({
      page,
      page_size: pageSize,
      district_id: selectedDistrict,
      rank: selectedRank,
      q: debouncedSearch || null
    }),
  });

  // Fetch single officer details
  const { 
    data: officerDetail, 
    isLoading: isDetailLoading, 
    error: detailError, 
    refetch: refetchDetail 
  } = useQuery({
    queryKey: ["officerDetail", selectedOfficerId],
    queryFn: () => getOfficerDetail(selectedOfficerId!),
    enabled: selectedOfficerId !== null,
  });

  const handleClearFilters = () => {
    setSearch("");
    setSelectedDistrict(null);
    setSelectedRank(null);
    setPage(1);
  };

  const handleSelectOfficer = (id: number) => {
    setSelectedOfficerId(id);
  };

  return (
    <div className="space-y-6 animate-in fade-in-50 duration-500">
      {/* Title */}
      <div className="space-y-1">
        <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-foreground to-muted-foreground bg-clip-text text-transparent">
          OFFICER DIRECTORY & CASES
        </h1>
        <p className="text-sm text-muted-foreground">
          Track individual investigator workloads, active caseload balances, solved ratios, and case logs.
        </p>
      </div>

      {/* Filters bar */}
      <div className="rounded-xl border border-border bg-card p-4 shadow-sm grid gap-4 md:grid-cols-4 items-center">
        {/* Search */}
        <div className="relative">
          <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
          <input
            type="text"
            placeholder="Search name or badge..."
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setPage(1);
            }}
            className="w-full pl-8 pr-4 py-2 text-xs bg-muted/40 border border-border rounded-lg focus:outline-none focus:ring-1 focus:ring-primary text-foreground"
          />
        </div>

        {/* District Filter */}
        <select
          value={selectedDistrict || ""}
          onChange={(e) => {
            setSelectedDistrict(e.target.value ? Number(e.target.value) : null);
            setPage(1);
          }}
          className="w-full px-3 py-2 text-xs bg-muted/40 border border-border rounded-lg focus:outline-none focus:ring-1 focus:ring-primary text-foreground"
        >
          <option value="">All Districts</option>
          {districts.map((d) => (
            <option key={d.id} value={d.id}>
              {d.name}
            </option>
          ))}
        </select>

        {/* Rank Filter */}
        <select
          value={selectedRank || ""}
          onChange={(e) => {
            setSelectedRank(e.target.value || null);
            setPage(1);
          }}
          className="w-full px-3 py-2 text-xs bg-muted/40 border border-border rounded-lg focus:outline-none focus:ring-1 focus:ring-primary text-foreground"
        >
          <option value="">All Ranks</option>
          {ranks.map((r) => (
            <option key={r} value={r}>
              {r}
            </option>
          ))}
        </select>

        {/* Clear Button */}
        <button
          onClick={handleClearFilters}
          className="w-full py-2 px-4 rounded-lg text-xs font-semibold border border-border hover:bg-muted text-muted-foreground hover:text-foreground transition-colors"
        >
          Clear Filters
        </button>
      </div>

      {/* Main Split Layout */}
      <div className="grid gap-6 lg:grid-cols-3">
        {/* Left Side: Officers List */}
        <div className="lg:col-span-2 space-y-4">
          {isListLoading ? (
            <TableSkeleton rows={6} />
          ) : listError ? (
            <ErrorState 
              title="Failed to load officers" 
              message={listError.message} 
              onRetry={refetchList} 
            />
          ) : officerResponse && officerResponse.items.length === 0 ? (
            <EmptyState />
          ) : (
            <div className="space-y-4">
              <div className="grid gap-4 sm:grid-cols-2">
                {officerResponse?.items.map((officer) => (
                  <div
                    key={officer.id}
                    onClick={() => handleSelectOfficer(officer.id)}
                    className={`rounded-xl border p-4 bg-card cursor-pointer shadow-sm hover:border-primary/50 transition-all ${
                      selectedOfficerId === officer.id 
                        ? "border-primary ring-1 ring-primary/20 bg-primary/5" 
                        : "border-border hover:bg-muted/10"
                    }`}
                  >
                    <div className="flex justify-between items-start">
                      <div className="space-y-1">
                        <h4 className="font-bold text-sm text-foreground">{officer.full_name}</h4>
                        <p className="text-xs text-muted-foreground flex items-center">
                          <Award size={12} className="mr-1 text-primary/75" />
                          {officer.rank}
                        </p>
                      </div>
                      <span className="font-mono text-[9px] font-bold px-2 py-0.5 rounded bg-muted border border-border text-muted-foreground">
                        {officer.badge_number}
                      </span>
                    </div>

                    <div className="mt-4 pt-3 border-t border-border/40 text-[11px] text-muted-foreground flex items-center space-x-1">
                      <MapPin size={11} className="text-muted-foreground/75" />
                      <span>{officer.station_name || "Unassigned"}, {officer.district_name || "Unassigned"}</span>
                    </div>
                  </div>
                ))}
              </div>

              {/* Pagination */}
              {officerResponse && officerResponse.meta.total_pages > 1 && (
                <div className="flex items-center justify-between px-2 py-2">
                  <span className="text-[11px] text-muted-foreground">
                    Page <span className="font-bold text-foreground">{page}</span> of{" "}
                    <span className="font-bold text-foreground">{officerResponse.meta.total_pages}</span>
                  </span>
                  <div className="flex space-x-2">
                    <button
                      onClick={() => setPage((p) => Math.max(p - 1, 1))}
                      disabled={page === 1}
                      className="px-2.5 py-1 rounded text-xs border border-border bg-card hover:bg-muted text-foreground disabled:opacity-50 transition-colors flex items-center space-x-1"
                    >
                      <ChevronLeft size={12} />
                      <span>Prev</span>
                    </button>
                    <button
                      onClick={() => setPage((p) => Math.min(p + 1, officerResponse.meta.total_pages))}
                      disabled={page === officerResponse.meta.total_pages}
                      className="px-2.5 py-1 rounded text-xs border border-border bg-card hover:bg-muted text-foreground disabled:opacity-50 transition-colors flex items-center space-x-1"
                    >
                      <span>Next</span>
                      <ChevronRight size={12} />
                    </button>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Right Side: Selected Officer Details */}
        <div className="lg:col-span-1">
          {selectedOfficerId === null ? (
            <div className="rounded-xl border border-dashed border-border p-8 bg-card/10 text-center text-sm text-muted-foreground h-[400px] flex flex-col items-center justify-center space-y-3">
              <Users size={32} className="text-muted-foreground/60 animate-pulse" />
              <div className="space-y-1">
                <p className="font-semibold text-foreground">Select an Officer</p>
                <p className="text-xs max-w-[200px]">Click any investigator profile card to view detailed workload dossiers.</p>
              </div>
            </div>
          ) : isDetailLoading ? (
            <div className="rounded-xl border border-border p-6 bg-card space-y-4">
              <div className="h-6 bg-muted rounded w-1/3 animate-pulse"></div>
              <div className="h-24 bg-muted rounded animate-pulse"></div>
              <div className="h-32 bg-muted rounded animate-pulse"></div>
            </div>
          ) : detailError ? (
            <ErrorState 
              title="Failed to load dossier" 
              message={detailError.message} 
              onRetry={refetchDetail} 
            />
          ) : (
            officerDetail && (
              <div className="rounded-xl border border-border bg-card p-6 shadow-md space-y-6 animate-in fade-in-30 duration-300">
                {/* Header Profile */}
                <div className="space-y-2 border-b border-border pb-4">
                  <span className="font-mono text-[9px] font-bold tracking-widest text-primary px-2 py-0.5 rounded bg-primary/10 border border-primary/20 uppercase">
                    OFFICER DOSSIER FILE
                  </span>
                  <div>
                    <h3 className="text-lg font-black text-foreground">{officerDetail.full_name}</h3>
                    <p className="text-xs text-muted-foreground">{officerDetail.rank}</p>
                    <p className="text-[10px] text-muted-foreground font-mono mt-1">Badge: {officerDetail.badge_number}</p>
                  </div>
                  {officerDetail.station && (
                    <div className="text-xs text-muted-foreground flex items-center space-x-1 pt-1">
                      <MapPin size={12} className="text-muted-foreground/75" />
                      <span>{officerDetail.station.name}, {officerDetail.station.district_name}</span>
                    </div>
                  )}
                </div>

                {/* Caseload stats grid */}
                <div className="space-y-3">
                  <h4 className="text-[10px] font-bold tracking-widest text-muted-foreground uppercase flex items-center space-x-1">
                    <UserCheck size={12} className="text-primary" />
                    <span>CASELOAD METRICS</span>
                  </h4>
                  <div className="grid grid-cols-2 gap-4 text-center">
                    <div className="rounded-lg border border-border bg-muted/10 p-3 space-y-1">
                      <p className="text-xs text-muted-foreground">Total Cases</p>
                      <p className="text-xl font-bold">{officerDetail.case_stats.total_cases}</p>
                    </div>
                    <div className="rounded-lg border border-border bg-muted/10 p-3 space-y-1">
                      <p className="text-xs text-amber-400">Active Cases</p>
                      <p className="text-xl font-bold text-amber-400">{officerDetail.case_stats.active_cases}</p>
                    </div>
                    <div className="rounded-lg border border-border bg-muted/10 p-3 space-y-1">
                      <p className="text-xs text-green-400">Solved Cases</p>
                      <p className="text-xl font-bold text-green-400">{officerDetail.case_stats.solved_cases}</p>
                    </div>
                    <div className="rounded-lg border border-border bg-muted/10 p-3 space-y-1">
                      <p className="text-xs text-red-400">Untraced Cases</p>
                      <p className="text-xl font-bold text-red-400">{officerDetail.case_stats.untraced_cases}</p>
                    </div>
                  </div>
                </div>

                {/* Case Assignments List */}
                <div className="space-y-3">
                  <h4 className="text-[10px] font-bold tracking-widest text-muted-foreground uppercase flex items-center space-x-1">
                    <FileText size={12} className="text-primary" />
                    <span>RECENT ASSIGNED CASES</span>
                  </h4>
                  {(officerDetail.recent_firs || []).length > 0 ? (
                    <div className="space-y-2 max-h-[220px] overflow-y-auto pr-1">
                      {(officerDetail.recent_firs || []).map((f) => (
                        <div key={f.id} className="rounded border border-border p-3 text-xs bg-muted/5 space-y-1 hover:border-primary/30 transition-colors">
                          <div className="flex items-center justify-between">
                            <span className="font-mono font-bold text-[10px] text-primary">{f.fir_number}</span>
                            <span className={`text-[9px] font-bold px-1.5 rounded ${
                              f.status === "Chargesheeted" ? "text-green-400" :
                              f.status === "Closed" ? "text-slate-400" :
                              f.status === "Untraced" ? "text-red-400" :
                              "text-amber-400"
                            }`}>
                              {f.status}
                            </span>
                          </div>
                          <p className="font-medium text-foreground truncate">{f.title}</p>
                          <p className="text-[9px] text-muted-foreground">{f.incident_date}</p>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="text-center py-6 text-xs text-muted-foreground italic flex items-center justify-center space-x-2">
                      <CheckCircle2 size={14} />
                      <span>No assigned cases. Case load cleared.</span>
                    </div>
                  )}
                </div>
              </div>
            )
          )}
        </div>
      </div>
    </div>
  );
};

export default OfficerAnalytics;
