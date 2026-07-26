import React, { useState, useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { getTimeHeatmap, getDistricts, getCrimeTypes, getDistrictStations } from "../../api";
import { Calendar, RefreshCw, Info } from "lucide-react";

export const TimeHeatmap: React.FC = () => {
  const [selectedDistrict, setSelectedDistrict] = useState<number | null>(null);
  const [selectedCrimeType, setSelectedCrimeType] = useState<number | null>(null);
  const [selectedStation, setSelectedStation] = useState<number | null>(null);

  // Fetch filter dropdown options
  const { data: districts = [] } = useQuery({
    queryKey: ["districtsHeatmap"],
    queryFn: getDistricts,
  });

  const { data: crimeTypes = [] } = useQuery({
    queryKey: ["crimeTypesHeatmap"],
    queryFn: getCrimeTypes,
  });

  // Fetch stations dynamically if a district is selected
  const { data: stations = [] } = useQuery({
    queryKey: ["districtStationsHeatmap", selectedDistrict],
    queryFn: () => getDistrictStations(selectedDistrict!),
    enabled: selectedDistrict !== null,
  });

  // Reset station filter if district changes
  useEffect(() => {
    setSelectedStation(null);
  }, [selectedDistrict]);

  // Fetch Heatmap Data
  const { data: heatmapData = [], isLoading, error } = useQuery({
    queryKey: ["timeHeatmap", selectedDistrict, selectedCrimeType, selectedStation],
    queryFn: () =>
      getTimeHeatmap({
        district_id: selectedDistrict,
        crime_type_id: selectedCrimeType,
        station_id: selectedStation,
      }),
  });

  const handleClearFilters = () => {
    setSelectedDistrict(null);
    setSelectedCrimeType(null);
    setSelectedStation(null);
  };

  const districtsMap: Record<string, Record<string, any>> = {};

  if (Array.isArray(heatmapData)) {
    heatmapData.forEach((cell: any) => {
      if (cell && typeof cell === "object" && cell.district !== undefined && cell.hour !== undefined) {
        const d = cell.district;
        const hr = cell.hour;
        if (!districtsMap[d]) {
          districtsMap[d] = {};
        }
        districtsMap[d][hr] = cell;
      }
    });
  }

  const uniqueDistricts = Object.keys(districtsMap).sort();
  const hours = Array.from({ length: 24 }, (_, i) => fTwoDigits(i));

  function fTwoDigits(num: number): string {
    return num < 10 ? `0${num}` : `${num}`;
  }

  const getIntensityColor = (intensity: string) => {
    switch (intensity) {
      case "CRITICAL":
        return "bg-red-500 hover:ring-2 hover:ring-red-400";
      case "HIGH":
        return "bg-orange-500/80 hover:ring-2 hover:ring-orange-400";
      case "MEDIUM":
        return "bg-amber-500/60 hover:ring-2 hover:ring-amber-400";
      case "LOW":
        return "bg-blue-500/30 hover:ring-2 hover:ring-blue-400";
      default:
        return "bg-muted/30 hover:ring-1 hover:ring-border";
    }
  };

  return (
    <div className="rounded-xl border border-border bg-card p-6 shadow-md space-y-6">
      {/* Title */}
      <div className="flex items-center justify-between border-b border-border/50 pb-3">
        <div className="flex items-center space-x-2">
          <Calendar size={18} className="text-primary animate-pulse" />
          <h3 className="font-extrabold text-sm tracking-widest text-muted-foreground uppercase">
            SPATIOTEMPORAL CRIME HOUR HEATMAP
          </h3>
        </div>
        <button
          onClick={handleClearFilters}
          className="text-xs text-muted-foreground hover:text-primary transition-colors flex items-center space-x-1"
        >
          <RefreshCw size={12} />
          <span>Reset Filters</span>
        </button>
      </div>

      {/* Filters Area */}
      <div className="grid gap-4 md:grid-cols-3 text-xs">
        {/* District Filter */}
        <div className="space-y-1">
          <label className="text-[10px] font-bold text-muted-foreground uppercase tracking-wider">District</label>
          <select
            value={selectedDistrict || ""}
            onChange={(e) => setSelectedDistrict(e.target.value ? Number(e.target.value) : null)}
            className="w-full px-2.5 py-1.5 bg-muted/40 border border-border rounded-md text-foreground focus:outline-none focus:ring-1 focus:ring-primary focus:border-primary"
          >
            <option value="">All Districts</option>
            {districts.map((d) => (
              <option key={d.id} value={d.id}>
                {d.name}
              </option>
            ))}
          </select>
        </div>

        {/* Station Filter */}
        <div className="space-y-1">
          <label className="text-[10px] font-bold text-muted-foreground uppercase tracking-wider">Station</label>
          <select
            value={selectedStation || ""}
            onChange={(e) => setSelectedStation(e.target.value ? Number(e.target.value) : null)}
            disabled={!selectedDistrict}
            className="w-full px-2.5 py-1.5 bg-muted/40 border border-border rounded-md text-foreground focus:outline-none focus:ring-1 focus:ring-primary focus:border-primary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <option value="">All Stations</option>
            {stations.map((s: any) => (
              <option key={s.id} value={s.id}>
                {s.name}
              </option>
            ))}
          </select>
        </div>

        {/* Crime Type Filter */}
        <div className="space-y-1">
          <label className="text-[10px] font-bold text-muted-foreground uppercase tracking-wider">Crime Category</label>
          <select
            value={selectedCrimeType || ""}
            onChange={(e) => setSelectedCrimeType(e.target.value ? Number(e.target.value) : null)}
            className="w-full px-2.5 py-1.5 bg-muted/40 border border-border rounded-md text-foreground focus:outline-none focus:ring-1 focus:ring-primary focus:border-primary"
          >
            <option value="">All Crimes</option>
            {crimeTypes.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Heatmap Grid Visual */}
      {isLoading ? (
        <div className="space-y-2 animate-pulse py-6">
          <div className="h-6 bg-muted/40 rounded w-1/4"></div>
          <div className="h-32 bg-muted/20 rounded"></div>
        </div>
      ) : error ? (
        <div className="text-center py-8 text-xs text-red-400">
          Failed to fetch heatmap data. Please try again.
        </div>
      ) : uniqueDistricts.length === 0 ? (
        <div className="text-center py-12 text-xs text-muted-foreground italic border border-dashed border-border rounded-xl">
          No crime activities reported matching current filters.
        </div>
      ) : (
        <div className="space-y-4">
          <div className="overflow-x-auto border border-border bg-muted/10 rounded-xl p-4 shadow-inner">
            <div className="min-w-[800px] space-y-2">
              {/* Hours Header Grid */}
              <div className="flex items-center text-[10px] font-bold font-mono text-muted-foreground text-center select-none border-b border-border pb-2">
                <div className="w-36 text-left pl-2">Jurisdiction</div>
                <div className="flex-1" style={{ display: "grid", gridTemplateColumns: "repeat(24, minmax(0, 1fr))", gap: "0.25rem" }}>
                  {hours.map((h) => (
                    <span key={h}>{h}</span>
                  ))}
                </div>
              </div>

              {/* Rows Grid */}
              <div className="space-y-1.5 pt-2">
                {uniqueDistricts.map((district) => (
                  <div key={district} className="flex items-center text-xs">
                    {/* District name label */}
                    <div className="w-36 font-semibold text-foreground truncate pr-2 select-none">
                      {district}
                    </div>

                    {/* 24 Cells */}
                    <div className="flex-1" style={{ display: "grid", gridTemplateColumns: "repeat(24, minmax(0, 1fr))", gap: "0.25rem" }}>
                      {hours.map((h) => {
                        const cell = districtsMap[district]?.[h] || {
                          count: 0,
                          dominant_crime_type: "None",
                          intensity: "LOW",
                        };
                        const cellColor = cell.count > 0 ? getIntensityColor(cell.intensity) : "bg-muted/20 hover:ring-1 hover:ring-border";


                        return (
                          <div
                            key={h}
                            className={`group relative h-6 rounded cursor-pointer transition-all duration-200 ${cellColor}`}
                          >
                            {/* Visual Indicator of non-zero cases */}
                            {cell.count > 0 && (
                              <span className="absolute inset-0 flex items-center justify-center text-[8px] font-bold text-foreground pointer-events-none drop-shadow">
                                {cell.count}
                              </span>
                            )}

                            {/* Custom Tooltip */}
                            <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 hidden group-hover:block z-50 w-52 p-3 rounded-lg border border-border bg-card shadow-2xl text-xs space-y-1 leading-relaxed animate-in fade-in zoom-in-95 duration-150 pointer-events-none">
                              <p className="font-bold text-primary">{district}</p>
                              <p className="text-[10px] text-muted-foreground font-mono">Hour Slot: {h}:00 - {h}:59</p>
                              <div className="border-t border-border my-1.5 pt-1.5 space-y-0.5">
                                <p className="flex justify-between">
                                  <span>Cases:</span>
                                  <strong className="text-foreground">{cell.count}</strong>
                                </p>
                                <p className="flex justify-between">
                                  <span>Intensity:</span>
                                  <strong className="text-foreground">{cell.intensity}</strong>
                                </p>
                                <p className="flex justify-between">
                                  <span>Dominant:</span>
                                  <strong className="text-foreground truncate max-w-[120px]">{cell.dominant_crime_type}</strong>
                                </p>
                              </div>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Intensity Legend */}
          <div className="flex items-center justify-end space-x-6 text-[10px] text-muted-foreground font-mono font-bold select-none pt-2">
            <span className="flex items-center space-x-1.5">
              <Info size={12} className="text-muted-foreground" />
              <span>Hover cells for local crime breakdown</span>
            </span>
            <div className="flex items-center space-x-4 border-l border-border pl-6">
              <span className="flex items-center space-x-1">
                <span className="w-2.5 h-2.5 rounded bg-muted/20 border border-border"></span>
                <span>Zero</span>
              </span>
              <span className="flex items-center space-x-1">
                <span className="w-2.5 h-2.5 rounded bg-blue-500/30"></span>
                <span>Low</span>
              </span>
              <span className="flex items-center space-x-1">
                <span className="w-2.5 h-2.5 rounded bg-amber-500/60"></span>
                <span>Medium</span>
              </span>
              <span className="flex items-center space-x-1">
                <span className="w-2.5 h-2.5 rounded bg-orange-500/80"></span>
                <span>High</span>
              </span>
              <span className="flex items-center space-x-1">
                <span className="w-2.5 h-2.5 rounded bg-red-500 animate-pulse"></span>
                <span>Critical</span>
              </span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default TimeHeatmap;
