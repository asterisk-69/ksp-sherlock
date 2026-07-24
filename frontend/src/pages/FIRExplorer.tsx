import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { getFIRs, getDistricts, getCrimeTypes } from "../api";
import { useDebounce } from "../hooks/useDebounce";
import FilterPanel from "../components/fir/FilterPanel";
import FIRDrawer from "../components/fir/FIRDrawer";
import FIRSkeleton from "../components/fir/FIRSkeleton";
import ErrorState from "../components/common/ErrorState";
import EmptyState from "../components/common/EmptyState";
import { Calendar, MapPin, Eye, ArrowUpDown, ChevronLeft, ChevronRight } from "lucide-react";

export const FIRExplorer: React.FC = () => {
  // Query Filters State
  const [search, setSearch] = useState("");
  const debouncedSearch = useDebounce(search, 500);

  const [selectedDistrict, setSelectedDistrict] = useState<number | null>(null);
  const [selectedCrimeType, setSelectedCrimeType] = useState<number | null>(null);
  const [selectedStatus, setSelectedStatus] = useState<string | null>(null);
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");

  const [page, setPage] = useState(1);
  const pageSize = 15;

  const [sortBy, setSortBy] = useState("incident_date");
  const [sortOrder, setSortOrder] = useState<"asc" | "desc">("desc");

  const [selectedFIRId, setSelectedFIRId] = useState<number | null>(null);

  // Fetch filter selections data
  const { data: districts = [] } = useQuery({
    queryKey: ["districtsList"],
    queryFn: getDistricts,
  });

  const { data: crimeTypes = [] } = useQuery({
    queryKey: ["crimeTypesList"],
    queryFn: getCrimeTypes,
  });

  // Fetch FIRs paginated list
  const { 
    data: firResponse, 
    isLoading, 
    error, 
    refetch 
  } = useQuery({
    queryKey: [
      "firsList", 
      page, 
      pageSize, 
      selectedDistrict, 
      selectedCrimeType, 
      selectedStatus, 
      startDate, 
      endDate, 
      debouncedSearch, 
      sortBy, 
      sortOrder
    ],
    queryFn: () => getFIRs({
      page,
      page_size: pageSize,
      district_id: selectedDistrict,
      crime_type_id: selectedCrimeType,
      status: selectedStatus,
      start_date: startDate || null,
      end_date: endDate || null,
      q: debouncedSearch || null,
      sort_by: sortBy,
      sort_order: sortOrder
    }),
  });

  const handleClearFilters = () => {
    setSearch("");
    setSelectedDistrict(null);
    setSelectedCrimeType(null);
    setSelectedStatus(null);
    setStartDate("");
    setEndDate("");
    setPage(1);
  };

  const toggleSort = (field: string) => {
    if (sortBy === field) {
      setSortOrder(sortOrder === "asc" ? "desc" : "asc");
    } else {
      setSortBy(field);
      setSortOrder("desc");
    }
    setPage(1);
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "Chargesheeted":
        return "bg-green-500/10 text-green-400 border-green-500/20";
      case "Closed":
        return "bg-slate-500/10 text-slate-400 border-slate-500/20";
      case "Under Investigation":
        return "bg-amber-500/10 text-amber-400 border-amber-500/20";
      case "Untraced":
        return "bg-red-500/10 text-red-400 border-red-500/20";
      default:
        return "bg-blue-500/10 text-blue-400 border-blue-500/20";
    }
  };

  return (
    <div className="space-y-6 animate-in fade-in-50 duration-500">
      {/* Title */}
      <div className="space-y-1">
        <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-foreground to-muted-foreground bg-clip-text text-transparent">
          FIR EXPLORER TERMINAL
        </h1>
        <p className="text-sm text-muted-foreground">
          Query crime register catalogs. Apply filters, search case abstracts, sort, and browse detailed suspect dossiers.
        </p>
      </div>

      {/* Filters */}
      <FilterPanel
        districts={districts}
        crimeTypes={crimeTypes}
        search={search}
        setSearch={setSearch}
        selectedDistrict={selectedDistrict}
        setSelectedDistrict={setSelectedDistrict}
        selectedCrimeType={selectedCrimeType}
        setSelectedCrimeType={setSelectedCrimeType}
        selectedStatus={selectedStatus}
        setSelectedStatus={setSelectedStatus}
        startDate={startDate}
        setStartDate={setStartDate}
        endDate={endDate}
        setEndDate={setEndDate}
        onClearFilters={handleClearFilters}
      />

      {/* Content Area */}
      {isLoading ? (
        <FIRSkeleton />
      ) : error ? (
        <ErrorState 
          title="Telemetry Feed Failure" 
          message={error.message} 
          onRetry={refetch} 
        />
      ) : firResponse && firResponse.items.length === 0 ? (
        <EmptyState />
      ) : (
        <div className="space-y-4">
          {/* Table Container */}
          <div className="rounded-xl border border-border bg-card overflow-hidden shadow-md">
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-border bg-muted/20 text-xs text-muted-foreground uppercase font-bold select-none">
                    <th className="p-4 cursor-pointer hover:text-primary transition-colors" onClick={() => toggleSort("fir_number")}>
                      <span className="flex items-center space-x-1">
                        <span>FIR Number</span>
                        <ArrowUpDown size={12} />
                      </span>
                    </th>
                    <th className="p-4">Incident Title</th>
                    <th className="p-4">Jurisdiction / Location</th>
                    <th className="p-4 cursor-pointer hover:text-primary transition-colors" onClick={() => toggleSort("incident_date")}>
                      <span className="flex items-center space-x-1">
                        <span>Date / Time</span>
                        <ArrowUpDown size={12} />
                      </span>
                    </th>
                    <th className="p-4">Classification</th>
                    <th className="p-4">Officer in Charge</th>
                    <th className="p-4">Status</th>
                    <th className="p-4 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border text-sm">
                  {firResponse?.items.map((fir) => (
                    <tr
                      key={fir.id}
                      className="hover:bg-muted/10 transition-colors cursor-pointer"
                      onClick={() => setSelectedFIRId(fir.id)}
                    >
                      <td className="p-4 font-mono font-bold text-xs text-primary">{fir.fir_number}</td>
                      <td className="p-4">
                        <div className="font-medium text-foreground max-w-xs truncate">{fir.title}</div>
                      </td>
                      <td className="p-4">
                        <div className="space-y-0.5 text-xs">
                          <p className="text-foreground">{fir.station_name}</p>
                          <span className="text-[10px] text-muted-foreground flex items-center">
                            <MapPin size={10} className="mr-0.5" />
                            {fir.district_name}
                          </span>
                        </div>
                      </td>
                      <td className="p-4 text-xs font-mono">
                        <div className="flex flex-col">
                          <span className="flex items-center text-foreground">
                            <Calendar size={11} className="mr-1 text-muted-foreground" />
                            {fir.incident_date}
                          </span>
                          <span className="text-muted-foreground pl-4">{fir.incident_time}</span>
                        </div>
                      </td>
                      <td className="p-4">
                        <span className="text-xs text-foreground bg-muted/60 px-2 py-0.5 rounded border border-border">
                          {fir.crime_type_name}
                        </span>
                      </td>
                      <td className="p-4 text-xs">
                        {fir.officer_name ? (
                          <span className="font-medium text-foreground">{fir.officer_name}</span>
                        ) : (
                          <span className="text-muted-foreground italic text-[11px]">Unassigned</span>
                        )}
                      </td>
                      <td className="p-4">
                        <span className={`inline-flex items-center px-2 py-0.5 rounded text-[11px] font-semibold border ${getStatusBadge(fir.status)}`}>
                          {fir.status}
                        </span>
                      </td>
                      <td className="p-4 text-right" onClick={(e) => e.stopPropagation()}>
                        <button
                          onClick={() => setSelectedFIRId(fir.id)}
                          className="p-1.5 rounded border border-border bg-muted/40 hover:bg-primary hover:text-primary-foreground text-muted-foreground hover:border-primary transition-all duration-200"
                        >
                          <Eye size={14} />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Pagination Controls */}
          {firResponse && firResponse.meta.total_pages > 1 && (
            <div className="flex items-center justify-between px-2 py-4">
              <span className="text-xs text-muted-foreground">
                Showing page <span className="font-bold text-foreground">{page}</span> of{" "}
                <span className="font-bold text-foreground">{firResponse.meta.total_pages}</span> (
                <span className="font-mono">{firResponse.meta.total_items}</span> records total)
              </span>
              <div className="flex space-x-2">
                <button
                  onClick={() => setPage((p) => Math.max(p - 1, 1))}
                  disabled={page === 1}
                  className="flex items-center space-x-1 px-3 py-1.5 rounded text-xs border border-border bg-card hover:bg-muted text-foreground disabled:opacity-50 disabled:pointer-events-none transition-colors"
                >
                  <ChevronLeft size={14} />
                  <span>Previous</span>
                </button>
                <button
                  onClick={() => setPage((p) => Math.min(p + 1, firResponse.meta.total_pages))}
                  disabled={page === firResponse.meta.total_pages}
                  className="flex items-center space-x-1 px-3 py-1.5 rounded text-xs border border-border bg-card hover:bg-muted text-foreground disabled:opacity-50 disabled:pointer-events-none transition-colors"
                >
                  <span>Next</span>
                  <ChevronRight size={14} />
                </button>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Slide-in details Drawer */}
      <FIRDrawer
        firId={selectedFIRId}
        onClose={() => setSelectedFIRId(null)}
      />
    </div>
  );
};

export default FIRExplorer;
