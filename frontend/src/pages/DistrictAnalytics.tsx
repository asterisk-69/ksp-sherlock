import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { getDistricts, getDistrictStats, getAllDistrictStats } from "../api";
import { PageSkeleton } from "../components/common/LoadingSkeleton";
import ErrorState from "../components/common/ErrorState";
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend
} from "recharts";
import { Map, Landmark, Users, Percent, ArrowLeft } from "lucide-react";

const CHART_COLORS = ["#3b82f6", "#10b981", "#8b5cf6", "#f59e0b", "#ef4444", "#06b6d4", "#f97316"];

export const DistrictAnalytics: React.FC = () => {
  const [selectedDistrictId, setSelectedDistrictId] = useState<number | null>(null);

  // Fetch districts list
  const { 
    data: districts = [], 
    isLoading: isListLoading, 
    error: listError, 
    refetch: refetchList 
  } = useQuery({
    queryKey: ["districtsList"],
    queryFn: getDistricts,
  });

  // Fetch single district stats
  const { 
    data: districtStats, 
    isLoading: isStatsLoading, 
    error: statsError, 
    refetch: refetchStats 
  } = useQuery({
    queryKey: ["districtStats", selectedDistrictId],
    queryFn: () => getDistrictStats(selectedDistrictId!),
    enabled: selectedDistrictId !== null,
  });

  // Fetch all district stats for comparative overview
  const { 
    data: allDistrictStats = [], 
    isLoading: isAllStatsLoading, 
    error: allError, 
    refetch: refetchAll 
  } = useQuery({
    queryKey: ["allDistrictStats"],
    queryFn: getAllDistrictStats,
    enabled: selectedDistrictId === null, // Only fetch if we're on overview page
  });

  const isLoading = isListLoading || (selectedDistrictId !== null && isStatsLoading) || (selectedDistrictId === null && isAllStatsLoading);
  const hasError = listError || (selectedDistrictId !== null && statsError) || (selectedDistrictId === null && allError);

  const handleRetry = () => {
    if (listError) refetchList();
    if (selectedDistrictId !== null) refetchStats();
    else refetchAll();
  };

  if (isLoading) {
    return <PageSkeleton />;
  }

  if (hasError) {
    return (
      <ErrorState 
        title="Analytics Failure" 
        message="Unable to fetch district-level metrics from KSP backend."
        onRetry={handleRetry}
      />
    );
  }

  // Format single stats data for Recharts
  const statusChartData = districtStats ? Object.entries(districtStats.status_counts).map(([name, value]) => ({
    name,
    value
  })) : [];

  const crimeCategoryChartData = districtStats ? Object.entries(districtStats.crime_category_counts).map(([name, value]) => ({
    name,
    value
  })) : [];

  return (
    <div className="grid gap-6 lg:grid-cols-4 h-full items-start animate-in fade-in-50 duration-500">
      {/* Districts Sidebar */}
      <div className="lg:col-span-1 rounded-xl border border-border bg-card p-4 space-y-4 shadow-md max-h-[650px] flex flex-col">
        <h3 className="font-bold text-xs tracking-wider text-muted-foreground uppercase pb-2 border-b border-border flex items-center space-x-2">
          <Map size={14} className="text-primary" />
          <span>JURISDICTIONS ({districts.length})</span>
        </h3>
        <div className="flex-1 overflow-y-auto space-y-1 pr-1">
          <button
            onClick={() => setSelectedDistrictId(null)}
            className={`w-full text-left px-3 py-2 rounded-lg text-xs font-semibold tracking-wider transition-colors uppercase ${
              selectedDistrictId === null 
                ? "bg-primary text-primary-foreground font-bold shadow shadow-primary/25" 
                : "text-muted-foreground hover:bg-muted hover:text-foreground"
            }`}
          >
            Comparative Overview
          </button>
          {districts.map((d) => (
            <button
              key={d.id}
              onClick={() => setSelectedDistrictId(d.id)}
              className={`w-full text-left px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                selectedDistrictId === d.id 
                  ? "bg-primary/10 border border-primary/20 text-primary font-bold" 
                  : "text-muted-foreground hover:bg-muted/50 hover:text-foreground border border-transparent"
              }`}
            >
              {d.name}
            </button>
          ))}
        </div>
      </div>

      {/* Main Stats Panel */}
      <div className="lg:col-span-3 space-y-6">
        {selectedDistrictId === null ? (
          /* COMPARATIVE OVERVIEW */
          <div className="space-y-6">
            <div className="space-y-1">
              <h2 className="text-2xl font-extrabold tracking-tight">COMPARATIVE DISTRICT JURISDICTIONS</h2>
              <p className="text-sm text-muted-foreground">Compare incident registration levels and overall resolve rates across districts.</p>
            </div>

            {/* General Solve rate comparison chart */}
            <div className="rounded-xl border border-border bg-card p-5 shadow-md h-[400px] flex flex-col">
              <h3 className="font-bold text-xs tracking-wider text-muted-foreground uppercase mb-4">TOTAL REGISTERED CASES BY DISTRICT</h3>
              <div className="flex-1 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={allDistrictStats} margin={{ top: 10, right: 10, left: -20, bottom: 40 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" opacity={0.5} />
                    <XAxis 
                      dataKey="district_name" 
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
                    <Bar dataKey="total_firs" fill="#3b82f6" name="Total Cases" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Solve Rate comparison */}
            <div className="rounded-xl border border-border bg-card p-5 shadow-md h-[400px] flex flex-col">
              <h3 className="font-bold text-xs tracking-wider text-muted-foreground uppercase mb-4">CASE RESOLVE RATE (%) BY DISTRICT</h3>
              <div className="flex-1 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={allDistrictStats} margin={{ top: 10, right: 10, left: -20, bottom: 40 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" opacity={0.5} />
                    <XAxis 
                      dataKey="district_name" 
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
                      domain={[0, 100]}
                    />
                    <Tooltip 
                      contentStyle={{ 
                        backgroundColor: "hsl(var(--card))", 
                        borderColor: "hsl(var(--border))",
                        borderRadius: "8px",
                        color: "hsl(var(--foreground))"
                      }} 
                    />
                    <Bar dataKey="solve_rate" fill="#10b981" name="Solve Rate (%)" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        ) : (
          /* SINGLE DISTRICT DETAILS */
          districtStats && (
            <div className="space-y-6 animate-in fade-in-30 duration-300">
              {/* Back to list on mobile / Title */}
              <div className="flex items-center space-x-2">
                <button
                  onClick={() => setSelectedDistrictId(null)}
                  className="lg:hidden p-1.5 rounded-lg border border-border bg-muted/40 hover:bg-muted text-muted-foreground transition-colors mr-2"
                >
                  <ArrowLeft size={16} />
                </button>
                <div>
                  <h2 className="text-2xl font-extrabold tracking-tight text-foreground uppercase">{districtStats.district_name} JURISDICTION</h2>
                  <p className="text-sm text-muted-foreground">Offense telemetry and resources assigned for this district.</p>
                </div>
              </div>

              {/* District KPIs */}
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                <div className="rounded-xl border border-border bg-card p-5 space-y-2">
                  <div className="flex items-center justify-between text-muted-foreground">
                    <span className="text-[10px] font-bold tracking-wider uppercase">District Cases</span>
                    <Map size={16} className="text-blue-400" />
                  </div>
                  <p className="text-2xl font-black">{districtStats.total_firs.toLocaleString()}</p>
                  <p className="text-[10px] text-muted-foreground">Total FIR registrations</p>
                </div>

                <div className="rounded-xl border border-border bg-card p-5 space-y-2">
                  <div className="flex items-center justify-between text-muted-foreground">
                    <span className="text-[10px] font-bold tracking-wider uppercase">Solve Rate</span>
                    <Percent size={16} className="text-green-400" />
                  </div>
                  <p className="text-2xl font-black">{districtStats.solve_rate}%</p>
                  <p className="text-[10px] text-muted-foreground">{districtStats.solved_firs.toLocaleString()} closed cases</p>
                </div>

                <div className="rounded-xl border border-border bg-card p-5 space-y-2">
                  <div className="flex items-center justify-between text-muted-foreground">
                    <span className="text-[10px] font-bold tracking-wider uppercase">Police Stations</span>
                    <Landmark size={16} className="text-purple-400" />
                  </div>
                  <p className="text-2xl font-black">{districtStats.police_stations_count.toLocaleString()}</p>
                  <p className="text-[10px] text-muted-foreground">Assigned stations in sector</p>
                </div>

                <div className="rounded-xl border border-border bg-card p-5 space-y-2">
                  <div className="flex items-center justify-between text-muted-foreground">
                    <span className="text-[10px] font-bold tracking-wider uppercase">Active Force</span>
                    <Users size={16} className="text-teal-400" />
                  </div>
                  <p className="text-2xl font-black">{districtStats.officers_count.toLocaleString()}</p>
                  <p className="text-[10px] text-muted-foreground">Officers assigned in sector</p>
                </div>
              </div>

              {/* District Charts Grid */}
              <div className="grid gap-6 md:grid-cols-2">
                {/* Status distribution */}
                <div className="rounded-xl border border-border bg-card p-5 shadow-md flex flex-col h-[320px]">
                  <h3 className="font-bold text-xs tracking-wider text-muted-foreground uppercase mb-4">CASE RESOLVE RATIO</h3>
                  <div className="flex-1 w-full flex items-center justify-center">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={statusChartData}
                          cx="50%"
                          cy="45%"
                          innerRadius={50}
                          outerRadius={75}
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

                {/* Crime category distribution */}
                <div className="rounded-xl border border-border bg-card p-5 shadow-md flex flex-col h-[320px]">
                  <h3 className="font-bold text-xs tracking-wider text-muted-foreground uppercase mb-4">CRIME CATEGORY COUNT</h3>
                  <div className="flex-1 w-full">
                    {crimeCategoryChartData.length > 0 ? (
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={crimeCategoryChartData} layout="vertical" margin={{ top: 5, right: 10, left: 10, bottom: 5 }}>
                          <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" opacity={0.3} />
                          <XAxis type="number" stroke="hsl(var(--muted-foreground))" fontSize={10} tickLine={false} />
                          <YAxis 
                            dataKey="name" 
                            type="category" 
                            stroke="hsl(var(--muted-foreground))" 
                            fontSize={9} 
                            width={100}
                            tickLine={false} 
                          />
                          <Tooltip 
                            contentStyle={{ 
                              backgroundColor: "hsl(var(--card))", 
                              borderColor: "hsl(var(--border))",
                              borderRadius: "8px"
                            }} 
                          />
                          <Bar dataKey="value" fill="#3b82f6" name="Cases" radius={[0, 4, 4, 0]} />
                        </BarChart>
                      </ResponsiveContainer>
                    ) : (
                      <div className="flex-1 flex items-center justify-center text-xs text-muted-foreground italic h-full">
                        No category logging detected.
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

export default DistrictAnalytics;
