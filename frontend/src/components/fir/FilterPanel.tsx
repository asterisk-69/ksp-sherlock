import React from "react";
import { Search, X, Filter, Calendar } from "lucide-react";
import { DistrictOut } from "../../types/district";
import { CrimeTypeOut } from "../../types/crimeType";

interface FilterPanelProps {
  districts: DistrictOut[];
  crimeTypes: CrimeTypeOut[];
  search: string;
  setSearch: (val: string) => void;
  selectedDistrict: number | null;
  setSelectedDistrict: (val: number | null) => void;
  selectedCrimeType: number | null;
  setSelectedCrimeType: (val: number | null) => void;
  selectedStatus: string | null;
  setSelectedStatus: (val: string | null) => void;
  startDate: string;
  setStartDate: (val: string) => void;
  endDate: string;
  setEndDate: (val: string) => void;
  onClearFilters: () => void;
}

export const FilterPanel: React.FC<FilterPanelProps> = ({
  districts,
  crimeTypes,
  search,
  setSearch,
  selectedDistrict,
  setSelectedDistrict,
  selectedCrimeType,
  setSelectedCrimeType,
  selectedStatus,
  setSelectedStatus,
  startDate,
  setStartDate,
  endDate,
  setEndDate,
  onClearFilters
}) => {
  const statuses = ["Chargesheeted", "Closed", "Under Investigation", "Untraced"];

  return (
    <div className="rounded-xl border border-border bg-card p-6 shadow-md space-y-6">
      <div className="flex items-center justify-between">
        <h3 className="font-bold text-sm tracking-wider flex items-center space-x-2 text-foreground">
          <Filter size={16} className="text-primary" />
          <span>FILTER WIDGETS</span>
        </h3>
        <button
          onClick={onClearFilters}
          className="text-xs text-muted-foreground hover:text-primary transition-colors flex items-center space-x-1"
        >
          <X size={12} />
          <span>Clear Filters</span>
        </button>
      </div>

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-4">
        {/* Search */}
        <div className="space-y-1.5">
          <label className="text-xs font-bold text-muted-foreground tracking-wider uppercase">Search Keywords</label>
          <div className="relative">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-muted-foreground" />
            <input
              type="text"
              placeholder="FIR Number, Title, Descr..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-9 pr-4 py-2 text-sm bg-muted/40 border border-border rounded-lg focus:outline-none focus:ring-1 focus:ring-primary focus:border-primary text-foreground"
            />
          </div>
        </div>

        {/* District Filter */}
        <div className="space-y-1.5">
          <label className="text-xs font-bold text-muted-foreground tracking-wider uppercase">District Jurisdiction</label>
          <select
            value={selectedDistrict || ""}
            onChange={(e) => setSelectedDistrict(e.target.value ? Number(e.target.value) : null)}
            className="w-full px-3 py-2 text-sm bg-muted/40 border border-border rounded-lg focus:outline-none focus:ring-1 focus:ring-primary focus:border-primary text-foreground"
          >
            <option value="">All Districts</option>
            {districts.map((d) => (
              <option key={d.id} value={d.id}>
                {d.name}
              </option>
            ))}
          </select>
        </div>

        {/* Crime Type Filter */}
        <div className="space-y-1.5">
          <label className="text-xs font-bold text-muted-foreground tracking-wider uppercase">Crime Type</label>
          <select
            value={selectedCrimeType || ""}
            onChange={(e) => setSelectedCrimeType(e.target.value ? Number(e.target.value) : null)}
            className="w-full px-3 py-2 text-sm bg-muted/40 border border-border rounded-lg focus:outline-none focus:ring-1 focus:ring-primary focus:border-primary text-foreground"
          >
            <option value="">All Crime Types</option>
            {crimeTypes.map((c) => (
              <option key={c.id} value={c.id}>
                {c.category} - {c.name}
              </option>
            ))}
          </select>
        </div>

        {/* Case Status Filter */}
        <div className="space-y-1.5">
          <label className="text-xs font-bold text-muted-foreground tracking-wider uppercase">Case Status</label>
          <select
            value={selectedStatus || ""}
            onChange={(e) => setSelectedStatus(e.target.value || null)}
            className="w-full px-3 py-2 text-sm bg-muted/40 border border-border rounded-lg focus:outline-none focus:ring-1 focus:ring-primary focus:border-primary text-foreground"
          >
            <option value="">All Statuses</option>
            {statuses.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-2 pt-2 border-t border-border/50">
        {/* Incident Date range */}
        <div className="space-y-1.5">
          <label className="text-xs font-bold text-muted-foreground tracking-wider uppercase flex items-center space-x-1">
            <Calendar size={12} className="text-muted-foreground" />
            <span>Incident Start Date</span>
          </label>
          <input
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
            className="w-full px-3 py-2 text-sm bg-muted/40 border border-border rounded-lg focus:outline-none focus:ring-1 focus:ring-primary focus:border-primary text-foreground font-mono"
          />
        </div>

        <div className="space-y-1.5">
          <label className="text-xs font-bold text-muted-foreground tracking-wider uppercase flex items-center space-x-1">
            <Calendar size={12} className="text-muted-foreground" />
            <span>Incident End Date</span>
          </label>
          <input
            type="date"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
            className="w-full px-3 py-2 text-sm bg-muted/40 border border-border rounded-lg focus:outline-none focus:ring-1 focus:ring-primary focus:border-primary text-foreground font-mono"
          />
        </div>
      </div>
    </div>
  );
};

export default FilterPanel;
