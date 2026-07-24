import React from "react";
import { useQuery } from "@tanstack/react-query";
import { getDistrictHeatmap } from "../../api";
import { AlertCircle } from "lucide-react";

export const DistrictHeatmap: React.FC = () => {
  const { data, isLoading, error } = useQuery({
    queryKey: ["districtHeatmap"],
    queryFn: getDistrictHeatmap,
  });

  if (isLoading) {
    return (
      <div className="rounded-xl border border-border bg-card p-5 shadow-md flex flex-col h-[400px]">
        <div className="mb-4">
          <div className="h-4 w-48 bg-muted rounded animate-pulse mb-2"></div>
          <div className="h-3 w-32 bg-muted rounded animate-pulse"></div>
        </div>
        <div className="flex-1 grid grid-cols-1 sm:grid-cols-2 gap-3 overflow-hidden">
          {Array.from({ length: 8 }).map((_, idx) => (
            <div key={idx} className="p-3 border border-border bg-muted/10 rounded-lg h-[58px] animate-pulse">
              <div className="flex justify-between mb-2">
                <div className="h-3 w-20 bg-muted rounded"></div>
                <div className="h-3 w-10 bg-muted rounded"></div>
              </div>
              <div className="h-1.5 w-full bg-muted rounded"></div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="rounded-xl border border-border bg-card p-5 shadow-md flex flex-col h-[400px] justify-between">
        <div>
          <h3 className="font-bold text-xs tracking-wider text-muted-foreground uppercase mb-1">District Crime Heatmap</h3>
          <p className="text-[10px] text-muted-foreground">Regional offense concentration indexes</p>
        </div>
        <div className="flex-1 flex flex-col items-center justify-center text-center p-4">
          <AlertCircle size={32} className="text-destructive mb-2" />
          <span className="text-xs font-semibold text-foreground">Failed to load heatmap data</span>
          <span className="text-[10px] text-muted-foreground mt-1">Unable to aggregate district telemetry</span>
        </div>
      </div>
    );
  }

  // Sort by descending crime count (already sorted in backend, but enforcing here to be robust)
  const sortedData = [...data].sort((a, b) => b.crime_count - a.crime_count);
  const maxCount = sortedData.length > 0 ? sortedData[0].crime_count : 0;
  const totalStateCrime = sortedData.reduce((acc, curr) => acc + curr.crime_count, 0);

  return (
    <div className="rounded-xl border border-border bg-card p-5 shadow-md flex flex-col h-[400px] justify-between relative overflow-hidden bg-gradient-to-br from-card to-card/90">
      <div className="mb-4 z-10 shrink-0">
        <h3 className="font-bold text-xs tracking-wider text-muted-foreground uppercase mb-1">District Crime Heatmap</h3>
        <p className="text-[10px] text-muted-foreground">Regional offense concentration indexes</p>
      </div>

      <div className="flex-1 overflow-y-auto pr-1 space-y-3 z-10 custom-scrollbar mb-2">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {sortedData.map((item) => {
            const intensity = maxCount > 0 ? item.crime_count / maxCount : 0;
            const percentage = intensity * 100;
            const percentOfState = totalStateCrime > 0 ? ((item.crime_count / totalStateCrime) * 100).toFixed(2) : "0.00";

            let colorClass = "bg-green-500";
            let bgClass = "from-green-500/5 to-transparent border-green-500/10 hover:border-green-500/30";
            let indicator = "🟢";

            if (intensity > 0.75) {
              colorClass = "bg-red-500";
              bgClass = "from-red-500/5 to-transparent border-red-500/10 hover:border-red-500/30";
              indicator = "🔴";
            } else if (intensity > 0.5) {
              colorClass = "bg-orange-500";
              bgClass = "from-orange-500/5 to-transparent border-orange-500/10 hover:border-orange-500/30";
              indicator = "🟠";
            } else if (intensity > 0.25) {
              colorClass = "bg-yellow-500";
              bgClass = "from-yellow-500/5 to-transparent border-yellow-500/10 hover:border-yellow-500/30";
              indicator = "🟡";
            }

            return (
              <div 
                key={item.district} 
                className={`relative overflow-hidden group p-3 rounded-lg border bg-card/30 hover:bg-card/50 transition-all duration-300 bg-gradient-to-br ${bgClass} h-[58px] flex flex-col justify-between`}
              >
                {/* Standard View */}
                <div className="flex flex-col justify-between h-full">
                  <div className="flex justify-between items-center">
                    <span className="font-bold text-[11px] text-foreground truncate pr-2">{item.district}</span>
                    <span className="text-[10px] text-muted-foreground font-semibold shrink-0">{item.crime_count} Cases</span>
                  </div>
                  <div className="w-full bg-secondary/50 rounded-full h-1.5 overflow-hidden mt-1.5">
                    <div 
                      className={`h-full rounded-full transition-all duration-500 ${colorClass}`} 
                      style={{ width: `${percentage}%` }}
                    ></div>
                  </div>
                </div>

                {/* Hover Overlay */}
                <div className="absolute inset-0 bg-muted border border-border flex flex-col justify-center px-3 py-2 opacity-0 group-hover:opacity-100 translate-y-2 group-hover:translate-y-0 transition-all duration-200 text-[10px] rounded-lg">
                  <div className="font-bold text-foreground truncate mb-1 flex items-center gap-1">
                    <span>{indicator}</span>
                    <span>{item.district}</span>
                  </div>
                  <div className="flex justify-between text-muted-foreground">
                    <span>Total FIRs:</span>
                    <span className="font-bold text-foreground">{item.crime_count}</span>
                  </div>
                  <div className="flex justify-between text-muted-foreground">
                    <span>Percentage of State:</span>
                    <span className="font-bold text-primary">{percentOfState}%</span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      <div className="p-3 border-t border-border/50 text-[10px] text-muted-foreground text-center font-mono z-10 shrink-0">
        DISTRICT JURISDICTION TELEMETRY SYNCED
      </div>
    </div>
  );
};

export default DistrictHeatmap;
