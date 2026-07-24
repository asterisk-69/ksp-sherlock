import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { getCrimeTypes, getCrimeTypeStats, getAllCrimeTypeStats } from "../api";
import { PageSkeleton } from "../components/common/LoadingSkeleton";
import ErrorState from "../components/common/ErrorState";
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend
} from "recharts";
import { Shield, ArrowLeft } from "lucide-react";

const CHART_COLORS = ["#3b82f6", "#10b981", "#8b5cf6", "#f59e0b", "#ef4444", "#06b6d4", "#f97316"];

export const CrimeTypeAnalytics: React.FC = () => {
  const [selectedCrimeTypeId, setSelectedCrimeTypeId] = useState<number | null>(null);

  // Fetch crime types
  const { 
    data: crimeTypes = [], 
    isLoading: isListLoading, 
    error: listError, 
    refetch: refetchList 
  } = useQuery({
    queryKey: ["crimeTypesList"],
    queryFn: getCrimeTypes,
  });

  // Fetch single crime type stats
  const { 
    data: crimeTypeStats, 
    isLoading: isStatsLoading, 
    error: statsError, 
    refetch: refetchStats 
  } = useQuery({
    queryKey: ["crimeTypeStats", selectedCrimeTypeId],
    queryFn: () => getCrimeTypeStats(selectedCrimeTypeId!),
    enabled: selectedCrimeTypeId !== null,
  });

  // Fetch all stats for comparison
  const { 
    data: allCrimeTypeStats = [], 
    isLoading: isAllStatsLoading, 
    error: allError, 
    refetch: refetchAll 
  } = useQuery({
    queryKey: ["allCrimeTypeStats"],
    queryFn: getAllCrimeTypeStats,
    enabled: selectedCrimeTypeId === null,
  });

  const isLoading = isListLoading || (selectedCrimeTypeId !== null && isStatsLoading) || (selectedCrimeTypeId === null && isAllStatsLoading);
  const hasError = listError || (selectedCrimeTypeId !== null && statsError) || (selectedCrimeTypeId === null && allError);

  const handleRetry = () => {
    if (listError) refetchList();
    if (selectedCrimeTypeId !== null) refetchStats();
    else refetchAll();
  };

  if (isLoading) {
    return <PageSkeleton />;
  }

  if (hasError) {
    return (
      <ErrorState 
        title="Crime Stats Offline" 
        message="Could not retrieve offense classification details from backend."
        onRetry={handleRetry}
      />
    );
  }

  // Group crime types by category for the sidebar
  const crimeTypesByCategory = crimeTypes.reduce((acc, curr) => {
    if (!acc[curr.category]) {
      acc[curr.category] = [];
    }
    acc[curr.category].push(curr);
    return acc;
  }, {} as Record<string, typeof crimeTypes>);

  const statusChartData = crimeTypeStats ? Object.entries(crimeTypeStats.status_counts).map(([name, value]) => ({
    name,
    value
  })) : [];

  const districtDistChartData = crimeTypeStats ? Object.entries(crimeTypeStats.district_distribution)
    .map(([name, value]) => ({ name, value }))
    .sort((a, b) => b.value - a.value)
    : [];

  return (
    <div className="grid gap-6 lg:grid-cols-4 h-full items-start animate-in fade-in-50 duration-500">
      {/* Crime Types Sidebar */}
      <div className="lg:col-span-1 rounded-xl border border-border bg-card p-4 space-y-4 shadow-md max-h-[650px] flex flex-col">
        <h3 className="font-bold text-xs tracking-wider text-muted-foreground uppercase pb-2 border-b border-border flex items-center space-x-2">
          <Shield size={14} className="text-primary" />
          <span>CLASSIFICATIONS ({crimeTypes.length})</span>
        </h3>
        <div className="flex-1 overflow-y-auto space-y-4 pr-1">
          <button
            onClick={() => setSelectedCrimeTypeId(null)}
            className={`w-full text-left px-3 py-2 rounded-lg text-xs font-semibold tracking-wider transition-colors uppercase ${
              selectedCrimeTypeId === null 
                ? "bg-primary text-primary-foreground font-bold shadow shadow-primary/25" 
                : "text-muted-foreground hover:bg-muted hover:text-foreground"
            }`}
          >
            Comparative Overview
          </button>
          
          {Object.entries(crimeTypesByCategory).map(([category, items]) => (
            <div key={category} className="space-y-1">
              <h4 className="text-[10px] font-bold text-muted-foreground/80 tracking-widest uppercase pl-2">
                {category}
              </h4>
              <div className="space-y-0.5 pl-1">
                {items.map((item) => (
                  <button
                    key={item.id}
                    onClick={() => setSelectedCrimeTypeId(item.id)}
                    className={`w-full text-left px-2 py-1.5 rounded text-xs transition-colors ${
                      selectedCrimeTypeId === item.id 
                        ? "bg-primary/10 border border-primary/20 text-primary font-bold" 
                        : "text-muted-foreground hover:bg-muted/50 hover:text-foreground border border-transparent"
                    }`}
                  >
                    {item.name}
                  </button>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Main Stats Panel */}
      <div className="lg:col-span-3 space-y-6">
        {selectedCrimeTypeId === null ? (
          /* COMPARATIVE OVERVIEW */
          <div className="space-y-6">
            <div className="space-y-1">
              <h2 className="text-2xl font-extrabold tracking-tight">CRIME CLASSIFICATION COMPARISONS</h2>
              <p className="text-sm text-muted-foreground">Compare incident occurrence rates across criminal categories.</p>
            </div>

            {/* General Solve rate comparison chart */}
            <div className="rounded-xl border border-border bg-card p-5 shadow-md h-[400px] flex flex-col">
              <h3 className="font-bold text-xs tracking-wider text-muted-foreground uppercase mb-4">TOTAL REGISTERED CASES BY CRIME TYPE</h3>
              <div className="flex-1 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={allCrimeTypeStats} margin={{ top: 10, right: 10, left: -20, bottom: 40 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" opacity={0.5} />
                    <XAxis 
                      dataKey="crime_type_name" 
                      stroke="hsl(var(--muted-foreground))" 
                      fontSize={8} 
                      angle={-45}
                      textAnchor="end"
                      interval={0}
                      tickLine={false}
                    />
                    <YAxis 
                      stroke="hsl(var(--muted-foreground))" 
                      fontSize={10} 
                      tickLine={false}
                    />
                    <Tooltip 
                      contentStyle={{ 
                        backgroundColor: "hsl(var(--card))", 
                        borderColor: "hsl(var(--border))",
                        borderRadius: "8px",
                        color: "hsl(var(--foreground))"
                      }} 
                    />
                    <Bar dataKey="total_firs" fill="#8b5cf6" name="Total Cases" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        ) : (
          /* SINGLE CRIME TYPE DETAILS */
          crimeTypeStats && (
            <div className="space-y-6 animate-in fade-in-30 duration-300">
              {/* Back to list on mobile / Title */}
              <div className="flex items-center space-x-2">
                <button
                  onClick={() => setSelectedCrimeTypeId(null)}
                  className="lg:hidden p-1.5 rounded-lg border border-border bg-muted/40 hover:bg-muted text-muted-foreground transition-colors mr-2"
                >
                  <ArrowLeft size={16} />
                </button>
                <div>
                  <h2 className="text-2xl font-extrabold tracking-tight text-foreground uppercase">{crimeTypeStats.crime_type_name} DETAILS</h2>
                  <p className="text-sm text-muted-foreground">Category: {crimeTypeStats.category} • Total cases registered: {crimeTypeStats.total_firs}</p>
                </div>
              </div>

              {/* Status and District Distribution Charts */}
              <div className="grid gap-6 md:grid-cols-3">
                {/* Case Resolution Status Pie */}
                <div className="rounded-xl border border-border bg-card p-5 shadow-md flex flex-col h-[320px] md:col-span-1">
                  <h3 className="font-bold text-xs tracking-wider text-muted-foreground uppercase mb-4">CASE STATUS RATIO</h3>
                  <div className="flex-1 w-full flex items-center justify-center">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={statusChartData}
                          cx="50%"
                          cy="45%"
                          innerRadius={50}
                          outerRadius={70}
                          paddingAngle={3}
                          dataKey="value"
                          nameKey="name"
                        >
                          {statusChartData.map((_, index) => (
                            <Cell key={`cell-${index}`} fill={CHART_COLORS[index % CHART_COLORS.length]} />
                          ))}
                        </Pie>
                        <Tooltip 
                          contentStyle={{ 
                            backgroundColor: "hsl(var(--card))", 
                            borderColor: "hsl(var(--border))",
                            borderRadius: "8px"
                          }} 
                        />
                        <Legend 
                          verticalAlign="bottom" 
                          height={36} 
                          iconType="circle"
                          iconSize={6}
                          wrapperStyle={{ fontSize: "10px", color: "hsl(var(--muted-foreground))" }}
                        />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                {/* District Distribution Bar */}
                <div className="rounded-xl border border-border bg-card p-5 shadow-md flex flex-col h-[320px] md:col-span-2">
                  <h3 className="font-bold text-xs tracking-wider text-muted-foreground uppercase mb-4">GEOGRAPHICAL DISTRIBUTION (TOP DISTRICTS)</h3>
                  <div className="flex-1 w-full">
                    {districtDistChartData.length > 0 ? (
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={districtDistChartData.slice(0, 10)} margin={{ top: 5, right: 10, left: -20, bottom: 20 }}>
                          <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" opacity={0.3} />
                          <XAxis 
                            dataKey="name" 
                            stroke="hsl(var(--muted-foreground))" 
                            fontSize={9} 
                            tickLine={false}
                          />
                          <YAxis stroke="hsl(var(--muted-foreground))" fontSize={10} tickLine={false} />
                          <Tooltip 
                            contentStyle={{ 
                              backgroundColor: "hsl(var(--card))", 
                              borderColor: "hsl(var(--border))",
                              borderRadius: "8px"
                            }} 
                          />
                          <Bar dataKey="value" fill="#ef4444" name="Cases" radius={[4, 4, 0, 0]} />
                        </BarChart>
                      </ResponsiveContainer>
                    ) : (
                      <div className="flex-1 flex items-center justify-center text-xs text-muted-foreground italic h-full">
                        No incidents registered for this crime type.
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </div>
          )
        )}
      </div>
    </div>
  );
};

export default CrimeTypeAnalytics;
